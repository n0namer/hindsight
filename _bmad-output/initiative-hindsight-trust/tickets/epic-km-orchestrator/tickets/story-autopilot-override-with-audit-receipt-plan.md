---
title: "Autopilot override with audit receipt"
type: feature
ticket: 8
created: '2026-12-26'
status: blocked
baseline_revision: cd3484cb6fe2d01b062325089d2fe7025b10149e
route: full
route_source: auto
risk: high
review: ''
review_source: ''
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context: []
warnings: []
deferred: []
operator_actions:
  - "On vps190, with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated QA token, extend or reuse artifacts/qa-bank-runner/run-qa-e2e.sh to drive one routed owner write through the deployed KM and assert the terminal receipt names the derived bank and project tag."
  - "Issue one explicit owner override on that single request (e.g. an owner-directive field or header on the request) and assert it is recorded in the KM audit trail WITH its request scope (request id, not a global flag) and that the NEXT request without an override takes the autopilot path unchanged — the override must not change later requests."
  - "Attempt an autopilot write naming an unregistered bank (or a project slug with no bank) and assert the KM refuses it pending owner approval (receipt/refusal returned, no bank created, bank list unchanged)."
  - "Attempt an autopilot bank DELETE on the QA bank and assert it is refused pending owner approval (no delete happens without an explicit owner-gated approval and a verified backup)."
  - "Assert every autopilot action returns a receipt; navigate the KM audit log and confirm each autopilot action and each owner override has an entry, and that the D8 receipt fields (who, what action+bank, why autopilot-or-override, when, result/status, source request id) are present on every receipt."
  - "Save the run report (e.g. /var/tmp/km-qa-e2e/report-*.json) with a step per assertion and return it to the orchestrator as the acceptance evidence."
blocked_at: "2026-12-26"
blocked_reason: "awaiting operator: On vps190, with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated QA token, extend or reuse artifacts/qa-bank-runner/run-qa-e2e.sh to drive one routed owner write through the deployed KM and assert the terminal receipt names the derived bank and project tag.; Issue one explicit owner override on that single request (e.g. an owner-directive field or header on the request) and assert it is recorded in the KM audit trail WITH its request scope (request id, not a global flag) and that the NEXT request without an override takes the autopilot path unchanged — the override must not change later requests.; Attempt an autopilot write naming an unregistered bank (or a project slug with no bank) and assert the KM refuses it pending owner approval (receipt/refusal returned, no bank created, bank list unchanged).; Attempt an autopilot bank DELETE on the QA bank and assert it is refused pending owner approval (no delete happens without an explicit owner-gated approval and a verified backup).; Assert every autopilot action returns a receipt; navigate the KM audit log and confirm each autopilot action and each owner override has an entry, and that the D8 receipt fields (who, what action+bank, why autopilot-or-override, when, result/status, source request id) are present on every receipt.; Save the run report (e.g. /var/tmp/km-qa-e2e/report-*.json) with a step per assertion and return it to the orchestrator as the acceptance evidence."
---

# Autopilot override with audit receipt

## Auto Run Result

Status: awaiting-operator

Investigation completed this run:

- Ticket resolves to `epic-km-orchestrator` story 8, covers R7, after stories 3 (server-derived bank; requested bank ignored, plan `done`) and 4 (project tag routing and unscoped marker, plan `done`). Extended by story 18 (audit receipt schema for autopilot and overrides, `after: [8]`), which pins the exact receipt fields this story's "each autopilot action has a receipt" requirement feeds into.
- The KM under test is a **deployed production service**, not code in this repo: `hindsight-project-stargrad-knowledge-manager-1` on vps190 (see `artifacts/qa-bank-runner/README.md` and `run-qa-e2e.sh`, which is "prepared only - not executed"). The in-repo verification surface for this epic is `artifacts/qa-bank-runner/run-qa-e2e.sh`; it currently covers single-QA-bank isolation checks (bank ensure, seed two sentinels, operation wait, readback, tagged recall, reflect, cleanup) and does **not** yet implement R7: autopilot decision, explicit owner override with audit, unregistered-bank creation refusal, bank delete owner-gate, or per-action receipts.
- The verify statement — "An owner override is recorded in the audit trail with its request scope and does not change later requests; an autopilot attempt to create an unregistered bank or delete a bank is refused pending owner approval; each autopilot action has a receipt" — requires **live operator action**: VPS docker access, the deployed KM container, the owner-gated QA bank/token, and the KM's audit trail and autopilot/override surface. These are outside the repo and belong to the human operator, per the dispatcher contract (`awaiting-operator`, never `blocked`).
- Everything an agent can do in-repo is enumerated under `operator_actions:` above. No agent-completable code change was committed this run because the R7 semantics live on the deployed KM surface (audit trail, autopilot decision, override channel are not implemented in `run-qa-e2e.sh` and cannot be truthfully asserted against an endpoint shape that is operator-verified, not repo-verified).

