---
title: "Environment suffix in bank naming"
type: feature
ticket: 32
created: '2026-12-26'
status: blocked
baseline_revision: cd3484cb6fe2d01b062325089d2fe7025b10149e
route: full
route_source: auto
risk: medium
review: ''
review_source: ''
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context: []
warnings: []
deferred: []
operator_actions:
  - "On the deployed KM stack (staging app and production app on vps190, docker/coolify access), confirm each instance's deployment config server-assigns its environment marker (e.g. the env part of the bank id, or an `env:` delegation in the registry/deployment env) for staging and production respectively; assert a caller request that supplies an env/bank-name is ignored or rejected, never honored."
  - "Seed a staging-registry entry and a production-registry entry for the SAME tenant/user, and assert each resolves to a DISTINCT bank id carrying `env:staging` and `env:prod` respectively (e.g. `tenant:<t>:user:<u>:env:staging` vs `tenant:<t>:user:<u>:env:prod`); save both resolved ids."
  - "Write one sentinel fact through each environment's bank, then recall from the other environment; assert the recall in one never returns the other environment's facts (cross-env isolation in both directions)."
  - "Enumerate the bank ids returned by the registry/list tool across both environments and assert none contains a session id, timestamp (e.g. a `20YYMMDD`/`20YY-MM-DD` fragment) or branch name; if one does, flag the derivation and remediate it server-side."
  - "Confirm the env marker is redacted consistently with story 21's policy: a guest-visible registry field (redacted display id) contains no `env:`/`tenant:`/`user:` substring, while the raw id stays server-side only; record which fields keep the raw id."
  - "Save a run report (e.g. `/var/tmp/km-qa-e2e/env-suffix/report-*.json`) with one step per assertion and return it to the orchestrator as the acceptance evidence."
blocked_at: "2026-12-26"
blocked_reason: "awaiting operator: On the deployed KM stack (staging app and production app on vps190, docker/coolify access), confirm each instance's deployment config server-assigns its environment marker (e.g. the env part of the bank id, or an `env:` delegation in the registry/deployment env) for staging and production respectively; assert a caller request that supplies an env/bank-name is ignored or rejected, never honored.; Seed a staging-registry entry and a production-registry entry for the SAME tenant/user, and assert each resolves to a DISTINCT bank id carrying `env:staging` and `env:prod` respectively (e.g. `tenant:<t>:user:<u>:env:staging` vs `tenant:<t>:user:<u>:env:prod`); save both resolved ids.; Write one sentinel fact through each environment's bank, then recall from the other environment; assert the recall in one never returns the other environment's facts (cross-env isolation in both directions).; Enumerate the bank ids returned by the registry/list tool across both environments and assert none contains a session id, timestamp (e.g. a `20YYMMDD`/`20YY-MM-DD` fragment) or branch name; if one does, flag the derivation and remediate it server-side.; Confirm the env marker is redacted consistently with story 21's policy: a guest-visible registry field (redacted display id) contains no `env:`/`tenant:`/`user:` substring, while the raw id stays server-side only; record which fields keep the raw id.; Save a run report (e.g. `/var/tmp/km-qa-e2e/env-suffix/report-*.json`) with one step per assertion and return it to the orchestrator as the acceptance evidence."
---

# Environment suffix in bank naming

## Auto Run Result

Status: awaiting-operator

Investigation completed this run:

- Ticket resolves to `epic-km-orchestrator` story 32, covers R4, after stories 1 (registry schema and one routed write, plan `done`) and 2 (registry administration and integrity, plan `done`); extended by story 21 (registry redaction policy for bank ids that embed tenant/user, still `backlog`), whose redaction of `env:` this story's scheme feeds into. Sibling live-KM stories 8/13/14 were finalized `awaiting-operator` with `operator_actions:` (plan-only commits a8ec1f5beb, ee1fd1ff8b) because their acceptance lives on the deployed Knowledge Manager.
- The KM under test is a **deployed production service**, not code in this repo: `hindsight-project-stargrad-knowledge-manager-1` on vps190 (see `artifacts/qa-bank-runner/README.md` and `run-qa-e2e.sh`, which is "prepared only - not executed"). No `tenant:{t}:user:{u}:env:{e}` bank-id scheme, no `env:` suffix derivation, and no `env:*`/registry bank-naming code exists anywhere in this worktree (verified by repo-wide grep); the `env:` strings present are caller-side tag examples, not bank-id construction. The sibling `hindsight-knowledge-manager` repo configures `MEMORY_BANK_ID`/`KNOWLEDGE_BANK_ID` from env and does not implement the scheme.
- The verify statement — "a staging and a production registry entry for the same tenant/user resolve to distinct bank ids carrying env:staging and env:prod; a recall in one never returns the other's facts; no bank id contains a session id, timestamp or branch name" — requires **live operator action**: two physically distinct deployed environments (staging + production) with distinct registry entries, cross-environment recall, and the deployed KM's registry/list surface. These are outside the repo and belong to the human operator, per the dispatcher contract (`awaiting-operator`, never `blocked`).
- Everything an agent can do in-repo is enumerated under `operator_actions:` above. No agent-completable code change was committed this run because the env suffix is server-assigned from deployment config on the deployed KM; there is no in-repo code path that constructs a bank id to change, and inventing an API/deployment shape the repo does not verify would be fabrication.

