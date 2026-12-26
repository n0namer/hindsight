---
title: "Failure modes: KM down, unknown project, conflict hold"
type: feature
ticket: 10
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
  - "On vps190 with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated QA token, stop or drain the deployed KM (docker stop hindsight-project-stargrad-knowledge-manager-1, or assert readiness returns 503) and issue one routed owner write; assert no fact reaches hermes or any other bank, and the caller receives a retry-safe receipt carrying a request id or an explicit refusal - never a silent fallback to hermes."
  - "With the KM healthy again, drive a write for an unknown project slug (and separately a write whose content/tag conflicts with the identity-resolved project) and assert it never goes global: it is written project:unscoped or refused, no bank is created, and the bank list is unchanged."
  - "Drive a multi-project/conflicting-signals write (content/tag naming project A while identity+registry resolve to project B, or one request spanning two projects) and assert the conflict is resolved by identity+registry and held for owner review - a review item names both signals and no fact is auto-routed to any bank pending the owner decision."
  - "Issue a write and a recall with a missing key and with a bogus/unknown key to both the KM and hermes; assert both are refused 401/403, nothing is written or returned, and an unknown caller never defaults to hermes."
  - "Save the run report (e.g. /var/tmp/km-qa-e2e/report-*.json) with one step per assertion and return it to the orchestrator as the acceptance evidence."
blocked_at: "2026-12-26"
blocked_reason: "awaiting operator: On vps190 with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated QA token, stop or drain the deployed KM (docker stop hindsight-project-stargrad-knowledge-manager-1, or assert readiness returns 503) and issue one routed owner write; assert no fact reaches hermes or any other bank, and the caller receives a retry-safe receipt carrying a request id or an explicit refusal - never a silent fallback to hermes.; With the KM healthy again, drive a write for an unknown project slug (and separately a write whose content/tag conflicts with the identity-resolved project) and assert it never goes global: it is written project:unscoped or refused, no bank is created, and the bank list is unchanged.; Drive a multi-project/conflicting-signals write (content/tag naming project A while identity+registry resolve to project B, or one request spanning two projects) and assert the conflict is resolved by identity+registry and held for owner review - a review item names both signals and no fact is auto-routed to any bank pending the owner decision.; Issue a write and a recall with a missing key and with a bogus/unknown key to both the KM and hermes; assert both are refused 401/403, nothing is written or returned, and an unknown caller never defaults to hermes.; Save the run report (e.g. /var/tmp/km-qa-e2e/report-*.json) with one step per assertion and return it to the orchestrator as the acceptance evidence."
---

# Failure modes: KM down, unknown project, conflict hold

## Auto Run Result

Status: awaiting-operator

Investigation completed this run:

- Ticket resolves to `epic-km-orchestrator` story 10, covers R9 (parent R3), `after: [3, 4, 5]` — server-derived bank (3), project tag routing / unscoped marker (4), identity admission and role bank sets (5). All three plan files exist only as 5-line stubs with `status: done` and carry no body content to carry forward (no Code Map, Design Notes, or Tasks to preserve). Extended by stories 16 (KM-level conflict detection without Hindsight invalidation, `after: [10]`), 17 (disable/audit client local-cache fallback, `after: [10]`), and 19 (fail-closed client cache policy, `after: [17]`). This story is the R9 root: it pins the fail-closed contract the extensions build on.
- The KM under test is a **deployed production service**, not code in this repo: `hindsight-project-stargrad-knowledge-manager-1` on vps190 (see `artifacts/qa-bank-runner/README.md` and `run-qa-e2e.sh`, which is "prepared only - not executed"). The in-repo verification surface is `artifacts/qa-bank-runner/run-qa-e2e.sh`; it currently covers single-QA-bank isolation (bank ensure, seed two sentinels, operation wait, readback, tagged recall, reflect, cleanup) and does **not** yet implement R9: KM-down fault injection with a retry-safe receipt, unknown-project never-global, conflict hold for review, or the unknown-caller 401/403 matrix.
- The verify statement — "With KM stopped no write reaches hermes and the caller gets a retry-safe receipt or refusal; a multi-project/conflicting write is held for review, not routed; an unknown caller gets 401/403" — requires **live operator action**: VPS docker access, stopping/draining the deployed KM container, the owner-gated QA bank/token, and the KM's conflict-hold review surface. These are outside the repo and belong to the human operator, per the dispatcher contract (`awaiting-operator`, never `blocked`).
- Everything an agent can do in-repo is enumerated under `operator_actions:` above. No agent-completable code change was committed this run: the R9 semantics live on the deployed KM surface, and extending `run-qa-e2e.sh` with KM-down/conflict-hold scenarios would fabricate an endpoint shape that is operator-verified, not repo-verified (same reasoning as the accepted sibling plans 9.8/9.32 for this epic).

