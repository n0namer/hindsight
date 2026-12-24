from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient

from hindsight_api.api.http import create_app
from hindsight_api.engine.embeddings import SplitEmbeddings
from hindsight_api.engine.llm_interface import ProviderRateLimitResetError
from hindsight_api.engine.memory_engine import MemoryEngine
from hindsight_api.engine.retain import embedding_utils
from hindsight_api.engine.retain.embedding_utils import EmbeddingsUnavailableError


class _StatusError(Exception):
    def __init__(self, status_code: int, headers=None):
        super().__init__(f"HTTP {status_code}")
        self.status_code = status_code
        self.headers = headers or {}


class _RemoteBackend:
    provider_name = "openai"
    dimension = 3
    max_concurrent_requests = 1
    query_prefix = ""
    passage_prefix = ""
    tokenizer_encoding = None

    def __init__(self):
        self.init_error = None
        self.encode_error = None
        self.init_calls = 0
        self.encode_calls = 0

    async def initialize(self):
        self.init_calls += 1
        if self.init_error is not None:
            raise RuntimeError("embeddings init failed") from self.init_error

    async def encode_documents(self, texts):
        self.encode_calls += 1
        if self.encode_error is not None:
            raise RuntimeError("embeddings request failed") from self.encode_error
        return [[0.1, 0.2, 0.3] for _ in texts]

    async def encode_query(self, texts):
        return await self.encode_documents(texts)


def _engine(backend):
    engine = MemoryEngine.__new__(MemoryEngine)
    engine.embeddings = backend
    engine._embeddings_startup_error = None
    return engine


@pytest.fixture(autouse=True)
def _fresh_health(monkeypatch):
    monkeypatch.setattr(embedding_utils, "_down_backends", __import__("weakref").WeakSet())


@pytest.mark.asyncio
async def test_remote_startup_outage_degrades_without_aborting_process():
    backend = _RemoteBackend()
    backend.init_error = ConnectionRefusedError(111, "connection refused")
    engine = _engine(backend)

    await engine._initialize_embeddings_for_startup(__import__("asyncio").get_running_loop())

    assert engine._embeddings_startup_error == "provider_unavailable"
    assert embedding_utils.is_embeddings_down(backend)


@pytest.mark.asyncio
async def test_local_embeddings_startup_failure_remains_fatal():
    backend = _RemoteBackend()
    backend.provider_name = "local"
    backend.init_error = RuntimeError("local model could not load")
    engine = _engine(backend)

    with pytest.raises(RuntimeError, match="embeddings init failed"):
        await engine._initialize_embeddings_for_startup(__import__("asyncio").get_running_loop())


@pytest.mark.asyncio
async def test_degraded_backend_reinitializes_and_recovers_without_restart():
    backend = _RemoteBackend()
    backend.init_error = ConnectionRefusedError(111, "connection refused")
    engine = _engine(backend)

    await engine._initialize_embeddings_for_startup(__import__("asyncio").get_running_loop())
    with pytest.raises(EmbeddingsUnavailableError):
        await embedding_utils.ensure_embeddings_reachable(backend)

    backend.init_error = None
    await embedding_utils.ensure_embeddings_reachable(backend)

    assert backend.init_calls == 3
    assert backend.encode_calls == 1
    assert not embedding_utils.is_embeddings_down(backend)


@pytest.mark.parametrize(
    ("status_code", "reason", "retry_after"),
    [
        (402, "quota_exhausted", 300),
        (401, "configuration", 900),
        (403, "configuration", 900),
        (400, "configuration", 900),
        (404, "configuration", 900),
        (422, "configuration", 900),
    ],
)
def test_quota_and_auth_failures_are_classified_with_bounded_retry(status_code, reason, retry_after):
    unavailable = embedding_utils.mark_embeddings_unavailable(_RemoteBackend(), _StatusError(status_code))
    assert unavailable.reason == reason
    assert unavailable.retry_after_seconds == retry_after


@pytest.mark.asyncio
async def test_health_reports_degraded_when_embeddings_are_down():
    backend = _RemoteBackend()
    embedding_utils.mark_embeddings_unavailable(backend, ConnectionRefusedError(111, "down"))

    class _Connection:
        async def fetchval(self, query):
            return 1

    class _Database:
        @asynccontextmanager
        async def acquire(self):
            yield _Connection()

    engine = _engine(backend)
    engine._initialized = True
    engine._get_backend = AsyncMock(return_value=_Database())

    health = await engine.health_check()

    assert health["status"] == "degraded"
    assert health["database"] == "connected"
    assert health["embeddings"]["status"] == "unavailable"


@pytest.mark.asyncio
async def test_embeddings_unavailable_is_a_structured_503():
    app = create_app(MagicMock(), initialize_memory=False)
    handler = app.exception_handlers[EmbeddingsUnavailableError]

    response = await handler(
        None, EmbeddingsUnavailableError("private provider error", reason="configuration", retry_after_seconds=900)
    )

    assert response.status_code == 503
    assert response.headers["Retry-After"] == "900"
    assert response.body
    assert b"dependency_unavailable" in response.body
    assert b"private provider error" not in response.body


