---
title: "Explicit response state (resolved|ambiguous|unavailable) on read tools"
type: feature
ticket: 35
created: '2026-12-26'
status: blocked
baseline_revision: 89641dac7eaf878c51fded3665f75a5f8b8b7408
route: full
route_source: pinned
risk: medium
review: ''
review_source: ''
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context: []
warnings: [oversized]
deferred: []
operator_actions:
  - "On vps190 with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated QA token, issue one knowledge_search, one reflect and one assist call each with a query that has a normal in-scope hit (seed a QA sentinel first via the harness); assert every response carries a machine-readable `state` field with value `resolved` and the expected results in the same envelope."
  - "Issue the same three read tools with a query that returns an empty result set while a FOREIGN-only match exists (seed a fact tagged only under another project/domain and scope the call to the caller's own project); assert each response reports `state: ambiguous` and records that matches were excluded by scope - never a bare empty that an agent would read as a definitive 'nothing found'."
  - "Stop or drain the deployed KM (docker stop hindsight-project-stargrad-knowledge-manager-1, or assert KM readiness returns 503) and issue one knowledge_search, one reflect and one assist call; assert each response reports `state: unavailable` for the bank-down condition with a retry-safe indicator, and that none of the three tools silently falls back to hermes or to another bank."
  - "With the KM healthy again, re-issue the normal-hit call from the first step and confirm the state returns to `resolved` (state is derived per call, never sticky or cached across the outage)."
  - "Save the run report (e.g. /var/tmp/km-qa-e2e/response-state/report-*.json) with one step per tool x state assertion, including each call's raw `state` field, and return it to the orchestrator as the acceptance evidence."
blocked_at: "2026-12-26"
blocked_reason: "awaiting operator: On vps190 with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated QA token, issue one knowledge_search, one reflect and one assist call each with a query that has a normal in-scope hit (seed a QA sentinel first via the harness); assert every response carries a machine-readable `state` field with value `resolved` and the expected results in the same envelope.; Issue the same three read tools with a query that returns an empty result set while a FOREIGN-only match exists (seed a fact tagged only under another project/domain and scope the call to the caller's own project); assert each response reports `state: ambiguous` and records that matches were excluded by scope - never a bare empty that an agent would read as a definitive 'nothing found'.; Stop or drain the deployed KM (docker stop hindsight-project-stargrad-knowledge-manager-1, or assert KM readiness returns 503) and issue one knowledge_search, one reflect and one assist call; assert each response reports `state: unavailable` for the bank-down condition with a retry-safe indicator, and that none of the three tools silently falls back to hermes or to another bank.; With the KM healthy again, re-issue the normal-hit call from the first step and confirm the state returns to `resolved` (state is derived per call, never sticky or cached across the outage).; Save the run report (e.g. /var/tmp/km-qa-e2e/response-state/report-*.json) with one step per tool x state assertion, including each call's raw `state` field, and return it to the orchestrator as the acceptance evidence."
---

# Explicit response state (resolved|ambiguous|unavailable) on read tools

## Auto Run Result

Status: awaiting-operator

Investigation completed this run:

- Ticket resolves to `epic-km-orchestrator` story 35, covers R4 (routing), `after: []`, risk `medium`. The verify statement — "empty result with a foreign-only match reports ambiguous, bank down reports unavailable, normal hit reports resolved" — is behavior of the **deployed Knowledge Manager**, exactly the shape the accepted sibling plans 9.8/9.9/9.10/9.32 for this epic finalized as `awaiting-operator` with `operator_actions:` (commits 0d1fdf1a56, 70b7a8d2ab, 096771eab3, cd4345f68a).
- The KM under test is a **deployed production service**, not code in this repo: `hindsight-project-stargrad-knowledge-manager-1` on vps190 (see `artifacts/qa-bank-runner/README.md` and `run-qa-e2e.sh`, "prepared only - not executed"). The read tools named by the ticket — `knowledge_search`, `reflect`, `assist` — are the Knowledge Manager's MCP tool surface (the repo only references them: `opencode.json` allow-lists `knowledge-manager_knowledge_search` / `knowledge_inventory`, and the `epic-manager-scope`/`epic-km-advisor` tickets describe the manager-side behavior). No `state: resolved|ambiguous|unavailable` envelope and no KM MCP tool implementation exists anywhere in this worktree (verified by repo-wide grep); the Hindsight API `reflect` tool in `hindsight-api-slim/hindsight_api/mcp_tools.py` returns a JSON dump of the reflection result with no machine-readable tri-state, and the repo has no `knowledge_search`/`assist` tool source at all.
- The in-repo QA harness (`artifacts/qa-bank-runner/run-qa-e2e.sh`) drives the Hindsight REST API directly (recall/reflect) over the deployed KM container; it does **not** exercise the KM MCP tool surface (`knowledge_search`/`assist`), so adding a response-state assertion to it would fabricate an MCP response shape the repo does not verify (same reasoning as accepted sibling plan story-10: no agent-completable code change was committed for deployed-KM-only behavior).
- The verify statement requires **live operator action**: a deployed KM with a caller identity that can produce a normal hit, a foreign-only-match empty result, and a real bank-down outage, asserting the `state` envelope on `knowledge_search` / `reflect` / `assist`. These are outside the repo and belong to the human operator. Everything an agent can do in-repo is enumerated under `operator_actions:` above.

