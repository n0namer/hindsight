---
title: "E2E acceptance of the five PRD scenarios"
type: feature
ticket: 12
created: '2027-01-02'
status: blocked
baseline_revision: 170e01bf8c3732ccc2f6efed7a1572de1201178f
route: oneshot
route_source: pinned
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
  - "On vps190 with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated HINDSIGHT_API_TENANT_API_KEY inside the container, copy artifacts/qa-bank-runner/run-qa-e2e.sh to /var/tmp/km-qa-e2e/ and run it (optionally --keep) so the five PRD acceptance scenarios execute against the km-qa-* QA banks and the report's scenarios[] records per-scenario ids and the SHA-256 of each response."
  - "Confirm the S2 guest-denial identity half on the deployed KM: with an identity-gated guest token, assert that a guest calling KM or hermes gets 401/403 (never lands in hermes) and that the guest reads back only its own guest-<slug> bank; record the evidence in the report."
  - "Confirm the S3 guest fan-out denied half: an identity-gated guest attempt at a fan-out recall is denied (401/403/404) while the owner fan-out in the suite keeps per-fact provenance; record the guest-denied evidence."
  - "Confirm the S4 no-caller-chosen-bank registry policy on the deployed KM: a recall/write naming a foreign or nonexistent bank is refused or overridden, the bank list before/after is unchanged, and a write tagged for a brand-new project slug creates only a project tag and never a new bank; record the before/after bank list."
  - "Confirm the S5 trust-domain creation: add an owner-confirmed guest registry entry for a guest domain, issue the first approved write, and verify it creates exactly guest-<slug> (lowercase, server-assigned) and that an ordinary new project creates only a tag; record the created bank id."
  - "Return the report-<ts>.json plus responses-<ts>/ (with scenarios[] per-scenario ids and SHA-256) to the orchestrator as the acceptance evidence; the orchestrator marks the ticket done after its own verification."
blocked_at: "2027-01-02"
blocked_reason: "awaiting operator: On vps190 with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated HINDSIGHT_API_TENANT_API_KEY inside the container, copy artifacts/qa-bank-runner/run-qa-e2e.sh to /var/tmp/km-qa-e2e/ and run it (optionally --keep) so the five PRD acceptance scenarios execute against the km-qa-* QA banks and the report's scenarios[] records per-scenario ids and the SHA-256 of each response.; Confirm the S2 guest-denial identity half on the deployed KM: with an identity-gated guest token, assert that a guest calling KM or hermes gets 401/403 (never lands in hermes) and that the guest reads back only its own guest-<slug> bank; record the evidence in the report.; Confirm the S3 guest fan-out denied half: an identity-gated guest attempt at a fan-out recall is denied (401/403/404) while the owner fan-out in the suite keeps per-fact provenance; record the guest-denied evidence.; Confirm the S4 no-caller-chosen-bank registry policy on the deployed KM: a recall/write naming a foreign or nonexistent bank is refused or overridden, the bank list before/after is unchanged, and a write tagged for a brand-new project slug creates only a project tag and never a new bank; record the before/after bank list.; Confirm the S5 trust-domain creation: add an owner-confirmed guest registry entry for a guest domain, issue the first approved write, and verify it creates exactly guest-<slug> (lowercase, server-assigned) and that an ordinary new project creates only a tag; record the created bank id.; Return the report-<ts>.json plus responses-<ts>/ (with scenarios[] per-scenario ids and SHA-256) to the orchestrator as the acceptance evidence; the orchestrator marks the ticket done after its own verification."
---

<intent-contract>

## Intent

**Problem:** The five PRD acceptance scenarios (multi-project isolation both directions; guest denial; owner fan-out with per-fact provenance and guest fan-out denied; no caller-chosen bank; trust-domain creation vs tag-only) exist only as prose in PRD `Acceptance Scenarios`. There is no one recorded E2E suite that runs all five together on the QA stand, storing per-scenario IDs and a SHA of each response, and the in-repo QA harness covers only single/two-bank isolation + fan-out envelope, not the full five-scenario suite.

**Approach:** Extend the prepared QA harness (`artifacts/qa-bank-runner/run-qa-e2e.sh`) into a five-scenario recorded suite that stores per-scenario IDs and a SHA-256 of each response in the report and stops on the first red scenario with its evidence. Scenarios that are honestly representable against the `km-qa-*` banks use the existing client surface; the operator-owned assertions (identity-gated guest admission, owner-confirmed registry entries, `guest-<slug>` bank creation on the deployed KM, `hermes` no-write readback) are recorded as MANUAL-gated steps with the operator contract documented and enumerated under `operator_actions:`. Final status is `awaiting-operator`; never `blocked`.

