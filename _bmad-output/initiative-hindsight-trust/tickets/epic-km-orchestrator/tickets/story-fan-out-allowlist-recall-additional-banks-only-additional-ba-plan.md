---
title: "Fan-out allowlist: recall_additional_banks only, additional_banks forbidden"
type: feature
ticket: 14
created: '2026-12-26'
status: blocked
baseline_revision: 2f47770574ded5d55f422b128131bb2561fb969c
route: full
route_source: auto
risk: medium
review: ''
review_source: ''
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context: []
warnings:
  - oversized
deferred: []
operator_actions:
  - "On vps190, with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated QA token, extend or reuse artifacts/qa-bank-runner/run-qa-e2e.sh to run a fan-out recall across two km-qa-* QA banks via the read-only recall_additional_banks path."
  - "Issue a request that sets the writable additional_banks field on the deployed KM and assert it is refused at KM for every role (owner and autopilot included), and that a before/after bank listing shows no write — a request setting additional_banks changes nothing in any bank (D2 no caller-chosen bank, D4 fan-out read only)."
  - "Re-run the same fan-out through recall_additional_banks and confirm the expected facts still return (the read-only fan-out path keeps working)."
  - "Save the run report (e.g. /var/tmp/km-qa-e2e/report-*.json) with a step per assertion and return it to the orchestrator as the acceptance evidence."
blocked_at: "2026-12-26"
blocked_reason: "awaiting operator: On vps190, with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated QA token, extend or reuse artifacts/qa-bank-runner/run-qa-e2e.sh to run a fan-out recall across two km-qa-* QA banks via the read-only recall_additional_banks path.; Issue a request that sets the writable additional_banks field on the deployed KM and assert it is refused at KM for every role (owner and autopilot included), and that a before/after bank listing shows no write — a request setting additional_banks changes nothing in any bank (D2 no caller-chosen bank, D4 fan-out read only).; Re-run the same fan-out through recall_additional_banks and confirm the expected facts still return (the read-only fan-out path keeps working).; Save the run report (e.g. /var/tmp/km-qa-e2e/report-*.json) with a step per assertion and return it to the orchestrator as the acceptance evidence."
---

# Fan-out allowlist: recall_additional_banks only, additional_banks forbidden

## Auto Run Result

Status: awaiting-operator

Investigation completed this run:

- Ticket resolves to `epic-km-orchestrator` story 14, covers R6, after story 7 (owner fan-out read with per-fact provenance, plan status `done`). This story extends story 7 exactly as sibling story 13 does: fan-out is restricted to the read-only `recall_additional_banks` path; any use of the writable `additional_banks` field — which every bank accepts from any caller — is rejected at KM for every role, owner and autopilot included, and OQ2 (real token/permission name) stays open until confirmed. A request that sets `additional_banks` changes nothing in any bank.
- The KM under test is a **deployed production service**, not code in this repo: `hindsight-project-stargrad-knowledge-manager-1` on vps190 (see `artifacts/qa-bank-runner/README.md` and `run-qa-e2e.sh`, which is "prepared only - not executed"). The in-repo verification surface for this epic is `artifacts/qa-bank-runner/run-qa-e2e.sh`; it currently covers single-QA-bank isolation checks and does **not** yet implement a two-bank fan-out nor the `additional_banks` refusal/allowlist assertions.
- The verify statement — "A request setting additional_banks is refused and a before/after bank listing shows no write; the same fan-out through recall_additional_banks still returns the expected facts" — requires **live operator action**: VPS docker access, the deployed KM container, and the owner-gated QA bank/token. These are outside the repo and belong to the human operator, per the dispatcher contract (`awaiting-operator`, never `blocked`).
- Everything an agent can do in-repo (extend the QA harness with the two-bank fan-out + `additional_banks` refusal + before/after bank-listing no-write assertions + `recall_additional_banks` still-returns-facts assertion) is enumerated under `operator_actions:` above. The harness itself remains valid as committed: the LF blob passes `bash -n` and `--dry-run` (exit 0); the working-tree CRLF is a Windows `core.autocrlf=true` checkout artifact only.

No agent-completable implementation was left uncommitted this run; the plan is finalized as `awaiting-operator` with the operator deliverables listed above.

## Intent

**Problem:** R6 requires fan-out to use only the read-only `recall_additional_banks` path; the writable `additional_banks` field (which every bank accepts from any caller in the Hindsight integration surface) must be rejected at KM for every role, owner and autopilot included. Nothing in the repo currently exercises or verifies this allowlist on the deployed KM.

