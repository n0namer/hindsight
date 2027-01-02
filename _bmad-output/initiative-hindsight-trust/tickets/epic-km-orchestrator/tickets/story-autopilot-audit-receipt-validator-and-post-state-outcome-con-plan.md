---
title: "Autopilot audit receipt validator and post-state outcome contract"
type: 'feature'
ticket: 47
created: '2026-12-30'
status: done
baseline_revision: '637d32f3d7a61ce7dfc0351046093c6d3a3e26db'
route: 'full'
route_source: 'auto'
risk: 'medium'
review: 'quick'
review_source: 'pinned'
lenses_ran: ['quick']
review_loop_iteration: 1
followup_pass: true
followup_review_recommended: false
context: []
warnings: ['oversized']
deferred: []
---

## Active continuation — execute first

Existing isolated candidate code and fixtures preserved. Controller actual independent uv run --offline --extra dev pytest -q -p no:cacheprovider = 16 passed. Do not reimplement. Verify every exact audit receipt and post-state outcome contract in ticket, add only missing negative coverage if needed, document immutable source hash and actual results; local unit only, not production 9.18/9.26 runtime. Finalize built with native gate, no shared API/DB/VPS/other agents. 15 min.

<intent-contract>

## Intent

**Problem:** Story 9.47 needs an independent, executable validator for the autopilot/override audit-receipt contract (9.18/9.26) that enforces schema completeness (scope, bank_id, decision, otel_trace_id, reversal) and the post-state outcome rule — an action may only be counted as executed when the authoritative post-state actually changed (the S5 false-success defect in 9.26: an "executed/audited" receipt while the registry was unchanged). Today there is no local, runnable validator for this contract; only the live audit emitter/executor exists (handed off to 9.18/9.26).

**Approach:** Build an isolated, pure-Python (Pydantic v2) `autopilot_receipt` component: one schema model + one `validate_receipt()` function returning a verdict (valid/invalid, success yes/no, named missing/invalid fields). Supply JSON fixtures covering positive action, owner override, rejected, held_for_owner, each missing-field case, a malformed trace id, and executed-with-unchanged-post-state. Prove the ticket's verify list with a focused pytest regression runnable in isolation (pydantic + pytest only, no DB/network/LLM). Everything lives under `parallel-delivery/47/`; no edits to `hindsight-api-slim` or any active owner.

## Boundaries & Constraints

**Always:**
- Receipt contract fields: `scope` ∈ {request, project}; `bank_id` non-empty; `decision` ∈ {action_taken, refusal, rejected, held_for_owner}; `otel_trace_id` = exactly 32 lowercase hex; `reversal` non-empty (an "irreversible" marker is allowed only with an explicit reason); authoritative `post_state` present for action_taken.
- Executed/action_taken is valid ONLY when an authoritative post-state is present and differs from the prior post-state (when a prior snapshot is supplied); otherwise the receipt fails with `executed-with-unchanged-post-state`.
- `rejected` and `held_for_owner` are schema-valid decisions but NEVER count as success (never added to the success count).
- A missing required field makes the receipt invalid, names the missing field(s), and never succeeds.
- The validator is forward-compatible: extra fields (future 9.37 additions such as occurred_at/observed_at, source SHA-256, model snapshot) are tolerated, not rejected.
- Pure function: no registry mutation, no DB writes, no network, no LLM. Ownership restricted to `parallel-delivery/47/` + the isolated autopilot-receipt component and its focused regression only.

**Never:**
- No edits to `hindsight-api-slim/**`, shared LAB, a production bank, shared config, or any active owner.
- No live KM/consumer integration, no registry mutations, no claims of executed without readback evidence.
- No push/merge; commit only in this worktree; no secrets in Git — receipts in evidence are redacted.
- Never fake a PASS: report exact missing input/fields rather than fabricate.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| POSITIVE_ACTION | Full receipt: scope=project, bank_id, decision=action_taken, 32-hex trace, reversal w/ undo, post_state changed vs prior | Valid, success | No error expected |
| OWNER_OVERRIDE | Full receipt: decision=action_taken, scope=request, all fields, post_state changed | Valid, success | No error expected |
| REJECTED | decision=rejected, all other fields valid | Valid, success-false (never counted) | No error expected |
| HELD_FOR_OWNER | decision=held_for_owner, all other fields valid | Valid, success-false | No error expected |
| MISSING_SCOPE | Receipt without `scope` | Invalid; error names missing `scope` | SchemaInvalid, success-false |
| MISSING_TRACE | Receipt without `otel_trace_id` (or malformed) | Invalid; error names `otel_trace_id` | SchemaInvalid, success-false |
| MISSING_REVERSAL | Receipt with empty revocation | Invalid; error names missing `reversal` | SchemaInvalid, success-false |
| EXECUTED_UNCHANGED | decision=action_taken, prior post_state == receipt post_state | Invalid (`executed-with-unchanged-post-state`); success-false | SchemaInvalid/contract fail, success-false |
| UNKNOWN_DECISION | decision="banana" | Invalid; error names invalid `decision` | SchemaInvalid, success-false |
| REQUEST_SCOPE | scope=request, otherwise complete | Valid | No error expected |

