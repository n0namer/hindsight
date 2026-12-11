"""Regression tests for retryable OpenAI-compatible embeddings initialization."""

import asyncio
import sys
import types
from types import SimpleNamespace

import pytest

from hindsight_api.engine.embeddings import OpenAIEmbeddings


def test_openai_embeddings_can_retry_after_dimension_probe_failure(monkeypatch):
    calls = 0

    class FakeAsyncOpenAI:
        def __init__(self, *, api_key, **kwargs):
            self.api_key = api_key
            self.embeddings = SimpleNamespace(create=self.create)

        async def create(self, **request):
            nonlocal calls
            calls += 1
            if calls == 1:
                raise ValueError("simulated provider quota exhaustion")
            return SimpleNamespace(data=[SimpleNamespace(embedding=[0.1, 0.2, 0.3])])

    fake_openai = types.ModuleType("openai")
    fake_openai.AsyncOpenAI = FakeAsyncOpenAI
    monkeypatch.setitem(sys.modules, "openai", fake_openai)

    embeddings = OpenAIEmbeddings(
        api_key="test-key",
        model="custom-embedding-model",
        max_retries=0,
    )

    with pytest.raises(ValueError, match="quota exhaustion"):
        asyncio.run(embeddings.initialize())

    assert embeddings._clients is None
    assert embeddings._dimension is None

    asyncio.run(embeddings.initialize())

    assert calls == 2
    assert embeddings.dimension == 3


def test_openai_embeddings_rejects_empty_dimension_probe(monkeypatch):
    class FakeAsyncOpenAI:
        def __init__(self, *, api_key, **kwargs):
            self.api_key = api_key
            self.embeddings = SimpleNamespace(
                create=lambda **request: asyncio.sleep(
                    0, result=SimpleNamespace(data=[])
                )
            )

    fake_openai = types.ModuleType("openai")
    fake_openai.AsyncOpenAI = FakeAsyncOpenAI
    monkeypatch.setitem(sys.modules, "openai", fake_openai)

    embeddings = OpenAIEmbeddings(
        api_key="test-key",
        model="custom-embedding-model",
        max_retries=0,
    )

    with pytest.raises(RuntimeError, match="returned no vector"):
        asyncio.run(embeddings.initialize())

    assert embeddings._clients is None
    assert embeddings._dimension is None
