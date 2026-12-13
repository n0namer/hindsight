"""
Embedding generation utilities for memory units.
"""

import logging
import math
import threading
import weakref
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Literal, Protocol

from ...config import ENV_EMBEDDINGS_MAX_INPUT_TOKENS, get_config
from ..embeddings import SplitEmbeddings
from ..llm_interface import ProviderRateLimitResetError
from ..llm_trace import EMBEDDING_SCOPE_PREFIX, trace_model_call
from ..remote_retry import is_transient_remote_error, status_code_of
from ..token_encoding import count_tokens, truncate_many_to_tokens

logger = logging.getLogger(__name__)

EmbeddingInputType = Literal["document", "query"]


class EmbeddingsBackend(Protocol):
    """Minimal duck-typed surface used by retain/recall — the concrete `Embeddings`
    ABC supplies default implementations that delegate to `encode()`."""

    @property
    def dimension(self) -> int: ...

    async def encode_query(self, texts: list[str]) -> list[list[float]]: ...

    async def encode_documents(self, texts: list[str]) -> list[list[float]]: ...


def _tokenizer_encoding(backend: EmbeddingsBackend) -> str | None:
    """The backend's own tokenizer vocabulary, when it declares one.

    `Embeddings.tokenizer_encoding` is an optional capability of the concrete ABC and
    not part of this duck-typed Protocol, so getattr can hand back anything; only a
    real string selects an encoding. See #5234 — counting the cap with the configured
    encoding instead of the model's overshoots OpenAI's 8192 by a handful of tokens.
    """
    encoding = getattr(backend, "tokenizer_encoding", None)
    return encoding if isinstance(encoding, str) and encoding else None


def _prefix_tokens(backend: EmbeddingsBackend, input_type: EmbeddingInputType) -> int:
    """Tokens the backend will prepend to every text after this cap is applied.

    Asymmetric models (E5, embeddinggemma, ...) carry their instruction as a literal
    prefix that `Embeddings._encode_prefixed` glues on *after* truncation, so a text cut
    to exactly the model's limit still arrives a few tokens over it. Charge the prefix
    against the budget here. Providers with a native mechanism (SentenceTransformers'
    prompts, ZeroEntropy's input_type) carry no prefix and cost nothing.
    """
    # `EmbeddingsBackend` is a duck-typed Protocol and does not declare the prefixes —
    # they are an optional capability of the concrete `Embeddings` ABC — so getattr can
    # hand back anything at all. Only a real, non-empty string costs budget.
    attr = "query_prefix" if input_type == "query" else "passage_prefix"
    prefix = getattr(backend, attr, "")
    if not (isinstance(prefix, str) and prefix):
        return 0
    return count_tokens(prefix, _tokenizer_encoding(backend))


def _truncate_inputs(
    texts: list[str], max_input_tokens: int, backend: EmbeddingsBackend, input_type: EmbeddingInputType
) -> list[str]:
    """Cap each input at ``max_input_tokens`` tokens before it reaches the provider.

    Remote providers with a fixed input-token limit (e.g. Bedrock Titan V2's hard 8192
    cap, or a llama.cpp ``/v1/embeddings`` server) reject an oversized text with a
    permanent 4xx rather than truncating server-side the way SentenceTransformers does.
    One oversized memory then fails the whole retain/recall batch. This is provider-
    agnostic on purpose: the cap is applied here, once, before any backend's `encode()`.

    The budget covers the *whole* string that will go over the wire, not just the
    caller's payload: an asymmetric model's prefix is subtracted up front (see
    :func:`_prefix_tokens`), and callers that decorate their text — a page
    embeds ``f"{name} {content}"`` — pass the joined string, so the join is inside the
    cap rather than one token past it (#4165).
    """
    budget = max(max_input_tokens - _prefix_tokens(backend, input_type), 0)
    results = truncate_many_to_tokens(texts, budget, _tokenizer_encoding(backend))
    truncated = [result.text for result in results]
    original_token_counts = [r.original_tokens for r in results if r.original_tokens > budget]
    if original_token_counts:
        logger.warning(
            "Embeddings: truncated %d of %d input(s) to %d tokens for provider %s "
            "(largest was ~%d tokens); embedded content is incomplete. Raise or disable "
            "%s if this is unexpected.",
            len(original_token_counts),
            len(texts),
            budget,
            getattr(backend, "provider_name", "?"),
            max(original_token_counts),
            ENV_EMBEDDINGS_MAX_INPUT_TOKENS,
        )
    return truncated