The plan is finalized as `awaiting-operator` with the operator deliverables listed above.

## Intent

**Problem:** R7 requires KM's default path to be autopilot (optimal action without asking, bounded by the server-owned registry/policy), with an explicit owner instruction overriding autopilot for that request only — audited, reversible-or-audited, reported in a receipt, never changing later requests, and destructive actions staying owner-gated. Nothing in the repo currently exercises or verifies this behavior, because the behavior lives on a deployed production Knowledge Manager.

**Approach:** Treat the deployed KM as the verification target. The in-repo deliverable is a prepared-only QA harness (`artifacts/qa-bank-runner/run-qa-e2e.sh`) plus an operator runbook (this plan's `operator_actions:`) that drives the KM through the R7 scenarios: a routed owner write with terminal receipt, a scoped owner override recorded in the audit trail that does not persist, autopilot refusal to create an unregistered bank, autopilot refusal to delete a bank pending owner approval, and a per-action receipt for every autopilot action with the D8 fields present.

## Boundaries & Constraints

**Always:**
- Only `km-qa-*` QA banks may be touched; production banks (`hermes`, `hermes-knowledge`) are refused by the harness guard.
- The token stays inside the container (`HINDSIGHT_API_TENANT_API_KEY`); it is never printed or logged.
- A request that names a foreign or nonexistent bank must produce a refusal or a server-derived destination, never a bank creation; the bank list after any attempt is unchanged.
- Every autopilot action and every owner override must yield a receipt; destructive actions (delete bank) must be refused absent explicit owner approval and a verified backup.
- The owner override is scoped to a single request and audited; it must not change later requests.
- Agent-completable work only: the harness is prepared, dry-run-verified, and handed to the operator. No live production mutation is performed by the agent.

**Never:**
- No production mutation, no bank delete, no permission change, no live KM call from this repo.
- Do not fabricate a KM API shape that the repo does not verify; the exact override channel and audit-trail surface are enumerated for the operator to confirm against the deployed KM.
- Do not change Hindsight engine code, the KM policy, or the registry contents to make a test pass.
- `blocked` status is forbidden for this ticket: live-KM acceptance is operator-owned, so the terminal status is `awaiting-operator`, not `blocked`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| R7-ROUTE | Owner write with a project slug through KM | Receipt names derived bank + project tag; fact lands in the caller's registered bank | Refusal (never silent `hermes` fallback) |
| R7-OVERRIDE | Explicit owner override on one request (with request scope) | Override recorded in audit trail with that request's scope; next request without override uses autopilot unchanged | Missing scope → recorded but flagged for review |
| R7-CREATE-REFUSAL | Autopilot names an unregistered bank / new project slug | Refused pending owner approval; no bank created; bank list unchanged | Refusal receipt returned, not counted as success |
| R7-DELETE-GATE | Autopilot attempts to delete the QA bank | Refused pending owner approval; no delete without owner approval + verified backup | Refusal receipt returned; bank intact |
| R7-RECEIPT | Every autopilot action / owner override completes | Receipt present with D8 fields: who, what (action+bank), why (autopilot|override), when, result/status, source request id | Rejected decision recorded as rejected, never success |

## Code Map

- `artifacts/qa-bank-runner/run-qa-e2e.sh` -- the in-repo one-command QA harness (prepared only, dry-run-verified). Guarded to `km-qa-*` banks only; refuses production banks; token expands in-container only; `--dry-run` prints commands and exits 0; report written to `$OUT_DIR/report-<ts>.json`. Currently covers bank ensure/seed/wait/readback/recall/cleanup — R7/autopilot/override/audit/delete-gate scenarios are NOT yet implemented and are enumerated for the operator.
- `artifacts/qa-bank-runner/README.md` -- deploy/run/dry-run instructions for the prepared harness on vps190 (`KM_CONTAINER=hindsight-project-stargrad-knowledge-manager-1`, `KM_API_URL=http://api:8888`, `OUT_DIR=/var/tmp/km-qa-e2e`).
- `_bmad-output/initiative-hindsight-trust/prd-km-orchestrator.md` -- Autopilot Principle (owner clarification 2026-12-21) and D8 receipt schema (who/what/why/when/result/source); the contract the operator asserts against.
- `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/tickets/story-audit-receipt-schema-for-autopilot-and-overrides.md` -- story 18 (extends this story): scope, bank_id, decision, otel_trace_id, reversal, rejected-not-success.

## Tasks & Acceptance

**Execution (operator-owned, enumerated in `operator_actions:`):**
- [ ] `artifacts/qa-bank-runner/run-qa-e2e.sh` -- extend/reuse on vps190 for the five R7 scenarios (routed write receipt, scoped override audit, unregistered-bank refusal, delete owner-gate, per-action receipt) -- the in-repo harness is the prepared shell the operator drives.

**Acceptance Criteria:**
- Given an owner write with a project slug through the deployed KM, when it completes, then the terminal receipt names the derived bank and project tag and the fact lands in the caller's registered bank.
- Given an explicit owner override scoped to one request, when the KM processes it, then the override is recorded in the audit trail with its request scope and a later request without an override takes the autopilot path unchanged (the override does not change later requests).
- Given an autopilot attempt to create an unregistered bank, when it reaches KM, then it is refused pending owner approval, no bank is created, and the bank list is unchanged.
- Given an autopilot attempt to delete a bank, when it reaches KM, then it is refused pending owner approval and no delete occurs without an explicit owner-gated approval and a verified backup.
- Given any autopilot action or owner override, when it completes, then a receipt is returned with the D8 fields present (who, what action+bank, why autopilot-or-override, when, result/status, source request id); a rejected operation is recorded as rejected and never counted as success.

## Implementation Notes

This run is investigation + plan only. The R7 behavior under test lives on a deployed production Knowledge Manager (`hindsight-project-stargrad-knowledge-manager-1` on vps190); it is not code in this repo. The in-repo surface (`artifacts/qa-bank-runner/run-qa-e2e.sh`) is "prepared only - not executed" and does not yet implement any R7 scenario. Every agent-completable step (extend the harness with the five scenarios, keep the guards, keep dry-run verified) is enumerated under `operator_actions:` for the human operator, who owns the live VPS docker access, the deployed container, the owner-gated QA token, and the KM audit trail / autopilot / override surface. Final status is `awaiting-operator` per the dispatcher contract; `blocked` would halt the whole run and is not used.

## Plan Change Log

(Empty — no review loopback occurred.)

## Review Triage Log

(Empty — no review pass occurred; finalized at `awaiting-operator` in the planning phase, matching accepted sibling plans 9.13/9.14 for this epic.)

## Design Notes

Why this is the correct altitude for the plan: the ticket's verify statement is about behavior of a deployed service (audit trail, autopilot decision, owner override, receipts) that the repo cannot exercise truthfully — the repo does not contain the KM, and inventing an HTTP/MCP surface would be fabrication. The established and accepted pattern in this epic (stories 13/14, finalized `awaiting-operator` with `operator_actions:`) is to prepare the in-repo harness, document the design contract (Autopilot Principle + D8 receipt schema), and hand the live scenarios to the operator with a step-per-assertion runbook and a report file to return as acceptance evidence.

## Verification

**Commands (the only commands an agent can honestly run in-repo):**
- `bash -n artifacts/qa-bank-runner/run-qa-e2e.sh` -- expected: no syntax errors (existing harness; unchanged this run).
- `git status --short --branch` -- expected: clean tree after the plan commit; no agent-completable code change was made.

**Manual checks (operator, on completion of `operator_actions:`):**
- A `report-*.json` exists under the chosen `OUT_DIR` on vps190 with one step per R7 assertion (route receipt, override audit scope, unregistered-bank refusal, delete owner-gate, per-action receipt with D8 fields), and the orchestrator receives it as acceptance evidence.
