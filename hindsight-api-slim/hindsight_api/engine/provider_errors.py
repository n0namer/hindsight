"""Shared classification for transient upstream/provider failures."""

from __future__ import annotations

import json

_TRANSIENT_UPSTREAM_STATUS_CODES = frozenset({408, 425, 429, 500, 502, 503, 504})
_TRANSIENT_UPSTREAM_EXCEPTION_NAMES = frozenset(
    {
        "APIConnectionError",
        "APITimeoutError",
        "ProviderRateLimitResetError",
        "ConnectError",
        "ConnectTimeout",
        "ConnectionError",
        "ReadTimeout",
        "ServerDisconnectedError",
        "TimeoutError",
    }
)


def is_transient_upstream_failure(exc: BaseException) -> bool:
    """Whether a wrapped failure came from a transient upstream outage.

    Walk the cause/context chain because provider exceptions are commonly wrapped by
    extraction and orchestration layers. Permanent client/configuration failures
    (400/401/403/404/422) are not classified as transient.
    """
    seen: set[int] = set()
    cur: BaseException | None = exc
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))
        status_code = getattr(cur, "status_code", None)
        response = getattr(cur, "response", None)
        if status_code is None and response is not None:
            status_code = getattr(response, "status_code", None)
        if status_code in _TRANSIENT_UPSTREAM_STATUS_CODES:
            return True
        if type(cur).__name__ in _TRANSIENT_UPSTREAM_EXCEPTION_NAMES:
            return True
        cur = cur.__cause__ or cur.__context__
    return False


def upstream_failure_scope(exc: BaseException) -> str:
    """Return the narrowest safe failover scope for a transient upstream error.

    Explicit model error codes permit trying another model on the same account.
    Connection failures and generic gateway statuses cool down the whole account;
    unknown transient errors only suppress the exact route.
    """
    seen: set[int] = set()
    cur: BaseException | None = exc
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))

        body = getattr(cur, "body", None)
        if isinstance(body, str) and body:
            try:
                payload = json.loads(body)
            except (TypeError, ValueError):
                payload = None
            error = payload.get("error") if isinstance(payload, dict) else None
            if isinstance(error, dict):
                for key in ("code", "type"):
                    code = error.get(key)
                    if isinstance(code, str) and code.lower().startswith("model_"):
                        return "model"

        if type(cur).__name__ in _TRANSIENT_UPSTREAM_EXCEPTION_NAMES:
            return "account"

        status_code = getattr(cur, "status_code", None)
        response = getattr(cur, "response", None)
        if status_code is None and response is not None:
            status_code = getattr(response, "status_code", None)
        if status_code in _TRANSIENT_UPSTREAM_STATUS_CODES:
            return "account"

        cur = cur.__cause__ or cur.__context__
    return "route"