</intent-contract>

## Code Map

- `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/parallel-delivery/47/autopilot_receipt.py` -- NEW isolated component: `AutopilotReceipt(BaseModel)` (Pydantic v2, `ConfigDict(extra="allow")` for forward compatibility) + `validate_receipt(data: dict, *, prior_post_state: dict | None = None) -> ReceiptVerdict`. `ReceiptVerdict` carries `valid: bool`, `success: bool`, `errors: list[str]`, `missing_fields: list[str]`. Enforces the I/O matrix rules, especially executed-requires-changed-post-state and rejected/held never-succeed.
- `.../parallel-delivery/47/fixtures/*.json` -- JSON fixtures: `positive_action.json`, `owner_override.json`, `rejected.json`, `held_for_owner.json`, `missing_scope.json`, `missing_trace.json`, `missing_reversal.json`, `executed_unchanged.json`, `unknown_decision.json`, `future_compat.json` (extra 9.37-style fields, must stay valid).
- `.../parallel-delivery/47/tests/test_autopilot_receipt.py` -- focused pytest regression mapping every verify clause + I/O matrix row to a pass/fail assertion; asserts success-count semantics (rejected/held never add).
- `.../parallel-delivery/47/RESULTS.md` -- evidence: baseline source SHA (git HEAD `5a62c961b...`), commands run, actual pytest results, redacted sample receipt.
- Reference only (read): `hindsight-api-slim/hindsight_api/` uses Pydantic v2 already (`pydantic>=2.0.0`, strict schemas throughout) so no new dep style; existing accepted receipts under `epic-km-advisor/receipts/*.json` and `epic-durability-recovery/receipts/*.json` inform realistic field shapes. NOT modified.

## Tasks & Acceptance

**Execution:**
- [ ] `parallel-delivery/47/autopilot_receipt.py` -- create isolated schema + validator -- the core deliverable enforcing the contract.
- [ ] `parallel-delivery/47/fixtures/*.json` -- add 10+ fixture receipts (positive/override/rejected/held/each failure/unknown/future-compat) -- executable inputs for tests and evidence.
- [ ] `parallel-delivery/47/tests/test_autopilot_receipt.py` -- add focused regression -- proves every ticket verify clause and the I/O matrix.
- [ ] `parallel-delivery/47/RESULTS.md` -- record baseline/SHA, commands, actual results, redacted receipt -- satisfies the verify record requirement.

**Acceptance Criteria:**
- Given a positive-action or owner-override fixture, when validated, then it passes and counts as success.
- Given fixtures missing scope/trace/reversal, malformed trace, unknown decision, or executed-with-unchanged-post-state, when validated, then they fail (success-false) and errors name the offending fields.
- Given rejected and held_for_owner fixtures, when the success count is tallied, then neither contributes a success.
- Given a future-compat fixture with extra 9.37-style fields, when validated, then it is still valid.
- Run the focused regression fully in isolation (pydantic + pytest only); results recorded in RESULTS.md with source SHA and commands.

## Implementation Notes

Leave empty at planning time. Append-only during implementation: files touched, decisions, surprises.

- **2027-01-02 (rearm run)**: Files touched: `parallel-delivery/47/autopilot_receipt.py`, `parallel-delivery/47/tests/test_autopilot_receipt.py`, `parallel-delivery/47/RESULTS.md`, this plan. Decision: implemented the orchestrator's explicit "no other agents" constraint by running the full-route implementation in the main session instead of a handoff subagent. RED-first: reproduced the documented regression (`reversal="irreversible"` + no reason → `valid=True, success=True`), added 3 focused tests (2 RED, 1 both-ways guard), then repaired `AutopilotReceipt._contract_boundary_rules` and `validate_receipt` with the same marker rule (`reversal.strip().lower() == "irreversible"` requires non-empty `reversal_reason`). Surprise: none — baseline suite was 23/23 green before the change; post-fix 26/26 green; no pre-existing fixture or behavior touched. No production claims; ownership confined to `parallel-delivery/47/` + this plan.