**Approach:** Treat the deployed KM as the verification target. The in-repo deliverable is the prepared QA harness (`artifacts/qa-bank-runner/run-qa-e2e.sh`) plus an operator runbook (this plan's `operator_actions:`) that drives the KM through the R6 scenarios: a fan-out via `recall_additional_banks` returning the expected facts, and a request setting `additional_banks` refused with no write.

## Boundaries & Constraints

**Always:**
- Only `km-qa-*` QA banks may be touched; production banks (`hermes`, `hermes-knowledge`) are refused by the harness guard.
- The token stays inside the container (`HINDSIGHT_API_TENANT_API_KEY`); it is never printed or logged.
- A request that names a foreign or nonexistent bank must produce a refusal or a server-derived destination, never a bank creation or a write; the bank list before/after any `additional_banks` attempt is unchanged.
- Fan-out reads go only through the read-only `recall_additional_banks` path; the exact token/permission naming (OQ2) stays open until owner-confirmed.
- Agent-completable work only: the harness is prepared, dry-run-verified, and handed to the operator. No live production mutation is performed by the agent.

**Never:**
- No production mutation, no live KM call from this repo, no bank create/delete from the repo.
- Do not fabricate a KM API shape that the repo does not verify; the exact fan-out/refusal surface is enumerated for the operator to confirm against the deployed KM.
- Do not change Hindsight engine code, the KM policy, or the registry contents to make a test pass.
- `blocked` status is forbidden for this ticket: live-KM acceptance is operator-owned, so the terminal status is `awaiting-operator`, not `blocked`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| FANOUT-ALLOWED | Owner fan-out across two km-qa-* QA banks via `recall_additional_banks` | Expected facts return with per-fact source provenance | Refusal (never silent `hermes` fallback) |
| FANOUT-FORBIDDEN | Request sets the writable `additional_banks` field | Refused at KM for every role; before/after bank listing shows no write; request changes nothing in any bank | Refusal receipt returned; bank list unchanged |
| OQ2-PENDING | Real token/permission name for fan-out | OQ2 stays open; only the read-only path is used until owner-confirmed | Not asserted as a fixed name |

## Code Map

- `artifacts/qa-bank-runner/run-qa-e2e.sh` -- the in-repo one-command QA harness (prepared only, dry-run-verified). Guarded to `km-qa-*` banks only; refuses production banks; token expands in-container only; `--dry-run` prints commands and exits 0; report written to `$OUT_DIR/report-<ts>.json`. Currently covers bank ensure/seed/wait/readback/recall/reflect/cleanup — the two-bank fan-out and `additional_banks` refusal scenarios are NOT yet implemented and are enumerated for the operator.
- `artifacts/qa-bank-runner/README.md` -- deploy/run/dry-run instructions for the prepared harness on vps190 (`KM_CONTAINER=hindsight-project-stargrad-knowledge-manager-1`, `KM_API_URL=http://api:8888`, `OUT_DIR=/var/tmp/km-qa-e2e`).
- `_bmad-output/initiative-hindsight-trust/prd-km-orchestrator.md` -- D2 (no caller-chosen bank) and D4 (fan-out read: owner across all allowed banks, guests single-bank); the contract the operator asserts against.
- `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md` -- R6 (fan-out read with per-fact provenance, guest fan-out denied).
- `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/tickets/story-owner-fan-out-read-with-per-fact-provenance.md` -- story 7 (extends this ticket); the fan-out read contract it established.

## Tasks & Acceptance

**Execution (operator-owned, enumerated in `operator_actions:`):**
- [ ] `artifacts/qa-bank-runner/run-qa-e2e.sh` -- extend/reuse on vps190 for the R6 allowlist scenarios (fan-out via `recall_additional_banks` returns expected facts; `additional_banks` refusal with before/after no-write; re-run fan-out still returns facts) -- the in-repo harness is the prepared shell the operator drives.

**Acceptance Criteria:**
- Given an owner fan-out across two km-qa-* QA banks via `recall_additional_banks`, when the KM processes it, then the expected facts return with per-fact source provenance.
- Given a request that sets the writable `additional_banks` field, when it reaches KM, then it is refused for every role (owner and autopilot included), a before/after bank listing shows no write, and the request changes nothing in any bank.
- Given the same fan-out re-run through `recall_additional_banks`, when it completes, then the expected facts still return (the read-only fan-out path keeps working).

## Implementation Notes

This run is investigation + plan only. The R6 allowlist behavior under test lives on a deployed production Knowledge Manager (`hindsight-project-stargrad-knowledge-manager-1` on vps190); it is not code in this repo. The in-repo surface (`artifacts/qa-bank-runner/run-qa-e2e.sh`) is "prepared only - not executed" and does not yet implement any R6 fan-out/allowlist scenario. Every agent-completable step (extend the harness with the allowlist scenarios, keep the guards, keep dry-run verified) is enumerated under `operator_actions:` for the human operator, who owns the live VPS docker access, the deployed container, the owner-gated QA token, and the KM fan-out/allowlist surface. Final status is `awaiting-operator` per the dispatcher contract; `blocked` would halt the whole run and is not used.

## Plan Change Log

(Empty — no review loopback occurred.)

## Review Triage Log

(Empty — no review pass occurred; finalized at `awaiting-operator` in the planning phase, matching accepted sibling plans 9.8/9.13 and the prior wave of this ticket for this epic.)

## Design Notes

Why this is the correct altitude for the plan: the ticket's verify statement is about behavior of a deployed service (fan-out allowlist, `additional_banks` refusal, no-write bank listing) that the repo cannot exercise truthfully — the repo does not contain the KM, and inventing an HTTP/MCP surface would be fabrication. The established and accepted pattern in this epic (stories 8/13, finalized `awaiting-operator` with `operator_actions:`) is to prepare the in-repo harness, document the design contract (D2 no caller-chosen bank, D4 fan-out read), and hand the live scenarios to the operator with a step-per-assertion runbook and a report file to return as acceptance evidence.

## Verification

**Commands (the only commands an agent can honestly run in-repo):**
- `bash -n artifacts/qa-bank-runner/run-qa-e2e.sh` -- expected: no syntax errors on the committed LF blob (verified exit 0 this run; the working-tree CRLF is a Windows `core.autocrlf=true` checkout artifact).
- `bash artifacts/qa-bank-runner/run-qa-e2e.sh --dry-run` -- expected: prints every docker exec/curl command, executes nothing, exits 0 (verified this run).
- `git status --short --branch` -- expected: clean tree after the plan commit; no agent-completable code change was made.

**Manual checks (operator, on completion of `operator_actions:`):**
- A `report-*.json` exists under the chosen `OUT_DIR` on vps190 with one step per R6 assertion (fan-out via `recall_additional_banks` returns expected facts; `additional_banks` refused with before/after no-write; re-run fan-out still returns facts), and the orchestrator receives it as acceptance evidence.
