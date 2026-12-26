---
title: "Bank lifecycle: empty flag, archive, delete gate"
type: feature
ticket: 9
created: '2026-12-26'
status: blocked
baseline_revision: 2f47770574ded5d55f422b128131bb2561fb969c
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
  - "On vps190, with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated QA token, extend or reuse artifacts/qa-bank-runner/run-qa-e2e.sh to register a fresh km-qa-* bank via an owner-confirmed registry entry, leave it with zero documents, and assert it appears flagged in the KM inventory as empty for owner review and STILL EXISTS after an observation window (never auto-deleted); record the exact inventory field/flag the deployed KM reports."
  - "Seed the QA bank with at least one sentinel fact, then archive it through the KM registry/administration surface and assert a new write is refused with a receipt that names the registry state (inactive/read-only); assert owner reads still return the seeded data (data retained); assert the Hindsight bank list still reports the bank active (archive changes the KM registry record only and never calls a Hindsight archive switch, since Hindsight banks have no archived state)."
  - "Attempt a bank DELETE with no verified backup/export and assert it is refused - no delete happens, the Hindsight bank and its data stay intact, and the registry entry (active or archived) is unchanged (a delete without a verified backup is refused)."
  - "Produce the verified export a delete requires (manifest with document/fact counts and per-item SHA-256), obtain the explicit owner approval, then run the approved delete and assert it leaves a registry tombstone (the deleted bank is recorded, not silently gone) and the Hindsight bank is physically gone; restore the export into a scratch bank and assert the document count and per-item digests match (the export is verified, per stories 15 and 38)."
  - "End a guest trust domain (per story 6/7 semantics) and assert the guest-* bank archives automatically - the registry records it inactive/read-only and a subsequent write is refused; the guest data is retained and never deleted."
  - "Save a run report (e.g. /var/tmp/km-qa-e2e/lifecycle/report-*.json) with one step per assertion (empty flag + still exists, archive refusal + data retained, delete-without-backup refusal, approved delete tombstone + verified export restore, guest-bank archive on trust-domain end) and return it to the orchestrator as the acceptance evidence."
blocked_at: "2026-12-26"
blocked_reason: "awaiting operator: On vps190, with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated QA token, extend or reuse artifacts/qa-bank-runner/run-qa-e2e.sh to register a fresh km-qa-* bank via an owner-confirmed registry entry, leave it with zero documents, and assert it appears flagged in the KM inventory as empty for owner review and STILL EXISTS after an observation window (never auto-deleted); record the exact inventory field/flag the deployed KM reports.; Seed the QA bank with at least one sentinel fact, then archive it through the KM registry/administration surface and assert a new write is refused with a receipt that names the registry state (inactive/read-only); assert owner reads still return the seeded data (data retained); assert the Hindsight bank list still reports the bank active (archive changes the KM registry record only and never calls a Hindsight archive switch, since Hindsight banks have no archived state).; Attempt a bank DELETE with no verified backup/export and assert it is refused - no delete happens, the Hindsight bank and its data stay intact, and the registry entry (active or archived) is unchanged (a delete without a verified backup is refused).; Produce the verified export a delete requires (manifest with document/fact counts and per-item SHA-256), obtain the explicit owner approval, then run the approved delete and assert it leaves a registry tombstone (the deleted bank is recorded, not silently gone) and the Hindsight bank is physically gone; restore the export into a scratch bank and assert the document count and per-item digests match (the export is verified, per stories 15 and 38).; End a guest trust domain (per story 6/7 semantics) and assert the guest-* bank archives automatically - the registry records it inactive/read-only and a subsequent write is refused; the guest data is retained and never deleted.; Save a run report (e.g. /var/tmp/km-qa-e2e/lifecycle/report-*.json) with one step per assertion (empty flag + still exists, archive refusal + data retained, delete-without-backup refusal, approved delete tombstone + verified export restore, guest-bank archive on trust-domain end) and return it to the orchestrator as the acceptance evidence."
---

# Bank lifecycle: empty flag, archive, delete gate

## Auto Run Result

Status: awaiting-operator

Investigation completed this run:

