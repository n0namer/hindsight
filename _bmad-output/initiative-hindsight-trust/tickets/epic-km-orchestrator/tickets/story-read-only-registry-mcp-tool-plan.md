---
title: "Read-only registry MCP tool"
type: feature
ticket: 20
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
warnings: []
deferred: []
operator_actions:
  - "On vps190 with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated QA token, arrange registry state for the QA trust domain: register at least one owner-confirmed entry and one guest-* entry via the owner-only registry upsert tool (knowledge_registry_upsert, story 23) or directly in the registry file inside the container, each with bankId, trustDomain, active (and readers/writers) per the epic's Registry field contract, and read the registry back to capture the baseline state."
  - "List the Manager MCP tools on the deployed KM and assert knowledge_registry is listed beside the other Manager tools (knowledge_search, knowledge_ingest, etc.) and takes no input arguments."
  - "Call knowledge_registry as the OWNER identity and assert the response carries the owner role plus one entry per owned bank, each exactly {bankId, trustDomain, active} with inactive entries kept as active:false and no reader/writer fields returned."
  - "Call knowledge_registry as a GUEST identity on its own guest-* bank and assert the response contains only that guest's bank ({bankId, trustDomain, active}), no foreign bank, and no tenant/user/env/schema/path fragment in any field."
  - "Call knowledge_registry with a caller absent from the registry (unknown/bogus credential) and assert the call is refused with an error and returns no entries."
  - "Assert knowledge_registry mutates nothing: capture the registry readback before and after each call and show the registry is unchanged (creation, rename, archive and delete stay with the registry administration stories 23/24/25)."
  - "Save a run report (e.g. /var/tmp/km-qa-e2e/registry-tool/report-*.json) with one step per assertion and return it to the orchestrator as the acceptance evidence for story 9.20."
blocked_at: "2026-12-26"
blocked_reason: "awaiting operator: On vps190 with docker access to hindsight-project-stargrad-knowledge-manager-1 and the owner-gated QA token, arrange registry state for the QA trust domain: register at least one owner-confirmed entry and one guest-* entry via the owner-only registry upsert tool (knowledge_registry_upsert, story 23) or directly in the registry file inside the container, each with bankId, trustDomain, active (and readers/writers) per the epic's Registry field contract, and read the registry back to capture the baseline state.; List the Manager MCP tools on the deployed KM and assert knowledge_registry is listed beside the other Manager tools (knowledge_search, knowledge_ingest, etc.) and takes no input arguments.; Call knowledge_registry as the OWNER identity and assert the response carries the owner role plus one entry per owned bank, each exactly {bankId, trustDomain, active} with inactive entries kept as active:false and no reader/writer fields returned.; Call knowledge_registry as a GUEST identity on its own guest-* bank and assert the response contains only that guest's bank ({bankId, trustDomain, active}), no foreign bank, and no tenant/user/env/schema/path fragment in any field.; Call knowledge_registry with a caller absent from the registry (unknown/bogus credential) and assert the call is refused with an error and returns no entries.; Assert knowledge_registry mutates nothing: capture the registry readback before and after each call and show the registry is unchanged (creation, rename, archive and delete stay with the registry administration stories 23/24/25).; Save a run report (e.g. /var/tmp/km-qa-e2e/registry-tool/report-*.json) with one step per assertion and return it to the orchestrator as the acceptance evidence for story 9.20."
---

# Read-only registry MCP tool

## Auto Run Result

Status: awaiting-operator

Investigation completed this run:

- Ticket resolves to `epic-km-orchestrator` story 20, covers R4, after story 1 (registry schema and one routed write, plan `done`). Extended by story 21 (registry redaction policy for bank ids that embed tenant/user, `after: [20]`), story 22 (document the registry field contract), and stories 23/24 (owner-only `knowledge_registry_upsert` and bank create/delete, `after: [20]/[23]`), which arrange and mutate registry state this read-only tool must never touch.
- The KM under test is a **deployed production service**, not code in this repo: `hindsight-project-stargrad-knowledge-manager-1` on vps190 (see `artifacts/qa-bank-runner/README.md` and `run-qa-e2e.sh`, "prepared only - not executed"; the Manager MCP registry scope is owned by `epic-manager-scope`). Repo-wide grep verifies `knowledge_registry`, `trustDomain`, `BankRegistry`, `mutateRegistryFile` and `parseRegistryBank` appear only in `_bmad-output/` planning/ticket documents, never in implementation code, so no registry MCP tool exists in this worktree to change or test.
- The verify statement — "`knowledge_registry` is listed beside the other Manager tools; an owner call returns every registry entry with bankId/trustDomain/active and no reader/writer fields, a guest call returns only its bank, and a caller absent from the registry is refused with an error and no entries" — requires **live operator action**: VPS docker access, the deployed KM container, the owner-gated QA token, the Manager MCP surface, and the ability to arrange registry state (stories 23/24). These are outside the repo and belong to the human operator, per the dispatcher contract (`awaiting-operator`, never `blocked`).
- Everything an agent can do in-repo is enumerated under `operator_actions:` above. No agent-completable code change was committed this run: the tool lives on the deployed KM's Manager MCP surface, and inventing a MCP/registry shape the repo does not verify would be fabrication. Prior-wave history (flywheel INC-20261225-10) records story 9.20 in a wave that produced 0 commits because live-KM acceptance cannot be produced from this repo; accepted siblings 9.8/9.13/9.14/9.32 were finalized `awaiting-operator` with `operator_actions:` (plan-only commits).