The plan is finalized as `awaiting-operator` with the operator deliverables listed above.

## Intent

**Problem:** An agent calling the KM's read tools cannot tell why a search came back empty: nothing exists, only out-of-scope facts matched, or the bank is down. Without a machine-readable state the agent may wrongly conclude "no memory" and fabricate or silently fall back. The ticket makes `knowledge_search` / `reflect` / `assist` responses carry a tri-state `resolved` | `ambiguous` | `unavailable` so the caller can distinguish "nothing found" (resolved, empty), "ambiguous" (matches exist but only foreign/out-of-scope), and "bank unavailable".

**Approach:** Treat the deployed KM as the verification target. The in-repo deliverable is this operator runbook (`operator_actions:`): drive each of the three read tools through the three states (normal hit → `resolved`; empty result with a foreign-only match → `ambiguous`; KM stopped/draining → `unavailable`), confirm state is derived per call (not sticky), and return a step-per-assertion report as acceptance evidence. No in-repo code path constructs these KM MCP responses, so no agent-completable code change is fabricated.

## Boundaries & Constraints

**Always:**
- Only `km-qa-*` QA banks may be touched; production banks (`hermes`, `hermes-knowledge`) are refused by the harness guard and must never receive a write during verification.
- The token stays inside the KM container (`HINDSIGHT_API_TENANT_API_KEY`); it is never printed or logged.
- Each of the three states must be observed explicitly on each named tool: `resolved` on a real hit, `ambiguous` on a foreign-only empty, `unavailable` on a real outage — never inferred from one tool or one call.
- `state` is derived per call: after the outage is cleared the same normal-hit call must come back `resolved` (no sticky/cached state).
- Agent-completable work only: the harness exists as prepared reference, the runbook is handed to the operator; no live production mutation is performed by the agent.

**Never:**
- No production mutation, no bank delete, no permission change, no live KM call from this repo; do not fabricate the KM MCP response shape in the repo.
- Do not change Hindsight engine code, the KM policy, or the registry to make a state appear.
- Do not silently write to `hermes` in any failure path; do not simulate a pass for a scenario the repo cannot run.
- `blocked` status is forbidden for this ticket: live-KM acceptance is operator-owned, so the terminal status is `awaiting-operator`, not `blocked`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| RESP-RESOLVED | `knowledge_search`/`reflect`/`assist` with a query matching an in-scope seeded fact | `state: resolved` plus the expected results/metadata in the same envelope | No error expected |
| RESP-AMBIGUOUS | Same three tools with a query whose only matches are FOREIGN/out-of-scope (different project/domain tag) | `state: ambiguous` and the response records matches were excluded by scope — an empty result is never a bare "nothing found" | Ambiguous, never resolved/empty ambiguity |
| RESP-UNAVAILABLE | Same three tools while KM is stopped/draining (readiness 503) | `state: unavailable` with a retry-safe indicator; no silent fallback to `hermes`/other bank | Unavailable, never resolved |
| RESP-RECOVERY | Normal-hit call after the outage clears | `state: resolved` again — per-call derivation, no sticky state | State returns to normal |

## Code Map