def _validate_embedding_vector(vector: list[float], *, index: int, expected_dimension: int) -> list[float]:
    actual_dimension = len(vector)
    if actual_dimension == 0:
        raise RuntimeError(f"embedding {index} has dimension 0; expected {expected_dimension}")
    if actual_dimension != expected_dimension:
        raise RuntimeError(f"embedding {index} has dimension {actual_dimension}; expected {expected_dimension}")
    # A NaN/Inf vector otherwise travels to the pgvector bind and fails there as an
    # opaque "NaN not allowed in vector" that names neither the backend nor the vector
    # (issue #6255). Fail here, loudly, with the index. Left retryable: the observed
    # case was a transient backend glitch that clean re-embeds of the same text fixed.
    non_finite = sum(1 for x in vector if not math.isfinite(x))
    if non_finite:
        raise RuntimeError(
            f"embedding {index} contains {non_finite} non-finite value(s) (NaN/Inf) of {actual_dimension}; "
            "the embedding backend produced an unusable vector"
        )
    return vector


async def _encode_with_input_type(
    embeddings_backend: EmbeddingsBackend, texts: list[str], input_type: EmbeddingInputType
) -> list[list[float]]:
    if input_type == "query":
        return await embeddings_backend.encode_query(texts)
    return await embeddings_backend.encode_documents(texts)


async def generate_embeddings_batch(
    embeddings_backend: EmbeddingsBackend,
    texts: list[str],
    input_type: EmbeddingInputType = "document",
    *,
    _skip_preflight: bool = False,
) -> list[list[float]]:
    """
    Generate embeddings for multiple texts using the provided embeddings backend.

    Remote backends await their HTTP calls on the loop; in-process backends move the
    CPU-bound model call to a worker thread themselves.

    Args:
        embeddings_backend: Embeddings instance to use for encoding
        texts: List of texts to embed
        input_type: Whether texts are retained documents or recall/search queries.

    Returns:
        List of embeddings in same order as input texts
    """
    root_backend = embeddings_backend
    if not _skip_preflight and is_embeddings_down(root_backend):
        await ensure_embeddings_reachable(root_backend)

    # Cap oversized inputs once, here, before they reach any provider's encode(). Kept
    # out of the individual backends so every provider (and every call path — retain,
    # recall queries, consolidation, import) gets identical, model-agnostic truncation.
    max_input_tokens = get_config().embeddings_max_input_tokens

    # A split deployment (separate query and document embedders) hands back the side that
    # serves this input type, with that side's own cap, so the cap, prefix budget,
    # tokenizer and trace below all describe the model that will actually embed the text.
    # isinstance, not duck typing: test doubles (MagicMock answers every attribute) and the
    # coalescer serve one side only.
    if isinstance(embeddings_backend, SplitEmbeddings):
        max_input_tokens = embeddings_backend.max_input_tokens_for(input_type)
        embeddings_backend = embeddings_backend.for_input_type(input_type)
    if max_input_tokens is not None and texts:
        texts = _truncate_inputs(texts, max_input_tokens, embeddings_backend, input_type)

    try:
        embeddings = await trace_model_call(
            embeddings_backend,
            f"{EMBEDDING_SCOPE_PREFIX}{input_type}",
            len(texts),
            lambda: _encode_with_input_type(embeddings_backend, texts, input_type),
            request={"texts": texts},
        )
    except ProviderRateLimitResetError as e:
        # Preserve the worker's provider-supplied retry_at control signal, but expose
        # the dependency outage in readiness until a later probe succeeds.
        mark_embeddings_unavailable(root_backend, e)
        raise
    except Exception as e:
        if _failure_policy(e) is not None:
            unavailable = mark_embeddings_unavailable(root_backend, e)
            raise EmbeddingsUnavailableError(
                f"Failed to generate batch embeddings: {str(e)}",
                reason=unavailable.reason,
                retry_after_seconds=unavailable.retry_after_seconds,
            ) from e
        raise Exception(f"Failed to generate batch embeddings: {str(e)}") from e
    clear_embeddings_unavailable(root_backend)

    # Guarantee 1:1 alignment with input texts. A silent length mismatch here
    # propagates downstream as zip() drops items, eventually surfacing as an
    # IndexError in retain mapping (see issue #1037).
    if len(embeddings) != len(texts):
        raise RuntimeError(
            f"Embeddings backend returned {len(embeddings)} vectors for {len(texts)} input texts; "
            "expected exact 1:1 alignment"
        )

    return [
        _validate_embedding_vector(embedding, index=index, expected_dimension=embeddings_backend.dimension)
        for index, embedding in enumerate(embeddings)
    ]