The plan is finalized as `awaiting-operator` with the operator deliverables listed above.

## Intent

**Problem:** R9 requires the KM to fail closed on every ambiguity: KM down must return a retry-safe receipt or refusal and never fall back to `hermes`; an unknown project must never go global; conflicting signals (content/tag vs identity/registry, or multi-project) must be resolved by identity+registry and held for owner review, never auto-routed; an unknown caller must be refused 401/403. Nothing in the repo currently exercises or verifies any of these paths, because the behavior lives on a deployed production Knowledge Manager.

**Approach:** Treat the deployed KM as the verification target. The in-repo deliverable is the prepared QA harness (`artifacts/qa-bank-runner/run-qa-e2e.sh`) plus an operator runbook (this plan's `operator_actions:`), which drives the deployed KM through the four R9 scenarios: KM-down with retry-safe receipt/refusal and zero `hermes` writes, unknown project never going global, conflict held for review (not routed), and the unknown-caller 401/403 matrix.

## Boundaries & Constraints

**Always:**
- Only `km-qa-*` QA banks may be touched; production banks (`hermes`, `hermes-knowledge`) are refused by the harness guard and must never receive a write during R9 verification.
- The token stays inside the KM container (`HINDSIGHT_API_TENANT_API_KEY`); it is never printed or logged.
- KM down / unknown project / conflict / unknown caller all yield a retry-safe receipt or explicit refusal — never a silent fallback to `hermes` or to any other bank.
- A conflict is resolved by identity + registry and held for owner review; it is never auto-routed across projects.
- Agent-completable work only: the harness is prepared, dry-run-verified, and handed to the operator. No live production mutation is performed by the agent.

**Never:**
- No production mutation, no bank delete, no permission change, no live KM call from this repo; do not fabricate the deployed KM API shape in the repo.
- Do not change Hindsight engine code, the KM policy, or the registry contents to make a test pass.
- Do not silently write to `hermes` in any failure path; do not simulate a pass for a scenario the repo cannot run.
- `blocked` status is forbidden for this ticket: live-KM acceptance is operator-owned, so the terminal status is `awaiting-operator`, not `blocked`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| R9-KM-DOWN | KM stopped / readiness 503; one routed owner write | No fact reaches `hermes` or any bank; caller gets a retry-safe receipt (with request id) or an explicit refusal | Refusal/receipt, never a silent fallback |
| R9-UNKNOWN-PROJECT | Write with an unknown project slug, or content/tag conflicting with the resolved project | Written `project:unscoped` or refused; no bank created; bank list unchanged | Refusal, never silent global |
| R9-CONFLICT-HOLD | Multi-project / content-tag vs identity-registry conflicting write | Resolved by identity+registry; held for owner review with a review item naming both signals; nothing routed | Held, never auto-routed |
| R9-UNKNOWN-CALLER | Write/recall with missing or bogus key to KM and `hermes` | 401/403; nothing written or returned | 401/403, never default to `hermes` |

## Code Map

- `artifacts/qa-bank-runner/run-qa-e2e.sh` -- the in-repo one-command QA harness (prepared only, dry-run-verified). Guarded to `km-qa-*` banks only; refuses production banks; token expands in-container only; `--dry-run` prints commands and exits 0; report written to `$OUT_DIR/report-<ts>.json`. Currently covers bank ensure/seed/wait/readback/recall/reflect/cleanup — the four R9 scenarios (KM-down, unknown-project, conflict-hold, unknown-caller) are NOT yet implemented and are enumerated for the operator.
- `artifacts/qa-bank-runner/README.md` -- deploy/run/dry-run instructions for the prepared harness on vps190 (`KM_CONTAINER=hindsight-project-stargrad-knowledge-manager-1`, `KM_API_URL=http://api:8888`, `OUT_DIR=/var/tmp/km-qa-e2e`).
- `_bmad-output/initiative-hindsight-trust/prd-km-orchestrator.md` -- D7 Failure Modes ("KM down: fail closed ...; Unknown project: never silent global; Conflicting signals: identity + registry win ... held for owner review; Unknown caller: 401/403") — the contract the operator asserts against.
- `_bmad-output/initiative-hindsight-trust/architecture-hindsight-trust/adr-0009-identity-access.draft.md` -- D2 (server-owned key->banks registry), D4 (KM authenticates subject, never trusts caller scope), D5 (unknown/missing caller fail-closed 401/403) — the identity/registry baseline conflicts are resolved against.
- `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md` -- R9 statement and its "Done when" gate (KM-down and conflicting-signal paths fail closed or hold for review, never routing to `hermes` or another project).

## Tasks & Acceptance

**Execution (operator-owned, enumerated in `operator_actions:`):**
- [ ] `artifacts/qa-bank-runner/run-qa-e2e.sh` -- extend/reuse on vps190 for the four R9 scenarios (KM-down retry-safe receipt/refusal with zero `hermes` writes, unknown-project never-global, conflict held for review, unknown-caller 401/403) -- the in-repo harness is the prepared shell the operator drives.

**Acceptance Criteria:**
- Given the deployed KM is stopped or draining (readiness 503) and one routed owner write is issued, when the write completes, then no fact reaches `hermes` or any other bank and the caller receives a retry-safe receipt carrying a request id or an explicit refusal.
- Given a write naming an unknown project slug (or content/tag conflicting with the identity-resolved project), when it reaches KM, then it is written `project:unscoped` or refused, no bank is created, and the bank list is unchanged.
- Given a multi-project or conflicting-signals write, when KM processes it, then it is resolved by identity + registry and held for owner review with a review item naming both signals, and no fact is auto-routed to any bank pending the owner decision.
- Given a call with a missing or bogus key to KM or `hermes`, then it is refused 401/403, nothing is written or returned, and the unknown caller never defaults to `hermes`.

## Implementation Notes

This run is investigation + operator runbook only. The R9 behavior under test lives on a deployed production Knowledge Manager (`hindsight-project-stargrad-knowledge-manager-1` on vps190); it is not code in this repo. The in-repo surface (`artifacts/qa-bank-runner/run-qa-e2e.sh`) is "prepared only - not executed" and does not yet implement any R9 scenario. Every agent-completable step (extend the harness with the four scenarios, keep the guards, keep dry-run verified) is enumerated under `operator_actions:` for the human operator, who owns the live VPS docker access, the deployed container, the owner-gated QA token, the KM conflict-hold review surface, and the fault-injection control. Final status is `awaiting-operator` per the dispatcher contract; `blocked` would halt the whole run and is not used.

## Plan Change Log

(Empty — no review loopback occurred.)

## Review Triage Log

(Empty — no review pass occurred; finalized at `awaiting-operator` in the planning phase, matching accepted sibling plans 9.8/9.13/9.14/9.32 for this epic.)

## Design Notes

Why this is the correct altitude for the plan: the ticket's verify statement is about behavior of a deployed service (KM outage with a retry-safe receipt, unknown-project never-global, conflict hold, unknown-caller 401/403) that the repo cannot exercise truthfully — the repo does not contain the KM, and inventing an HTTP/MCP surface would be fabrication. The established and accepted pattern in this epic (stories 8/13/14/32, finalized `awaiting-operator` with `operator_actions:`) is to keep the in-repo harness as the prepared shell, document the R9 contract (PRD D7 + ADR-0009 D2/D4/D5), and hand the live scenarios to the operator with a step-per-assertion runbook and a report file to return as acceptance evidence. Story 10 is deliberately the R9 root: the conflict-hold vs invalidation mechanics (story 16), the client-cache refusal/audit (story 17) and the cache policy fences (story 19) all build on this fail-closed contract.

## Verification

**Commands (the only commands an agent can honestly run in-repo):**
- `git show HEAD:artifacts/qa-bank-runner/run-qa-e2e.sh | bash -n` -- expected: exit 0 (no syntax errors in the committed LF blob; the working-tree file is CRLF on a Windows autocrlf checkout, so syntax-check the committed content directly). Verified this run: exit 0.
- `git show HEAD:artifacts/qa-bank-runner/run-qa-e2e.sh > .bmad-loop/scratch/run-qa-e2e.lf.sh && bash .bmad-loop/scratch/run-qa-e2e.lf.sh --dry-run` -- expected: exit 0, dry-run prints commands and writes no report (existing harness; unchanged this run). Verified this run: exit 0.
- `git status --short --branch` -- expected: clean tree after the plan commit; no agent-completable code change was made.

**Manual checks (operator, on completion of `operator_actions:`):**
- A `report-*.json` exists under the chosen `OUT_DIR` on vps190 with one step per R9 assertion (KM-down retry-safe receipt/refusal with zero `hermes` writes, unknown-project never-global + unchanged bank list, conflict held for review with a review item naming both signals, unknown-caller 401/403 to KM and `hermes`), and the orchestrator receives it as acceptance evidence.