- `artifacts/qa-bank-runner/run-qa-e2e.sh` -- the in-repo one-command QA harness (prepared only, dry-run-verified) against `/v1/default/banks/$TB/...`; it exercises the Hindsight REST surface (recall/reflect) over the deployed KM container, NOT the KM MCP tools (`knowledge_search`/`assist`). It is the prepared shell the operator may reuse for the response-state scenarios; its guards (`km-qa-*` only, token in-container, `--dry-run`) are the pattern to keep.
- `artifacts/qa-bank-runner/README.md` -- deploy/run/dry-run instructions for the harness on vps190 (`KM_CONTAINER=hindsight-project-stargrad-knowledge-manager-1`, `KM_API_URL=http://api:8888`, `OUT_DIR=/var/tmp/km-qa-e2e`).
- `opencode.json` -- allow-lists `knowledge-manager_knowledge_search` and `knowledge-manager_knowledge_inventory`; evidence the KM MCP read surface is a separately deployed server, not in-repo source.
- `hindsight-api-slim/hindsight_api/mcp_tools.py:1703,1799` -- the Hindsight API `reflect` MCP tool; returns a JSON dump of the reflection (`json.dumps(result_data, indent=2)`), no machine-readable tri-state. Read-only reference: do not modify (the ticket's `reflect` is the KM's reflect over this API, owning its own envelope).
- `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md` -- R4 (routing) statement; the registry/field-contract table (story 22) shows the epic's pattern of pinning machine-readable contracts.
- `_bmad-output/initiative-hindsight-trust/prd-km-orchestrator.md` -- D7 failure modes (KM down fails closed, never silent fallback) — the `unavailable` state implements R4's no-silent-fallback for reads; D5 owner/operator/guest read roles define whose scope produces `ambiguous`.

## Tasks & Acceptance

**Execution (operator-owned, enumerated in `operator_actions:`):**
- [ ] On vps190, drive `knowledge_search`/`reflect`/`assist` through `resolved`, `ambiguous` (foreign-only empty), and `unavailable` (KM stopped), plus a post-recovery `resolved` re-check; save one step-per-assertion report and return it to the orchestrator. The in-repo harness is the prepared reference shell the operator drives; no agent-completable code change is committed for deployed-KM behavior.

**Acceptance Criteria:**
- Given a normal in-scope hit exists and a `knowledge_search`/`reflect`/`assist` call is issued, when the call completes, then the response carries `state: resolved`.
- Given a query whose only matches are foreign/out-of-scope, when the call completes, then the response carries `state: ambiguous` and records that matches were excluded by scope (never a bare empty).
- Given the KM is stopped or draining, when any of the three read tools is called, then the response carries `state: unavailable` with a retry-safe indicator and no silent fallback to `hermes` or another bank.
- Given the KM is healthy again, when the normal-hit call is re-issued, then the state is `resolved` again (per-call derivation, not sticky).

## Implementation Notes

This run is investigation + operator runbook only. The behavior under test lives on a deployed production Knowledge Manager (`hindsight-project-stargrad-knowledge-manager-1` on vps190); it is not code in this repo. The in-repo harness (`artifacts/qa-bank-runner/run-qa-e2e.sh`) exercises the Hindsight REST surface and does not implement the KM MCP read-tool response-state envelope; adding one would fabricate a surface the repo does not verify. Every agent-completable step is enumerated under `operator_actions:` for the human operator, who owns the live VPS docker access, the deployed KM, the owner-gated QA token, the MCP tool surface, and the failure-injection control. Final status is `awaiting-operator` per the dispatcher contract; `blocked` would halt the whole run and is not used.

## Plan Change Log

(Empty — no review loopback occurred.)

## Review Triage Log

(Empty — no review pass occurred; finalized at `awaiting-operator` in the planning phase, matching accepted sibling plans 9.8/9.9/9.10/9.32 for this epic.)

## Design Notes

Why this is the correct altitude: the ticket's verify statement is about the deployed KM's MCP read-tool response envelope (`knowledge_search`/`reflect`/`assist` returning `resolved`/`ambiguous`/`unavailable`), which the repo cannot exercise truthfully — it does not contain the KM, and inventing the MCP response shape would be fabrication. The established and accepted pattern in this epic (stories 8/9/10/13/14/32, finalized `awaiting-operator` with `operator_actions:`) is to pin the contract (PRD D7 no-silent-fallback, D5 scopes, the epic's machine-readable-contract precedent) and hand the live scenarios to the operator with a step-per-assertion runbook plus a report file as acceptance evidence. Story 35 is R4's read-side companion to the fail-closed write paths (story 10): the same identity+registry scoping that produces a refuse on a write produces an explicit `ambiguous` (foreign-only) or `unavailable` (bank down) on a read — never a silent empty.

## Verification

**Commands (the only commands an agent can honestly run in-repo):**
- `git status --short --branch` -- expected: clean tree after the plan commit; no agent-completable code change was made.
- `git show HEAD:artifacts/qa-bank-runner/run-qa-e2e.sh | bash -n` -- expected: exit 0 (committed harness stays syntactically valid; untouched this run).

**Manual checks (operator, on completion of `operator_actions:`):**
- A `report-*.json` exists under the chosen `OUT_DIR` on vps190 with one step per tool x state assertion (`resolved` on a normal hit, `ambiguous` on a foreign-only empty, `unavailable` during the KM outage with no fallback, `resolved` again after recovery), each naming the raw `state` field, and the orchestrator receives it as acceptance evidence.