class EmbeddingsUnavailableError(Exception):
    """Embeddings dependency is unavailable; durable callers should defer without failing."""

    def __init__(
        self,
        message: str,
        *,
        reason: str = "provider_unavailable",
        retry_after_seconds: int = 60,
    ) -> None:
        super().__init__(message)
        self.reason = reason
        self.retry_after_seconds = retry_after_seconds


# In-memory health note (issue #5999): the backends whose last real embedding call failed
# with a transient error. Set and cleared only by the real calls in
# generate_embeddings_batch, so a healthy backend costs no extra requests. Weak, so a
# replaced backend drops out on its own. Guarded by a threading lock because the backends
# are process-wide and reachable from more than one loop; every critical section is
# await-free.
_down_backends: "weakref.WeakSet[object]" = weakref.WeakSet()
_down_lock = threading.Lock()


def _set_down(backend: object, down: bool) -> None:
    with _down_lock:
        if down:
            _down_backends.add(backend)
        else:
            _down_backends.discard(backend)


def _is_down(backend: object) -> bool:
    with _down_lock:
        return backend in _down_backends


def _is_transient_chain(exc: BaseException) -> bool:
    """True when ``exc`` or anything it wraps is a transient remote error.

    Providers re-raise transport failures as a RuntimeError carrying the message only
    (TEI's "TEI embedding request failed: ..."), so the original is on the chain.
    """
    seen: set[int] = set()
    current: BaseException | None = exc
    while current is not None and id(current) not in seen:
        if is_transient_remote_error(current):
            return True
        seen.add(id(current))
        current = current.__cause__ or current.__context__
    return False


def _backend_members(backend: object) -> list[object]:
    """Return a split backend and its concrete sides, without duck-typing mocks."""
    if isinstance(backend, SplitEmbeddings):
        return [backend, *_backend_members(backend.query), *_backend_members(backend.passage)]
    return [backend]


def is_remote_embeddings_backend(backend: object) -> bool:
    """Whether the specific failed backend is remote; aggregate split errors are ambiguous."""
    if isinstance(backend, SplitEmbeddings):
        # SplitEmbeddings tags side-specific initialization failures with the concrete backend.
        # An untagged aggregate error (e.g. incompatible dimensions) is a configuration error.
        return False
    return getattr(backend, "provider_name", None) not in {"local", "onnx"}


def is_embeddings_down(backend: object) -> bool:
    return any(_is_down(member) for member in _backend_members(backend))


def _bounded_retry_after(seconds: float, default: int) -> int:
    """Clamp untrusted provider retry metadata to a small, positive retry window."""
    if not math.isfinite(seconds):
        return default
    return max(1, min(900, math.ceil(seconds)))