</intent-contract>

## Implementation Notes

Implementing (oneshot, in-session): delivered the in-repo five-scenario recorded
suite. `run-qa-e2e.sh` gained: a `--record-check <body> <ids>` local pure mode,
`sha_of`/`list_ids`/`scen` recording helpers, a `scenarios[]` array in the report,
a `noauth_call` bad-bearer helper for the S2 negative-auth check, and a `5c`
section that records S1 (isolation both directions), S2 (unauthenticated 401/403),
S3 (owner fan-out provenance via `FANOUT`/`ENV-ALL`/`STRIP-1`) and MANUAL-gates
S4/S5 and the identity-gated halves of S2/S3, stopping on any red scenario.
`artifacts/qa-bank-runner/README.md` documents the five-scenario suite and the
operator contract. Verified in-repo: `bash -n` 0, `--dry-run` 0, `--record-check`
0 (fixture). One bug caught during verification: the dry-run `scen` calls were
missing the `ids` argument (set `-u` aborted on `$6`); fixed by passing `""`.
`blocked` is forbidden for this ticket; finalized `awaiting-operator`.

## Plan Change Log

(Empty — no review loopback occurred.)

## Review Triage Log

(Empty — no review pass occurred; finalized at `awaiting-operator` in the planning phase, matching accepted sibling plans 8/13/14 for this epic.)

## Verification

**Commands (the only commands an agent can honestly run in-repo):**
- `bash -n artifacts/qa-bank-runner/run-qa-e2e.sh` -- expected: no syntax errors on the committed blob.
- `bash artifacts/qa-bank-runner/run-qa-e2e.sh --dry-run` -- expected: prints every docker exec/curl command, executes nothing, writes no report, exits 0.
- `bash artifacts/qa-bank-runner/run-qa-e2e.sh --record-check <fixture>` -- expected: local pure mode verifies per-scenario ID/SHA recording on a provided response body and exits 0.
- `git status --short --branch` -- expected: clean tree after the plan commit.

**Manual checks (operator, on completion of `operator_actions:`):**
- A `report-<ts>.json` plus `responses-<ts>/` exist under the chosen `OUT_DIR` on vps190 with a `scenarios[]` entry per PRD scenario carrying the scenario ids and the SHA-256 of each response and a verdict, and the orchestrator receives it as acceptance evidence.

## Auto Run Result

Status: awaiting-operator

This run built and committed the agent-completable deliverable and handed the
live-KM acceptance to the operator under `operator_actions:` above.

Done by the agent this run:
- Extended `artifacts/qa-bank-runner/run-qa-e2e.sh` into the five-scenario
  recorded suite (PRD `Acceptance Scenarios`), storing per-scenario ids and the
  SHA-256 of each response in the report's `scenarios[]`, with a red scenario
  stopping the run and reporting its evidence. `S1` (multi-project isolation,
  both directions) and the representable parts of `S2` (unauthenticated caller
  refused 401/403) and `S3` (owner fan-out with per-fact provenance, via the
  existing `FANOUT`/`ENV-ALL`/`STRIP-1` checks) run against the `km-qa-*` banks;
  the operator-owned assertions (identity-gated guest admission and guest
  fan-out denial, `hermes` no-write readback, no-caller-chosen-bank registry
  policy, `guest-<slug>` trust-domain creation) are recorded `MANUAL` with the
  operator contract, never a fabricated PASS.
- Added a local pure `--record-check <body> <ids>` mode that proves the
  per-scenario SHA/ID recording without any docker/container/token, and updated
  `artifacts/qa-bank-runner/README.md` with the five-scenario runbook and
  operator contract.
- Verified in-repo: `bash -n` exit 0, `--dry-run` exit 0 (prints commands,
  executes nothing, no report written), `--record-check` exit 0 on a fixture.

Not done by any agent (outside the repo, operator-owned, enumerated in
`operator_actions:`): provisioning/running the live QA stand on vps190 with the
owner-gated token, the identity-gated guest token, the owner-confirmed guest
registry entry, the `hermes` no-write readback and bank-list introspection, and
returning the `report-<ts>.json` + `responses-<ts>/` as the acceptance evidence.
This ticket is finished as far as an agent can take it; the orchestrator marks
the ticket done after its own verification.