def test_readiness_is_degraded_but_liveness_stays_healthy():
    memory = MagicMock()
    memory.health_check = AsyncMock(
        return_value={
            "status": "degraded",
            "database": "connected",
            "embeddings": {"status": "unavailable", "reason": "quota_exhausted"},
        }
    )
    client = TestClient(create_app(memory, initialize_memory=False))

    ready = client.get("/health/ready")
    live = client.get("/health/live")

    assert ready.status_code == 503
    assert ready.json()["embeddings"]["status"] == "unavailable"
    assert live.status_code == 200


@pytest.mark.parametrize(
    ("status_code", "reason", "retry_after"),
    [
        (408, "provider_unavailable", 60),
        (425, "provider_unavailable", 60),
        (429, "quota_exhausted", 300),
        (500, "provider_unavailable", 60),
        (503, "provider_unavailable", 60),
    ],
)
def test_transient_http_failures_are_not_misclassified_as_configuration(status_code, reason, retry_after):
    unavailable = embedding_utils.mark_embeddings_unavailable(_RemoteBackend(), _StatusError(status_code))
    assert unavailable.reason == reason
    assert unavailable.retry_after_seconds == retry_after


def test_rate_limit_retry_after_header_is_preserved_within_bound():
    unavailable = embedding_utils.mark_embeddings_unavailable(
        _RemoteBackend(), _StatusError(429, {"Retry-After": "123"})
    )
    assert unavailable.reason == "quota_exhausted"
    assert unavailable.retry_after_seconds == 123


def test_rate_limit_provider_reset_timestamp_is_preserved_within_bound():
    reset_at = datetime.now(UTC) + timedelta(seconds=90)
    unavailable = embedding_utils.mark_embeddings_unavailable(
        _RemoteBackend(), ProviderRateLimitResetError(reset_at, "quota reset")
    )
    assert unavailable.reason == "quota_exhausted"
    assert 85 <= unavailable.retry_after_seconds <= 90


def test_retry_after_is_bounded_to_maximum_delay():
    unavailable = embedding_utils.mark_embeddings_unavailable(
        _RemoteBackend(), _StatusError(429, {"Retry-After": "7200"})
    )
    assert unavailable.retry_after_seconds == 900


def test_timeout_is_classified_as_transient_provider_unavailable():
    unavailable = embedding_utils.mark_embeddings_unavailable(_RemoteBackend(), TimeoutError("provider timed out"))
    assert unavailable.reason == "provider_unavailable"
    assert unavailable.retry_after_seconds == 60


def test_nested_rate_limit_error_preserves_provider_retry_after():
    cause = _StatusError(429, {"Retry-After": "75"})
    wrapped = RuntimeError("embedding request wrapper")
    wrapped.__cause__ = cause

    unavailable = embedding_utils.mark_embeddings_unavailable(_RemoteBackend(), wrapped)

    assert unavailable.reason == "quota_exhausted"
    assert unavailable.retry_after_seconds == 75

@pytest.mark.asyncio
async def test_mixed_split_remote_side_outage_degrades_readiness():
    local = _RemoteBackend()
    local.provider_name = "local"
    remote = _RemoteBackend()
    remote.init_error = ConnectionRefusedError(111, "remote provider down")
    backend = SplitEmbeddings(
        query=local,
        passage=remote,
        query_max_input_tokens=None,
        passage_max_input_tokens=None,
    )
    engine = _engine(backend)

    await engine._initialize_embeddings_for_startup(__import__("asyncio").get_running_loop())

    assert engine._embeddings_startup_error == "provider_unavailable"
    assert local.init_calls == 1
    assert remote.init_calls == 1
    assert embedding_utils.is_embeddings_down(backend)


@pytest.mark.asyncio
async def test_mixed_split_local_side_failure_remains_fatal():
    remote = _RemoteBackend()
    local = _RemoteBackend()
    local.provider_name = "local"
    local.init_error = RuntimeError("local model could not load")
    backend = SplitEmbeddings(
        query=remote,
        passage=local,
        query_max_input_tokens=None,
        passage_max_input_tokens=None,
    )
    engine = _engine(backend)

    with pytest.raises(RuntimeError, match="Failed to initialize local embeddings"):
        await engine._initialize_embeddings_for_startup(__import__("asyncio").get_running_loop())

    assert remote.init_calls == 1
    assert local.init_calls == 1
    assert not embedding_utils.is_embeddings_down(backend)


@pytest.mark.asyncio
async def test_mixed_split_dimension_mismatch_remains_fatal():
    query = _RemoteBackend()
    passage = _RemoteBackend()
    passage.dimension = 4
    backend = SplitEmbeddings(
        query=query,
        passage=passage,
        query_max_input_tokens=None,
        passage_max_input_tokens=None,
    )
    engine = _engine(backend)

    with pytest.raises(ValueError, match="both sides must embed into the same vector space"):
        await engine._initialize_embeddings_for_startup(__import__("asyncio").get_running_loop())

    assert not embedding_utils.is_embeddings_down(backend)