def _provider_retry_after_seconds(exc: BaseException, default: int) -> int:
    """Read provider reset metadata from wrapped SDK/HTTP errors, with a bounded fallback."""
    seen: set[int] = set()
    current: BaseException | None = exc
    while current is not None and id(current) not in seen:
        seen.add(id(current))

        if isinstance(current, ProviderRateLimitResetError):
            retry_at = current.retry_at
            if retry_at.tzinfo is None:
                retry_at = retry_at.replace(tzinfo=UTC)
            return _bounded_retry_after((retry_at - datetime.now(UTC)).total_seconds(), default)

        headers = getattr(current, "headers", None)
        if headers:
            normalized = {str(key).lower(): str(value).strip() for key, value in headers.items()}
            retry_after = normalized.get("retry-after")
            if retry_after:
                try:
                    return _bounded_retry_after(float(retry_after), default)
                except ValueError:
                    try:
                        retry_at = parsedate_to_datetime(retry_after)
                        if retry_at.tzinfo is None:
                            retry_at = retry_at.replace(tzinfo=UTC)
                        return _bounded_retry_after((retry_at - datetime.now(UTC)).total_seconds(), default)
                    except (TypeError, ValueError, OverflowError):
                        pass

            retry_after_ms = normalized.get("retry-after-ms")
            if retry_after_ms:
                try:
                    return _bounded_retry_after(float(retry_after_ms) / 1000, default)
                except ValueError:
                    pass

            reset_at = normalized.get("x-ratelimit-reset") or normalized.get("ratelimit-reset")
            if reset_at:
                try:
                    value = float(reset_at)
                    delay = value - datetime.now(UTC).timestamp() if value > 1_000_000_000 else value
                    return _bounded_retry_after(delay, default)
                except ValueError:
                    pass

        current = current.__cause__ or current.__context__
    return default


def _failure_policy(exc: BaseException) -> tuple[str, int] | None:
    """Classify provider failures before generic 4xx handling and honor reset metadata."""
    seen: set[int] = set()
    current: BaseException | None = exc
    status: int | None = None
    has_provider_reset = False
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        has_provider_reset = has_provider_reset or isinstance(current, ProviderRateLimitResetError)
        status = status_code_of(current)
        if status is not None:
            break
        current = current.__cause__ or current.__context__

    if status == 402 or has_provider_reset:
        return "quota_exhausted", _provider_retry_after_seconds(exc, 300)
    if status == 429:
        return "quota_exhausted", _provider_retry_after_seconds(exc, 300)
    if status in {408, 425} or (status is not None and status >= 500):
        return "provider_unavailable", _provider_retry_after_seconds(exc, 60)
    if _is_transient_chain(exc):
        return "provider_unavailable", _provider_retry_after_seconds(exc, 60)
    if status in {401, 403}:
        return "configuration", 900
    if status is not None and 400 <= status < 500:
        return "configuration", 900
    return None


def mark_embeddings_unavailable(backend: object, exc: BaseException) -> EmbeddingsUnavailableError:
    """Mark a failed startup/real call and return a safe, classified dependency error."""
    reason, retry_after = _failure_policy(exc) or ("provider_unavailable", 300)
    for member in _backend_members(backend):
        _set_down(member, True)
    return EmbeddingsUnavailableError(
        "Embeddings provider is unavailable; retry the operation later.",
        reason=reason,
        retry_after_seconds=retry_after,
    )


def clear_embeddings_unavailable(backend: object) -> None:
    for member in _backend_members(backend):
        _set_down(member, False)


async def ensure_embeddings_reachable(embeddings_backend: EmbeddingsBackend) -> None:
    """Fail fast when the embeddings backend is down, before any LLM spend.

    No-op unless the last real embedding call failed with a transient error. Then a
    one-word probe decides: success clears the note and the retain proceeds, a transient
    failure raises EmbeddingsUnavailableError. The probe runs on every check while the
    note is set rather than trusting the earlier failure for a while: a trusted window
    would keep blocking retains after the backend came back (a false positive), and a
    failing probe costs nothing to pay for. A single blip therefore never blocks a
    retain: it only makes the next one check with a real call.
    """
    if not is_embeddings_down(embeddings_backend):
        return
    try:
        # Startup may have failed before the provider created a usable client/dimension.
        # Re-run its idempotent initializer before the one-word recovery probe.
        initialize = getattr(embeddings_backend, "initialize", None)
        if callable(initialize):
            await initialize()
        await generate_embeddings_batch(embeddings_backend, ["ping"], _skip_preflight=True)
    except Exception as e:
        failed_backend = getattr(e, "backend", embeddings_backend)
        if not is_remote_embeddings_backend(failed_backend):
            raise
        raise mark_embeddings_unavailable(embeddings_backend, e) from e
    clear_embeddings_unavailable(embeddings_backend)