- Ticket resolves to `epic-km-orchestrator` story 9, covers R8, after story 2 (registry administration and integrity, plan `done`); it is the root of the lifecycle chain - stories 15 (`after: [9]`, archive is a KM registry state not a Hindsight bank state) and 38 (`after: [9, 15]`, archive takes the verified export that delete later requires) extend this story's archive/delete semantics and are still backlog.
- The KM under test is a **deployed production service**, not code in this repo: `hindsight-project-stargrad-knowledge-manager-1` on vps190 (see `artifacts/qa-bank-runner/README.md` and `run-qa-e2e.sh`, which is "prepared only - not executed"). The in-repo verification surface for this epic is `artifacts/qa-bank-runner/run-qa-e2e.sh`; it currently covers single-QA-bank isolation checks (bank ensure, seed two sentinels, operation wait, readback, tagged recall, reflect, cleanup) and does **not** implement the R8 lifecycle: empty/inventory flag, archive state, verified export, delete gate, or registry tombstone.
- Repo-wide grep found no KM lifecycle code in this worktree - no archive switch, no registry tombstone, no verified-export/backup gate, no empty-inventory flag. The `archive`/`lifecycle` strings that exist belong to unrelated subsystems (Hindsight daemon/embedded lifecycle, bank-transfer ZIP archive in the engine) and are not the KM orchestrator's registry lifecycle.
- The verify statement - "an empty bank appears flagged in inventory and still exists; an archived bank refuses a new write and keeps its data; a delete without a verified backup is refused; an approved delete leaves a tombstone" - requires **live operator action**: VPS docker access, the deployed KM container, the owner-gated QA token, and the KM's registry/inventory/archive/export/delete surface. These are outside the repo and belong to the human operator, per the dispatcher contract (`awaiting-operator`, never `blocked`).
- Everything an agent can do in-repo is enumerated under `operator_actions:` above. No agent-completable code change was committed this run because the R8 lifecycle semantics live on the deployed KM surface (inventory flag, registry archive state, verified export, tombstone) and cannot be truthfully asserted or implemented against an endpoint shape that is operator-verified, not repo-verified.

The plan is finalized as `awaiting-operator` with the operator deliverables listed above.

## Intent

**Problem:** R8 requires a registered bank with zero documents to be flagged in inventory for owner review (never auto-deleted), archive to mark it inactive (read-only, new writes refused, data retained), delete to be owner-only with explicit approval plus a verified backup/export and a registry tombstone, and a guest bank to archive when its trust domain ends. Nothing in the repo currently exercises or verifies this behavior, because the behavior lives on a deployed production Knowledge Manager.