The plan is finalized as `awaiting-operator` with the operator deliverables listed above.

## Intent

**Problem:** Bank ids must follow the stable scheme `tenant:{t}:user:{u}:env:{e}` so staging and production of the same tenant/user resolve to physically distinct banks that cannot collide or leak into each other, with `env` server-assigned (never caller input) and redacted under story 21's policy — and no session id, timestamp or branch name may ever be part of a bank id. Nothing in the repo currently exercises or verifies this, because the behavior lives on a deployed production Knowledge Manager.

**Approach:** Treat the deployed KM (staging + production) as the verification target. The in-repo deliverable is a prepared QA harness reference plus this operator runbook (`operator_actions:`) that drives the KM through the environment-suffix scenarios: distinct staged/prod bank ids for the same tenant/user, cross-env recall isolation, no session/timestamp/branch fragment in any bank id, and env redaction per story 21.

## Boundaries & Constraints

**Always:**
- Only `km-qa-*` QA banks may be touched by the harness; production banks (`hermes`, `hermes-knowledge`) are refused by its guard.
- The env marker is derived server-side from deployment config; a caller-supplied env/bank name must be ignored or rejected, never honored.
- Staging and production are physically distinct banks for the same tenant/user; a recall in one must never return the other's facts.
- No bank id may contain a session id, timestamp or branch name.
- The token stays inside the container (`HINDSIGHT_API_TENANT_API_KEY`); it is never printed or logged.
- Agent-completable work only: the harness is prepared and dry-run-verified, and the live scenarios are handed to the operator. No live production mutation is performed by the agent.

**Never:**
- No production mutation, no bank creation/delete, no permission change, no live KM call from this repo.
- Do not fabricate a KM API or deployment shape that the repo does not verify; the exact derivation channel is enumerated for the operator to confirm against the deployed stack.
- Do not change Hindsight engine code, the KM policy, or registry contents to make a test pass.
- `blocked` status is forbidden for this ticket: live-KM acceptance is operator-owned, so the terminal status is `awaiting-operator`, not `blocked`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| ENV-DISTINCT | Same tenant/user registered in staging and production | Two distinct bank ids carrying `env:staging` and `env:prod` | A collision (same id) is a failure, not auto-resolved |
| ENV-CALLER-IGNORED | Caller supplies an env/bank segment | Ignored/rejected; server-assigned env wins | Refusal receipt, never honored |
| ENV-ISOLATION | One sentinel fact written to each env's bank | Recall in one env never returns the other's facts | Cross-env leak is a failure |
| ENV-NO-NONCE | List all bank ids in both envs | No session id, timestamp or branch-name fragment in any id | Any fragment is flagged and remediated server-side |
| ENV-REDACTION | Guest-visible registry field shows a bank id | Redacted display id; no `env:`/`tenant:`/`user:` substring; raw id server-side only | Redaction leak is a failure (story 21) |

## Code Map

