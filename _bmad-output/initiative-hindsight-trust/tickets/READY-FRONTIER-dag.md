# READY FRONTIER (DAG/weak-model profile) — HKM initiative-hindsight-trust
Generated: 2026-12-27 (WDA). Source: `tickets.py next` + status. Advisory, reversible (delete this file).

## Frontier (ready_to_start right now = 4) — MAX PARALLEL CANDIDATES
| Ref | Epic | Title | after | gated_by | write_scope (proposed, confirm before start) | verify | parallel note |
|---|---|---|---:|---|---|---|---|
| 1.3 | epic-manager-scope | Omission guard on every strict path (client and server) | [] | - | hindsight-integrations/manager source copy + client guard + tests (TS) | tsc exits 0 + new docker node tests pass (per story verify) | PARALLEL with 3.6,9.12,9.30 (different epic/modules) |
| 3.6 | epic-durability-recovery | Reconcile queue metric predicates: one named metric per gate | [] | - | docs/metrics predicate doc + gate-check script (isolated) | doc lists each metric+predicate+scope; snapshot check reproduces numbers | PARALLEL with 1.3,9.12,9.30 |
| 9.12 | epic-km-orchestrator | E2E acceptance of the five PRD scenarios | [11 done] | - | e2e acceptance script/artifacts for 5 PRD scenarios (qa harness) | suite runs 5 scenarios green on QA stand; per-scenario IDs+SHA saved | same epic as 9.30: bmad-loop may serialize if epic latched; treat as parallel candidate but confirm disjoint write_scope |
| 9.30 | epic-km-orchestrator | Isolation fuzz under parallel load | [5,7 done] | - | fuzz/load test artifacts for isolation (qa harness) | per story DoD | same epic as 9.12: confirm disjoint write_scope before same-wave dispatch |

## Blocked / NOT ready (do not wait on them; route around)
- Owner-gated: 1.1,1.5,1.7,1.8,2.1,2.2,3.1,5.1,5.2,9.8,9.9,9.10,9.13,9.14,9.20,9.32,9.35 (owner windows/tokens/decisions).
- Epic-gated (until 1+2 resolved): epics 4,6,7,8.
- Dependency-blocked: remaining planned/backlog per after chains.

## Dispatch rule (DAG profile)
- Run 1.3, 3.6 in parallel (disjoint epics/scopes). Add 9.12 or 9.30 as 3rd if write_scope disjoint (same epic => bmad-loop may serialize on latch; safe to run as separate waves if conflict risk).
- Before each start: confirm write_scope disjoint; record verify command; if blocked -> park node, pick next ready isolated.
- After each return: tickets.py status (integrity) + re-run `tickets.py next` (frontier refresh) + dag_lint.
- Rollback: delete this file; overlay off = old Sofia behavior.

## Commands
- Frontier: uv run _bmad/method/scripts/tickets.py next _bmad-output/initiative-hindsight-trust
- Integrity: uv run _bmad/method/scripts/tickets.py status _bmad-output/initiative-hindsight-trust
- Advisory lint: python _bmad/method/scripts/dag_lint.py _bmad-output/initiative-hindsight-trust