The plan is finalized as `awaiting-operator` with the operator deliverables listed above.

## Intent

**Problem:** The Manager MCP surface exposes no registry tool, so the epic's live E2E skips the isolation and trust-domain scenarios: registry state can neither be arranged nor read back by tooling. Story 9.20 requires a read-only `knowledge_registry` MCP tool that returns only the registry entries visible to the authenticated caller (`bankId`, `trustDomain`, `active`): owner sees every entry, a guest only its own bank, an unknown caller is refused; it takes no input and mutates nothing.

**Approach:** The tool and its behavior live on the deployed production Knowledge Manager (owner: `epic-manager-scope`); this repo contains no Manager MCP registry code and no verified HTTP/MCP contract to build against. The in-repo deliverable is therefore a complete operator runbook (`operator_actions:`) that drives the deployed KM's Manager MCP surface through the owner/guest/unknown/read-only scenarios and returns one evidence report per assertion — the accepted pattern for live-KM stories in this epic (9.8/9.13/9.14/9.32, all finalized `awaiting-operator`).

## Boundaries & Constraints

**Always:**
- Only `km-qa-*` QA banks/entries may be touched; production banks (`hermes`, `hermes-knowledge`) are refused by the harness guard.
- The token stays inside the container (`HINDSIGHT_API_TENANT_API_KEY`); it is never printed or logged.
- `knowledge_registry` is read-only: an owner call returns every owned registry entry with `bankId`, `trustDomain`, `active` and no reader/writer fields; a guest call returns only its own bank; a caller absent from the registry is refused with an error and no entries; inactive entries are kept as `active: false`.
- Registry state arrangement and mutation (creation/rename/archive/delete) belong to the registry administration stories (23/24/25), not to this tool — this run neither implements nor tests mutation.
- Agent-completable work only: the plan and operator runbook are prepared and committed; no live production call or mutation is performed by the agent.

**Never:**
- No live KM call from this repo, no production mutation, no registry change, no bank create/delete.
- Do not fabricate a Manager MCP surface, tool registration, or endpoint shape that the repo does not verify; the exact arrangement channel (registry file on the container or the owner-only upsert tool, story 23) is for the operator to confirm against the deployed stack.
- Do not change Hindsight engine code, the KM policy, or registry contents to make a test pass.
- `blocked` status is forbidden for this ticket: live-KM acceptance is operator-owned, so the terminal status is `awaiting-operator`, not `blocked`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| REGISTRY-OWNER | owner caller lists via `knowledge_registry` | every owned registry entry, each exactly `{bankId, trustDomain, active}`; inactive kept `active: false`; no reader/writer fields | owner not resolvable → refusal, never a silent fallback |
| REGISTRY-GUEST | guest caller on its own `guest-*` bank | only its own bank with `bankId`, `trustDomain`, `active`; no foreign bank, no tenant/user/env/schema/path fragment | guest to a foreign bank → refused, never a leak |
| REGISTRY-UNKNOWN | caller absent from the registry | refused with an error, no entries returned | 401/403-style refusal; never defaults to `hermes` |
| REGISTRY-READONLY | any `knowledge_registry` call preceded and followed by a registry readback | registry unchanged across every call; tool takes no input | any mutation is a failure of the read-only contract |

## Code Map

- `artifacts/qa-bank-runner/run-qa-e2e.sh` -- the in-repo one-command QA harness (prepared only, dry-run-verified). Guarded to `km-qa-*` banks only; refuses production banks; token expands in-container only; report written to `$OUT_DIR/report-<ts>.json`. Currently drives the Hindsight REST surface inside the KM (bank ensure/seed/wait/readback/recall/cleanup) and implements NO `knowledge_registry` scenario; the operator extends or reuses it for the MCP-tool runbook.
- `artifacts/qa-bank-runner/README.md` -- deploy/run/dry-run instructions (`KM_CONTAINER=hindsight-project-stargrad-knowledge-manager-1`, `KM_API_URL=http://api:8888`, `OUT_DIR=/var/tmp/km-qa-e2e`).
- `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md` -- "Registry field contract" section (lines 72-91): the deployed `knowledge_registry` response contract per role — caller role plus one entry per visible bank, exactly `{bankId, trustDomain, active}`; owner all owned entries, operator reader entries, guest own `guest-*` bank; inactive kept `active: false`; unknown caller refused; no field ships without a line here.
- `_bmad-output/initiative-hindsight-trust/prd-km-orchestrator.md` -- D9 Registry exposure: guests see only their own bank with a redacted display id; never tenant/schema/paths/foreign names (the contract the operator asserts against).
- `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/tickets/story-registry-redaction-policy-for-bank-ids-that-embed-tenant-use.md` -- story 21 (extends, `after: [20]`): guest display-id / redaction policy; no tenant/user substring in any registry field.
- `_bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/tickets/story-owner-only-registry-upsert-mcp-tool.md` and `story-owner-only-bank-create-delete-mcp-tools-for-trust-domain-e2e-and-cleanup.md` -- stories 23/24: the owner-only tools that arrange and clean up registry/bank state the operator drives for this runbook.