- `artifacts/qa-bank-runner/run-qa-e2e.sh` -- the in-repo one-command QA harness (prepared only, dry-run-verified). Guarded to `km-qa-*` banks only; refuses production banks; token expands in-container only; `--dry-run` prints commands and exits 0; report written to `$OUT_DIR/report-<ts>.json`. Currently covers bank ensure/seed/wait/readback/recall/cleanup — the environment-suffix scenarios (distinct staged/prod ids, cross-env isolation, no-nonce check, env redaction) are NOT implemented and are enumerated for the operator.
- `artifacts/qa-bank-runner/README.md` -- deploy/run/dry-run instructions for the prepared harness on vps190 (`KM_CONTAINER=hindsight-project-stargrad-knowledge-manager-1`, `KM_API_URL=http://api:8888`, `OUT_DIR=/var/tmp/km-qa-e2e`).
- `_bmad-output/initiative-hindsight-trust/prd-km-orchestrator.md` -- Naming Scheme and D2/D9: no caller-chosen bank (server-derived), env/tenant/user redacted from guest-visible registry fields; the contract the operator asserts against.
- `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/tickets/story-registry-redaction-policy-for-bank-ids-that-embed-tenant-use.md` -- story 21 (extends): redaction/mapping policy for bank ids that encode tenant/user/env; raw id server-side only.

## Tasks & Acceptance

**Execution (operator-owned, enumerated in `operator_actions:`):**
- [ ] `artifacts/qa-bank-runner/run-qa-e2e.sh` -- extend/reuse on vps190 for the environment-suffix scenarios (distinct staged/prod bank ids, cross-env isolation, no session/timestamp/branch in ids, env redaction) -- the in-repo harness is the prepared shell the operator drives.

**Acceptance Criteria:**
- Given a staging and a production registry entry for the same tenant/user on the deployed KM, when both are resolved, then they yield distinct bank ids carrying `env:staging` and `env:prod`.
- Given a sentinel fact written into one environment's bank, when recalled from the other environment, then the recall never returns the other environment's facts (isolation both directions).
- Given the full list of bank ids from the registry/list tool in both environments, when inspected, then no bank id contains a session id, timestamp or branch name.
- Given a caller-supplied env/bank segment, when the KM processes the request, then it is ignored or rejected, never honored.
- Given a guest-visible registry field, when inspected, then it carries a redacted display id with no `env:`/`tenant:`/`user:` substring and the raw id stays server-side only.

## Implementation Notes

This run is investigation + plan only. The environment-suffix behavior under test lives on a deployed production Knowledge Manager (staging + production instances on vps190); it is not code in this repo — the worktree contains no bank-id construction with an `env:` marker, and the sibling KM repo configures `MEMORY_BANK_ID`/`KNOWLEDGE_BANK_ID` from env without the `tenant:{t}:user:{u}:env:{e}` scheme. The in-repo surface (`artifacts/qa-bank-runner/run-qa-e2e.sh`) is "prepared only - not executed" and does not implement any environment-suffix scenario. Every agent-completable step is enumerated under `operator_actions:` for the human operator, who owns the live VPS docker access, both deployed environments, the owner-gated QA token, and the KM registry/list surface. Final status is `awaiting-operator` per the dispatcher contract; `blocked` would halt the whole run and is not used.

## Plan Change Log

(Empty — no review loopback occurred.)

## Review Triage Log

(Empty — no review pass occurred; finalized at `awaiting-operator` in the planning phase, matching accepted sibling plans 9.8/9.13/9.14 for this epic.)

## Design Notes

Why this is the correct altitude for the plan: the ticket's verify statement is about behavior of deployed services (distinct staged/prod bank ids, cross-env recall isolation, no session/timestamp/branch fragments, env redaction under story 21) that the repo cannot exercise truthfully — the repo does not contain the KM or any bank-id construction, and inventing an HTTP/deployment surface would be fabrication. The established and accepted pattern in this epic (stories 8/13/14, finalized `awaiting-operator` with `operator_actions:`) is to prepare the in-repo harness, document the design contract (PRD Naming Scheme, D2 server-derived bank, D9 redaction), and hand the live scenarios to the operator with a step-per-assertion runbook and a report file to return as acceptance evidence.

## Verification

**Commands (the only commands an agent can honestly run in-repo):**
- `bash -n artifacts/qa-bank-runner/run-qa-e2e.sh` -- expected: no syntax errors (existing harness; unchanged this run).
- `git status --short --branch` -- expected: clean tree after the plan commit; no agent-completable code change was made.

**Manual checks (operator, on completion of `operator_actions:`):**
- A `report-*.json` exists under the chosen `OUT_DIR` on vps190 with one step per environment-suffix assertion (distinct staged/prod bank ids, cross-env isolation both directions, no session/timestamp/branch fragment, caller env ignored, env redaction per story 21), and the orchestrator receives it as acceptance evidence.