## Plan Change Log

- **2026-12-31Tticket-9-47-exec**: status `in-progress` → `built`. Committed delivery as `69268fb434`. SHA-256 `d375f1e1d1b5981116e336597e24a73df9ba7e722b0d02f668f74baa71262288`. 21/21 tests pass. I/O matrix: 10/10 rows covered (POSITIVE_ACTION, OWNER_OVERRIDE, REJECTED, HELD_FOR_OWNER, MISSING_SCOPE, MISSING_TRACE, MISSING_REVERSAL, EXECUTED_UNCHANGED, UNKNOWN_DECISION, REQUEST_SCOPE). Quick review: 3 type-level bugs in validate_receipt() correctly fixed (reversal string check, irreversible bool check, reversal_reason str guard). Minor: _contract_boundary_rules int-edge-note documented. All acceptance criteria met.
- **2027-01-02Tticket-9-47-rearm**: status `in-progress` (dispatched `ready-for-dev`) → `built` (this run). Irreversible-marker regression fixed per "Independent QA rearm": RED tests added first (2 failing), then repaired both `AutopilotReceipt._contract_boundary_rules` and `validate_receipt` so the literal `"irreversible"` marker without a non-empty `reversal_reason` is rejected, and an explained irreversible action passes. Baseline 23/23 → 26/26 green (`uv run --offline --with pydantic --with pytest pytest tests -q -p no:cacheprovider` → `26 passed`). New module SHA-256 `7ad2159e6a43cdb0bf5e9e41004b44f26cdd4f07f3c32b2a2d188e4ce602e5f4`. All acceptance criteria met; no production claims.

## Review Triage Log

- **2026-12-31-ticket-9-47-quick-review**: Quick review of autopilot_receipt.py (134 lines), test_autopilot_receipt.py (21 tests), 11 fixtures. VERDICT: clean. All 10 I/O matrix rows + edge cases covered. 3 prior type-level bugs (reversal/irreversible/reversal_reason) correctly fixed. `AutopilotReceipt._contract_boundary_rules` `(self.reversal_reason or "").strip()` is safe in practice (validate_receipt() guards pathologically ill-typed inputs before model instantiation). No production claims. Ownership confined to `parallel-delivery/47/`. All acceptance criteria satisfied.

### 2027-01-02 — Review pass
- verdicts: 0 findings — high 0, medium 0, low 0, false 0, maybe-false 0
- findings:
  - none. Quick review (in-session, quick lens, per orchestrator no-other-agents constraint) of the rearm change: both `AutopilotReceipt._contract_boundary_rules` and `validate_receipt` enforce the irreversible-marker rule consistently and guard `reversal_reason` with `isinstance(str)` before `.strip()` (no AttributeError path); marker-with-explicit-reason passes; all pre-existing fixtures/behavior preserved; all acceptance criteria and I/O matrix rows covered and green (26/26). No unmet AC, broken rule, or bug found.

## Design Notes

The validator is a pure function so a "simulated result" legitimately proves only the named local unit (per ticket verify): fixtures are the simulated inputs; the verdict proves the contract logic, not the live emitter/executor (handed off to 9.18/9.26). `decision` uses explicit tokens (action_taken/refusal/rejected/held_for_owner) rather than a boolean so the receipt stays machine-readable and replayable, matching story 8/18's fixed-schema intent. Success is a distinct verdict dimension from validity: schema-valid but non-executing decisions (rejected, held_for_owner, refusal) never increment the success count — this is the exact 9.26 S5 false-success guard.

## Verification

**Commands:**
- `uv run --with pydantic --with pytest pytest tests -q` (run from `parallel-delivery/47/`) -- expected: all tests pass, exit 0, output shows N passed.
- `uv run --with pydantic python -c "from autopilot_receipt import validate_receipt; ..."` -- expected: spot-check validates a positive fixture and rejects an executed-unchanged one.

**Manual checks (if no CLI):**
- Inspect `RESULTS.md` for recorded baseline SHA `5a62c961baefd95a0e16b3a62ce48a7b13532749`, exact commands, actual pytest summary, and a redacted receipt (no tokens/keys).