## Tasks & Acceptance

**Execution (operator-owned, enumerated in `operator_actions:`):**
- [ ] Deployed KM Manager MCP surface (vps190, container `hindsight-project-stargrad-knowledge-manager-1`) -- list tools, call `knowledge_registry` as owner, guest, and unknown caller, assert the per-role field contract, and assert no mutation -- the in-repo harness is the prepared shell the operator drives.

**Acceptance Criteria:**
- Given the deployed KM Manager MCP surface, when the operator lists the tools, then `knowledge_registry` is listed beside the other Manager tools and takes no input.
- Given an owner caller, when `knowledge_registry` is called, then the response returns every registry entry visible to the owner with `bankId`, `trustDomain` and `active` and no reader/writer fields.
- Given a guest caller on its own `guest-*` bank, when `knowledge_registry` is called, then only that guest's bank is returned with `bankId`, `trustDomain` and `active` and no foreign bank.
- Given a caller absent from the registry, when `knowledge_registry` is called, then the call is refused with an error and no entries are returned.
- Given any `knowledge_registry` call, when it completes, then no registry state changes (creation, rename, archive and delete stay with the registry administration story).

## Implementation Notes

This run is investigation + plan only. The `knowledge_registry` tool under acceptance lives on a deployed production Knowledge Manager; it is not code in this repo. Verified by repo-wide grep: `knowledge_registry`, `trustDomain`, `BankRegistry`, `mutateRegistryFile`, `parseRegistryBank` occur only in `_bmad-output/` planning/ticket documents (e.g. `tickets.toml`, epic contract, story 25 defect notes), never in implementation code. The in-repo surface (`artifacts/qa-bank-runner/run-qa-e2e.sh`) is "prepared only - not executed" and drives the Hindsight REST API inside the KM container — it implements no registry MCP scenario. Prior-wave history (flywheel INC-20261225-10) records story 9.20 among a wave that burned ~26M tokens with 0 commits because live-KM acceptance cannot be produced from this repo; the accepted siblings 9.8/9.13/9.14/9.32 were finalized `awaiting-operator` with `operator_actions:` (plan-only commits). Every agent-completable step is therefore enumerated under `operator_actions:` for the human operator, who owns the live VPS docker access, the deployed container, the owner-gated QA token, and the Manager MCP registry surface. No agent-completable code change was committed this run: inventing a Manager MCP registry shape the repo does not verify would be fabrication. Final status is `awaiting-operator` per the dispatcher contract; `blocked` would halt the whole run and is not used.

## Plan Change Log

(Empty — no review loopback occurred.)

## Review Triage Log

(Empty — no review pass occurred; finalized at `awaiting-operator` in the planning phase, matching accepted sibling plans 9.8/9.13/9.14/9.32 for this epic.)

## Design Notes

Why this is the correct altitude for the plan: the ticket's verify statement is about a deployed service (Manager MCP `knowledge_registry` registered beside the other Manager tools, per-role visibility of `{bankId, trustDomain, active}`, unknown-caller refusal, read-only) that the repo cannot exercise truthfully — the repo does not contain the KM or any registry MCP code, and inventing a MCP/HTTP surface would be fabrication. The epic's "Registry field contract" section (epic file lines 72-91) and PRD decision D9 already pin the deployed response contract per role; the established and accepted pattern in this epic (stories 9.8/9.13/9.14/9.32, finalized `awaiting-operator` with `operator_actions:`) is to document that contract, prepare the in-repo harness reference, and hand the live scenarios to the operator with a step-per-assertion runbook and a report file to return as acceptance evidence.

## Verification

**Commands (the only commands an agent can honestly run in-repo):**
- `git status --short --branch` -- expected: clean tree after the plan commit; no agent-completable code change was made.
- `bash -n artifacts/qa-bank-runner/run-qa-e2e.sh` -- expected: no syntax errors (existing harness; unchanged this run).

**Manual checks (operator, on completion of `operator_actions:`):**
- A `report-*.json` exists under the chosen `OUT_DIR` on vps190 with one step per `knowledge_registry` assertion (tool listed beside other Manager tools with no input; owner gets every owned entry with `bankId`/`trustDomain`/`active` and no reader/writer fields; guest gets only its own bank; unknown caller refused with no entries; registry unchanged across all calls), and the orchestrator receives it as the acceptance evidence for story 9.20.