**Approach:** Treat the deployed KM as the verification target. The in-repo deliverable is the prepared-only QA harness (`artifacts/qa-bank-runner/run-qa-e2e.sh`) plus an operator runbook (this plan's `operator_actions:` list) that drives the KM through the R8 lifecycle scenarios: an empty bank flagged and still present, an archive that refuses writes while retaining data, a refused delete without a verified backup, an approved delete leaving a registry tombstone with a verified export restore, and a guest bank archived when its trust domain ends.

## Boundaries & Constraints

**Always:**
- Only `km-qa-*` QA banks may be touched; production banks (`hermes`, `hermes-knowledge`) are refused by the harness guard.
- The token stays inside the container (`HINDSIGHT_API_TENANT_API_KEY`); it is never printed or logged.
- Archive marks a bank inactive only in the KM registry - it is read-only, new writes are refused, and data is retained; the Hindsight bank itself has no archived state (active|deleted only per story 15) and must still be listed active at the Hindsight surface.
- Delete is owner-only with explicit approval and a verified backup/export; it must be refused without them, and an approved delete leaves a registry tombstone.
- An empty bank is flagged for owner review and never auto-deleted.
- Agent-completable work only: nothing in this repo is mutated by the agent; the harness stays prepared-only and dry-run-verified, handed to the operator.

**Never:**
- No production mutation, no bank delete, no permission change, no live KM call from this repo.
- Do not fabricate a KM API shape that the repo does not verify; the exact inventory/archive/export/delete surface is enumerated for the operator to confirm against the deployed KM.
- Do not change Hindsight engine code, the KM policy, or the registry contents to make a test pass.
- `blocked` status is forbidden for this ticket: live-KM acceptance is operator-owned, so the terminal status is `awaiting-operator`, not `blocked`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| R8-EMPTY | Registered bank, zero documents | Flagged in inventory for owner review; still exists (never auto-deleted) | No auto-delete ever fires; flag is advisory |
| R8-ARCHIVE | Archived bank (registry inactive/read-only) | New write refused with receipt naming registry state; owner reads return retained data | Write refused; data never removed |
| R8-DELETE-NO-BACKUP | Delete attempt with no verified export | Refused; Hindsight bank, data, and registry entry unchanged | Refusal receipt, not counted as success |
| R8-DELETE-APPROVED | Owner approval + verified export | Delete runs; registry tombstone left; Hindsight bank physically gone | Tombstone recorded, never silent removal |
| R8-EXPORT-RESTORE | Restore verified export into scratch bank | Document count and per-item SHA-256 digests match | Mismatch fails the verification, delete withheld |
| R8-GUEST-ARCHIVE | Guest trust domain ends | Guest-* bank archived (inactive/read-only); subsequent writes refused; data retained | Archive automatic, never delete |

## Code Map

- `artifacts/qa-bank-runner/run-qa-e2e.sh` -- the in-repo one-command QA harness (prepared only, dry-run-verified). Guarded to `km-qa-*` banks only; refuses production banks; token expands in-container only; `--dry-run` prints commands and exits 0; report written to `$OUT_DIR/report-<ts>.json`. Currently covers bank ensure/seed/wait/readback/recall/cleanup - the R8 lifecycle scenarios (empty flag, archive, export, delete gate, tombstone) are NOT implemented and are enumerated for the operator.
- `artifacts/qa-bank-runner/README.md` -- deploy/run/dry-run instructions for the prepared harness on vps190 (`KM_CONTAINER=hindsight-project-stargrad-knowledge-manager-1`, `KM_API_URL=http://api:8888`, `OUT_DIR=/var/tmp/km-qa-e2e`).
- `_bmad-output/initiative-hindsight-trust/prd-km-orchestrator.md` -- D6 lifecycle policy (empty flagged, archive inactive/read-only/data-retained, delete owner-only + verified backup + tombstone, guest archive on trust-domain end) and D5 permissions; the contract the operator asserts against.
- `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/tickets/story-archive-is-a-km-registry-state-not-a-hindsight-bank-state.md` -- story 15 (after this story): archive is a registry state; Hindsight banks have no archived state; unarchive restores writes with no Hindsight change.
- `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/tickets/story-archive-takes-the-verified-export-that-delete-later-requires.md` -- story 38 (after 9 and 15): archiving is the export step (manifest, counts, per-item SHA-256); delete refused without the verified export; export restores into a scratch bank with matching counts/digests.

## Tasks & Acceptance

**Execution (operator-owned, enumerated in `operator_actions:`):**
- [ ] `artifacts/qa-bank-runner/run-qa-e2e.sh` -- extend/reuse on vps190 for the six R8 lifecycle scenarios (empty flag + still exists, archive refusal + data retained, delete-without-backup refusal, approved delete with tombstone + verified export restore, guest-bank archive on trust-domain end, per-scenario report) -- the in-repo harness is the prepared shell the operator drives.

**Acceptance Criteria:**
- Given a registered bank with zero documents, when the operator lists the KM inventory, then the bank appears flagged as empty for owner review and still exists after the observation window (never auto-deleted).
- Given an archived bank, when a new write is attempted, then the write is refused with a receipt naming the registry state (inactive/read-only), and an owner read still returns the retained data while the Hindsight bank list still reports it active.
- Given a bank with no verified backup/export, when a delete is attempted, then it is refused - no delete happens, the Hindsight bank and its data stay intact, and the registry entry is unchanged.
- Given an explicit owner approval and a verified export (manifest with document/fact counts and per-item SHA-256), when the delete runs, then it leaves a registry tombstone, the Hindsight bank is physically gone, and restoring the export into a scratch bank reproduces the document count and per-item digests.
- Given a guest trust domain that ends, when it terminates, then the guest-* bank archives automatically (registry inactive/read-only, subsequent writes refused) with its data retained and never deleted.

## Implementation Notes

This run is investigation + plan only. The R8 behavior under test lives on a deployed production Knowledge Manager (`hindsight-project-stargrad-knowledge-manager-1` on vps190); it is not code in this repo. The in-repo surface (`artifacts/qa-bank-runner/run-qa-e2e.sh`) is "prepared only - not executed" and does not implement any R8 scenario. Every agent-completable step (extend the harness with the six scenarios, keep the guards, keep dry-run verified) is enumerated under `operator_actions:` for the human operator, who owns the live VPS docker access, the deployed container, the owner-gated QA token, and the KM inventory/archive/export/delete/tombstone surface. Final status is `awaiting-operator` per the dispatcher contract; `blocked` would halt the whole run and is not used.

## Plan Change Log

(Empty - no review loopback occurred.)

## Review Triage Log

(Empty - no review pass occurred; finalized at `awaiting-operator` in the planning phase, matching accepted sibling plans 9.8/9.13/9.14/9.32 for this epic.)

## Design Notes

Why this is the correct altitude for the plan: the ticket's verify statement is about behavior of a deployed service (inventory flag, registry archive state, verified export, delete gate, tombstone) that the repo cannot exercise truthfully - the repo does not contain the KM, and inventing an HTTP/MCP surface would be fabrication. The established and accepted pattern in this epic (siblings 9.8/9.13/9.14/9.32, finalized `awaiting-operator` with `operator_actions:`) is to keep the in-repo harness prepared-only, document the design contract (D6 lifecycle policy, stories 15 and 38 semantics), and hand the live scenarios to the operator with a step-per-assertion runbook and a report file to return as acceptance evidence.

## Verification

**Commands (the only commands an agent can honestly run in-repo):**
- `bash -n artifacts/qa-bank-runner/run-qa-e2e.sh` -- expected: no syntax errors (existing harness; unchanged this run).
- `git status --short --branch` -- expected: clean tree after the plan commit; no agent-completable code change was made.

**Manual checks (operator, on completion of `operator_actions:`):**
- A `report-*.json` exists under the chosen `OUT_DIR` on vps190 with one step per R8 assertion (empty flag + still exists, archive refusal + data retained, delete-without-backup refusal, approved delete tombstone + verified export restore, guest-bank archive), and the orchestrator receives it as acceptance evidence.