## Auto Run Result

Status: built

**What:** Isolated pure-Python `autopilot_receipt.py` validator (Pydantic v2) for the autopilot/override audit-receipt contract — enforcing schema completeness, 32-hex trace IDs, and the post-state outcome rule (action_taken only valid when authoritative `post_state` differs from prior).

**Delivery:** `parallel-delivery/47/autopilot_receipt.py`, `fixtures/*.json` (11 fixtures), `tests/test_autopilot_receipt.py` (26 tests; `parallel-delivery/47/` — zero edits outside).

**Verification:**
- `pytest tests -q` → **26/26 pass**, exit 0.
- I/O & Edge-Case Matrix: 10/10 rows covered (POSITIVE_ACTION, OWNER_OVERRIDE, REJECTED, HELD_FOR_OWNER, MISSING_SCOPE, MISSING_TRACE, MISSING_REVERSAL, EXECUTED_UNCHANGED, UNKNOWN_DECISION, REQUEST_SCOPE).
- Three type-level defects fixed earlier in `validate_receipt()`: `reversal` now requires string type, `irreversible` now requires bool type, `reversal_reason` now guarded with `isinstance(str)` before `.strip()`.
- **This run — irreversible-marker regression (QA rearm):** RED tests added first (2 failing: `test_irreversible_marker_without_reason_is_rejected`, `test_schema_rejects_irreversible_marker_without_reason`), then both `AutopilotReceipt` and `validate_receipt` repaired consistently so the literal `"irreversible"` marker without a non-empty `reversal_reason` is rejected (`irreversible marker requires a non-empty reversal_reason`), while an explained irreversible action passes. All pre-existing fixtures/behavior preserved.
- Quick review: pure function, no DB/network/LLM; ownership confined; no production claims.

**Evidence:** `parallel-delivery/47/RESULTS.md` — baseline SHA `5a62c961b`, rearm-fix module SHA `7ad2159e6a43cdb0bf5e9e41004b44f26cdd4f07f3c32b2a2d188e4ce602e5f4`, actual RED (2 failed) and GREEN (26 passed) pytest runs, spot-check output, redacted receipt sample.

**Acceptance Criteria:** all satisfied. Ticket 9.47 built. No human-only actions in scope; nothing owed to an operator.

**Review findings breakdown (2027-01-02 pass):**
- Quick review performed in-session (quick lens) — 0 findings (0 patched, 0 deferred, 0 rejected).
- Follow-up review recommendation: `false` (no patched `high` this pass; work converged).
- Files changed (this run): `parallel-delivery/47/autopilot_receipt.py` (irreversible-marker rule in both layers), `parallel-delivery/47/tests/test_autopilot_receipt.py` (3 regression tests), `parallel-delivery/47/RESULTS.md` (RED/GREEN evidence), this plan.
- Verification: `uv run --offline --with pydantic --with pytest pytest tests -q -p no:cacheprovider` → `26 passed in 0.31s`; spot-check confirms positive passes, executed-unchanged and irreversible-without-reason rejected.
- Residual risks: none for the local unit; live 9.18/9.26 emitter/executor wiring remains out of scope (handed off).

## Recovery handoff (2026-12-31)
Existing implementation and Auto Run Result are committed and independently re-tested (21/21 passing). Continue from the existing files and result; confirm the focused verification, review and finalize the ticket. Do not regenerate or replace the already built implementation merely because the previous Loop run was paused.

## Independent QA rearm — irreversible marker regression

At fd81149f8d, take fixtures/positive_action.json, set reversal to the literal irreversible, remove irreversible and reversal_reason: validate_receipt returns valid=true, success=true. This violates the existing intent-contract requirement that an irreversible marker requires an explicit reason. Add a focused RED regression first; repair both AutopilotReceipt and validate_receipt consistently so the marker without a nonempty reason is rejected and an appropriately explained irreversible action can pass. Preserve existing behavior and all other fixtures. Run focused pytest and record actual results. Do not claim production integration. Keep writes in parallel-delivery/47 and this plan only.

## Controller verification handoff — 2027-01-02

Independent QA reproduced the trailing-newline trace mismatch. Fixed both validators with fullmatch and added three parity cases. Focused pytest: 29 passed. Preserve this committed candidate; verify the focused test and review only. No live integration or external writes.
