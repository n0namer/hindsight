"""Shared classification for transient upstream/provider failures."""

from __future__ import annotations

_TRANSIENT_UPSTREAM_STATUS_CODES = frozenset({408, 425, 429, 500, 502, 503, 504})
_TRANSIENT_UPSTREAM_EXCEPTION_NAMES = frozenset(
    {
        "APIConnectionError",
        "APITimeoutError",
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
