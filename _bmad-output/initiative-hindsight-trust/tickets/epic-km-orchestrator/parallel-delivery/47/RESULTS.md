# Ticket 9.47 — Autopilot audit receipt validator and post-state outcome contract

## Scope / isolation
- Ownership: `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/parallel-delivery/47/` only.
- No edits to `hindsight-api-slim/**`, shared LAB, production bank, shared config, or active owners.
- No live KM/consumer integration, no registry mutation, no shared API/DB/VPS/other agents.
- This is a local pure-Python unit proof only (pydantic + pytest). It does NOT prove production 9.18/9.26 runtime wiring.

## Baseline / immutable source reference
- Baseline revision (plan frontmatter / git HEAD at verification): `5a62c961baefd95a0e16b3a62ce48a7b13532749`
- Delivery module immutable content hash (SHA-256): `1a62e94909005482d25e533d8ceb3eb33034a46a3485e23cd38798814b3d6817`
- Hashed file: `parallel-delivery/47/autopilot_receipt.py`

## What was verified (no validator reimplementation; no new behavior introduced)
- Existing isolated candidate preserved: `autopilot_receipt.py` + 12 JSON fixtures + `tests/test_autopilot_receipt.py` + `pyproject.toml`/`uv.lock`.
- Contract checks present in code:
  - required fields: `scope`, `bank_id`, `decision`, `otel_trace_id`, `reversal` (missing/blank -> invalid, named).
  - `scope` in {request, project}; `decision` in {action_taken, refusal, rejected, held_for_owner}.
  - `otel_trace_id` must be exactly 32 lowercase hex.
  - `action_taken` requires a non-empty authoritative `post_state`.
  - executed/action_taken with unchanged `post_state` vs supplied `prior_post_state` -> invalid (`executed-with-unchanged-post-state`) (S5 false-success guard).
  - `rejected`/`held_for_owner`/`refusal` are valid-but-not-success (never counted as executed success).
  - extra fields tolerated (`extra="allow"`) for forward compat (9.37-style fields).

## Missing negative coverage added (only code change in this pass)
- Added `test_malformed_trace_fails` (malformed `otel_trace_id` fixture) — covers matrix row MISSING_TRACE/malformed and verify clause naming the offending field.
- Added `test_action_taken_missing_post_state_fails` — covers action_taken without authoritative post_state (contract boundary).

## Commands run (actual)
Run from `parallel-delivery/47/` using the worktree delivery venv (no `uv run --no-cache`):

```powershell
& "C:\Users\USER\Documents\DEV\hindsight-engine-qa-parallel\ticket-9-47\_bmad-output\initiative-hindsight-trust\tickets\epic-km-orchestrator\parallel-delivery\47\.venv\Scripts\pytest.exe" tests -q --tb=short
```

## Actual result
```
..................                                                       [100%]
18 passed in 0.68s
```

Independent controller baseline noted in plan: `16 passed` (prior session, same isolated package). Current run: `18 passed` after adding 2 missing negative-coverage tests; no implementation changes.

## Redacted sample receipt (evidence only)
```json
{
  "scope": "project",
  "bank_id": "bank_demo_<redacted>",
  "decision": "action_taken",
  "otel_trace_id": "<32-lowercase-hex-redacted>",
  "reversal": "undo via bank txn lookup (redacted)",
  "post_state": {
    "registry_version": 3,
    "applied_facts": 2,
    "authority": "readback-after-apply"
  }
}
```

## Verdict
- Ticket 9.47 local contract unit: PASS (simulated fixtures prove the named local validator only; no claim of production 9.18/9.26 runtime execution).
