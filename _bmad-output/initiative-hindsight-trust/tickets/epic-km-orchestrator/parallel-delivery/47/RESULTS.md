# Ticket 9.47 — Autopilot audit receipt validator and post-state outcome contract

## Scope / isolation
- Ownership: `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/parallel-delivery/47/` only.
- No edits to `hindsight-api-slim/**`, shared LAB, production bank, shared config, or active owners.
- No live KM/consumer integration, no registry mutation, no shared API/DB/VPS/other agents.
- This is a local pure-Python unit proof only (pydantic + pytest). It does NOT prove production 9.18/9.26 runtime wiring.

## Baseline / immutable source reference
- Baseline revision (plan frontmatter / git HEAD at verification): `5a62c961baefd95a0e16b3a62ce48a7b13532749`
- Delivery module immutable content hash (prior fix): `1a62e94909005482d25e533d8ceb3eb33034a46a3485e23cd38798814b3d6817`
- Delivery module SHA-256 (post-fix): `d375f1e1d1b5981116e336597e24a73df9ba7e722b0d02f668f74baa71262288`
- Delivery module SHA-256 (post irreversible-marker rearm fix, this run): `7ad2159e6a43cdb0bf5e9e41004b44f26cdd4f07f3c32b2a2d188e4ce602e5f4`
- Hashed file: `autopilot_receipt.py` (142 lines, Pydantic v2)

## What was verified (existing candidate preserved; defects in validate_receipt() fixed)
- Contract checks present in code:
  - required fields: `scope`, `bank_id`, `decision`, `otel_trace_id`, `reversal` (missing/blank -> invalid, named).
  - `scope` in {request, project}; `decision` in {action_taken, refusal, rejected, held_for_owner}.
  - `otel_trace_id` must be exactly 32 lowercase hex.
  - `action_taken` requires a non-empty authoritative `post_state`.
  - executed/action_taken with unchanged `post_state` vs supplied `prior_post_state` -> invalid (`executed-with-unchanged-post-state`) (S5 false-success guard).
  - `rejected`/`held_for_owner`/`refusal` are valid-but-not-success (never counted as executed success).
  - extra fields tolerated (`extra="allow"`) for forward compat (9.37-style fields).
- Three previously-failing tests confirmed the following type-level defects in `validate_receipt()`:
  1. `reversal: int` (e.g. `42`) was silently accepted — added string-type check.
  2. `irreversible: str` (e.g. `"true"`) was silently accepted — added bool-type check.
  3. `irreversible: True` with `reversal_reason: int` caused `AttributeError: 'int' has no attribute 'strip'` — guarded `isinstance(str)` before `.strip()`.

## Commands run (actual)
Run from delivery dir using the worktree venv:

```powershell
cd C:\Users\USER\Documents\DEV\hindsight-engine-qa-parallel\ticket-9-47\_bmad-output\initiative-hindsight-trust\tickets\epic-km-orchestrator\parallel-delivery\47
& ".\.venv\Scripts\pytest.exe" tests -q --tb=short -p no:cacheprovider
```

## Actual result

### Pre-fix (QA RED, prior session):
```
..................FFF                                                    [100%]
3 failed, 18 passed in 0.68s
FAILED: test_invalid_reversal_field_types_never_count_as_executed[patch0]
FAILED: test_invalid_reversal_field_types_never_count_as_executed[patch1]
FAILED: test_invalid_reversal_field_types_never_count_as_executed[patch2]  (AttributeError crash)
```

### Post-fix:
```
.....................                                                    [100%]
21 passed in 0.45s
```

All 3 invalid-field-type tests now return `valid=False, success=False` per the negative coverage intent.

## Missing negative coverage added (prior session)
- `test_malformed_trace_fails` (malformed `otel_trace_id` fixture) — covers matrix row MISSING_TRACE/malformed and verify clause naming the offending field.
- `test_action_taken_missing_post_state_fails` — covers action_taken without authoritative post_state (contract boundary).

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
- Ticket 9.47 local contract unit: PASS (21/21 green; all verify clauses and I/O matrix rows covered).
- Validator passes type-level contract for all valid field combinations; 3 malformed-field-type patches correctly produce `valid=False`.
- No claim of production 9.18/9.26 runtime execution.

## Independent QA rearm — irreversible marker regression (this run, 2027-01-02)

**Defect reproduced (RED) at start of run:** taking `fixtures/positive_action.json`, setting
`reversal` to the literal marker `"irreversible"` and removing `irreversible`/`reversal_reason`
made `validate_receipt` return `valid=True, success=True` — violating the intent-contract rule
that an "irreversible" marker is allowed only with an explicit reason.

**Fix (both layers consistently):**
- `AutopilotReceipt._contract_boundary_rules`: `reversal` equal to the literal marker
  (`strip().lower() == "irreversible"`) now requires a non-empty `reversal_reason`, else
  `ValueError`.
- `validate_receipt`: same rule applied to raw dict input — error
  `irreversible marker requires a non-empty reversal_reason`, receipt invalid, `success=False`.
- An appropriately explained irreversible action (`reversal="irreversible"` + non-empty
  `reversal_reason`) remains valid and can count as executed success.
- Existing behavior and all pre-existing fixtures/tests unchanged (no fixture touched).

**New regression tests (RED first, then fixed):**
- `test_irreversible_marker_without_reason_is_rejected` — RED: `assert True is False` pre-fix.
- `test_irreversible_marker_with_explicit_reason_passes` — passed before and after (guard both ways).
- `test_schema_rejects_irreversible_marker_without_reason` — RED: `DID NOT RAISE ValueError` pre-fix.

**Actual RED run (pre-fix):**
```
F.F                                                                      [100%]
2 failed, 1 passed, 23 deselected in 0.16s
FAILED tests/test_autopilot_receipt.py::test_irreversible_marker_without_reason_is_rejected
FAILED tests/test_autopilot_receipt.py::test_schema_rejects_irreversible_marker_without_reason
```

**Actual GREEN run (post-fix), plan verification command:**
```
uv run --offline --with pydantic --with pytest pytest tests -q -p no:cacheprovider
..........................                                               [100%]
26 passed in 0.31s
```

**Actual spot-check (worktree venv):**
```
positive: True True
executed_unchanged: False False ['executed-with-unchanged-post-state: post_state identical to prior snapshot']
irreversible-no-reason: False False ['irreversible marker requires a non-empty reversal_reason']
```

**Updated verdict:**
- Ticket 9.47 local contract unit: PASS (26/26 green; I/O matrix rows + irreversible-marker rearm regression covered).
- No claim of production 9.18/9.26 runtime execution.

## Independent trace parity repair — 2027-01-02

A trailing newline was accepted by the standalone regex validator while the schema rejected it. RED: 1 failed, 28 passed. Both checks now use fullmatch. GREEN: 29 passed with `uv run --offline --with pydantic --with pytest pytest tests -q -p no:cacheprovider` in this directory. Local contract only.
