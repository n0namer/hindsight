# Recovery Report Contract

Ticket 3.5 (epic-durability-recovery, R3): the recovery report counts by verified terminal fact, never by HTTP 200.

---

## Snapshot format

```json
{
  "captured_at": "2026-12-30T00:00:00Z",
  "canonical": true,
  "source": "optional free-text provenance",
  "async_operations": [ ... ],
  "expected": {
    "retry_completed":       { "count": N, "ids": ["..."] },
    "retry_failed":        { "count": N, "ids": ["..."] },
    "http200_not_completed": { "count": N, "ids": ["..."] }
  }
}
```

`captured_at` — ISO-8601 timestamp of the snapshot moment.  
`canonical` — `true` only for the accepted receipt-anchored fixture (this document's source 3.18).  
`async_operations` — the authoritative operation rows to bucket.  
`expected` — the recorded counts and id sets to reproduce; the check script asserts that the observed values equal the expected values.  

---

## Operation entry format

```json
{
  "operation_id": "0bb5d969...",
  "id_sha256":     "0bb5d969...",
  "submit_http": 200,
  "submit_async": true,
  "terminal": "completed",
  "verified": true,
  "poll_count": 5,
  "polls": [
    { "poll": 1, "status": "pending" },
    { "poll": 2, "status": "completed" }
  ]
}
```

| Field | Type | Meaning |
|---|---|---|
| `operation_id` | string | Stable identifier for the report to list; falls back to `id_sha256`. Required: at least one of `operation_id` / `id_sha256` must be a non-empty string. |
| `id_sha256` | string | SHA-256 of the durable operation identity (from receipt). |
| `submit_http` | int | HTTP status returned on the async retain submit. |
| `submit_async` | bool | Whether the operation is async. |
| `terminal` | string | Observed terminal status in durable `async_operations` record. One of `completed`, `failed`, `pending`, `processing`, `cancelled`. |
| `verified` | bool | **Literal JSON boolean only.** Whether the `terminal` value was observed (as opposed to a default/assumed value). A string such as `"false"` or `"true"` is malformed and rejected — it is never truthy-coerced. |
| `poll_count` | int | Number of poll attempts (0 if never polled). |
| `polls` | list | Audit trail; `status` field at each poll (pending→completed or failed). |

Typed-data rule: `verified` must be the JSON literal `true`/`false`. The bucketing predicate is `verified is true` (strict equality to the boolean literal) — `bool(verified)` is forbidden because it coerces non-empty strings such as `"false"` into `True`, which would falsely count an unverified operation as completed.

An operation with no `polls` array is still "observed" if `verified` is `true` and the `terminal` value is recorded in the durable record — the polling evidence is provable separately.

---

## Buckets

Each operation is placed in exactly one bucket based on **verified terminal fact** (never on `submit_http` alone).

### `retry_completed`

**Definition:** `verified == true` AND `terminal == "completed"`.

The operation's completion was established by a bounded poll observation of the durable record (poller.py `_execute_task_inner`). A poller retry (`RetryTaskAt`) resets status to `pending` and sets `next_retry_at` — that is NOT a terminal outcome. A polling record of pending×N→completed (as in 3.18) is the canonical proof. HTTP 200 on submit alone is **never** sufficient.

**In the report:** count + `ids` list.

### `retry_failed`

**Definition:** `verified == true` AND `terminal == "failed"`.

The operation was observed reaching a permanent failed state in the durable record. Other exceptions during execution (non-retry exceptions) mark the entry failed immediately — also terminal (poller.py L1307+).

**In the report:** count + `ids` list.

### `http200_not_completed`

**Definition:** `submit_http` is a 2xx status (200–299) **AND NOT** (`verified == true` AND `terminal == "completed"`).

Includes: still-pending, still-processing, observed failed (if the failure wasn't verified), and fabricated entries. A synthetic "200-with-incomplete" operation that has no `polls` and `verified: false` must appear here and **must not** appear under `retry_completed`.

**In the report:** count + `ids` list.

---

## Bucket precedence

When inferring from a raw `async_operations` row:

1. If `verified == true` and `terminal == "completed"` → `retry_completed`
2. Else if `verified == true` and `terminal == "failed"` → `retry_failed`
3. Else if `submit_http` is 2xx → `http200_not_completed`

No operation can appear in more than one bucket's id list.

---

## Invariants

1. **Disjointness:** `retry_completed_ids ∩ http200_not_completed_ids == {}`. An operation with `submit_http == 200` is never in the completed bucket unless `verified == true` and `terminal == "completed"`.
2. **Existence:** every id listed in any bucket's `ids` list exists as an `operation_id` (or `id_sha256` fallback) in the `async_operations` array.
3. **No fabrication:** a "200-with-incomplete" row — `submit_http = 200`, `verified = false` — is excluded from `retry_completed`. This is the proof point of R3.
4. **HTTP 200 ≠ completion:** `submit_http == 200` (or 202) proves only that the async operation was accepted by the service. It does not prove completion. `verified_terminal == true` and `terminal == "completed"` (as observed by bounded polling) is the only completion predicate.
5. **Typed JSON (reject, never coerce):** source data is validated before bucketing. `verified` must be a literal JSON boolean; `terminal` must be a string; each operation must carry a usable identity (non-empty `operation_id` or `id_sha256`); and operation ids must be unique. Any violation is a hard failure (exit 1) reported by the check script — malformed rows are never silently coerced, never bucketed under a "<missing-id>" placeholder, and never double-counted because of a duplicated id.

---

## Poller terminal semantics (source: `hindsight-api-slim/hindsight_api/worker/poller.py`)

- `_execute_task_inner` (L1307+): after visiting a non-terminal status, calls `_check_termination` then writes the final operation record. Only `completed` / `failed` / `cancelled` are terminal write statuses.
- `_schedule_retry` (~L1116): on `RetryTaskAt` exception, resets status to `pending` and sets `next_retry_at`. This is deferred, NOT terminal.
- Verified terminal: an operation with `verified == true` means the `terminal` field was read back from the durable record after at least one poll. The boxed receipt `3.18` shows 5 polls: pending×4→completed in 4.032 s at 1 s poll_interval.

---

## Canonical accepted fixture

Source: `../../receipts/3.18-local-search-e2e.json`  
Identity: `wire315-1798483575-35313` | operation_id_sha256 `0bb5d9694a085313ddcc2df22471c96e8dfa5195cdf6116018e315161297aa80` | model `qwen3-embedding:0.6b` | source_sha `c37bad24e16caaa35cf95aab07eeb643c4879f0d`  
`steps.async_retain` http 200 async true | `steps.operation` see above (pending×4→completed, elapsed 4.032 s).  
Derived fixture: `samples/sample_recovery_terminal.json`.

## Regression fixture

`sample_recovery_verified_string_false.json` — canonical completed op mutated so literal JSON `verified` is the string `"false"` instead of boolean `true`. Must FAIL exit 1: schema validation rejects non-literal `verified`, never truthy-coerced.

---

## Check script

`check_recovery_report.py` — pure stdlib (json only), no network calls.  
Usage: `python check_recovery_report.py <snapshot.json>`  
Exit 0 = all buckets match expected + all invariants hold. Exit 1 = mismatch or invariant violation.
