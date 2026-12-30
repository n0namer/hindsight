---
title: 'Recovery report counts by fact (retry_completed), never by HTTP 200'
type: 'feature'
ticket: 5
created: '2026-12-30'
status: 'in-progress'
baseline_revision: '5a62c961baefd95a0e16b3a62ce48a7b13532749'
route: 'oneshot'
route_source: 'auto'
risk: 'medium'
review: 'quick'
review_source: 'auto'
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context: []
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Problem:** The recovery report for ticket 3.5 must count operations by a verified terminal fact (`retry_completed` = number of ops whose terminal state is verified `completed`), never by HTTP 200 on the async submit — a 200/202 accept only proves the operation was accepted, not that it completed. A fabricated "200-with-incomplete" operation must be absent from the completed count.

**Approach:** Deliver a self-contained `parallel-delivery/5/` artifact (authoritative contract doc + a pure-stdlib check script + one canonical terminal fixture derived from the accepted 3.18 receipt + one synthetic negative 200-not-terminal fixture + captured PASS output + README), mirroring the ticket 3.6 `metric-predicates/` deliverable pattern. The check script computes the three buckets from a timestamped snapshot and asserts counts and id sets against an `expected` block; it always lists which ids fall in each bucket.

## Boundaries & Constraints

**Always:**
- `retry_completed` counts only operations whose terminal state is verified `completed` (as observed in the durable `async_operations` record, not from the submit response).
- An async accept HTTP 200/202 on the retain submit NEVER increments `retry_completed`; accepted-but-not-verified-terminal ops land in `http200_not_completed` and are explicitly excluded from completion counts.
- Each bucket (`retry_completed`, `retry_failed`, `http200_not_completed`) lists the operation ids it counts; a count with no listed ids is a bug.
- Nothing outside `parallel-delivery/5/` is written; no production code, no receipts, no fixtures elsewhere are modified.

**Never:**
- No change to `hindsight-api-slim` source, poller/metrics semantics, config, or any production behavior.
- No run against the active 7.9 fixture or any live service; the deliverable is offline and deterministic, like ticket 3.6.
- No use of HTTP 200 as a completion predicate anywhere in the contract or the check.
- Do not touch receipts (do not modify the accepted 3.18 receipt; it is only a source of the canonical fixture values).

</intent-contract>

## Implementation Notes

Oneshot: the deliverable is one small stdlib script (~90 lines) plus two JSON fixtures and two short docs; the counting rule is simple and fully specified by the contract, so no Code Map / Tasks / I/O matrix / Design Notes sections are needed. Working tree is clean on branch `bmad/fcm-parallel-3-5-20261230`; Python 3.15.2 available at `python`.

## Plan Change Log

## Review Triage Log

## Verification

**Commands:** (paths run from the repository root; `PD5` = `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/parallel-delivery/5`)
- `python PD5/check_recovery_report.py PD5/samples/sample_recovery_terminal.json` -- expected: exit 0 PASS (canonical: retry_completed = 1 with the 3.18-derived operation_id, retry_failed = 1, http200_not_completed = 1, each listing its ids), see `PD5/samples/expected_output.txt`
- `python PD5/check_recovery_report.py PD5/samples/sample_recovery_200_not_terminal.json` -- expected: exit 0 PASS (negative: retry_completed = 0, all 200-with-incomplete ops in http200_not_completed)
- Mutated negative check (fabricated 200-with-incomplete moved into retry_completed must fail): `python -c "import json,os; d=json.load(open('PD5/samples/sample_recovery_terminal.json')); d['expected']['retry_completed']['count']=2; json.dump(d,open(os.path.join(os.environ['TEMP'],'mutated_count.json'),'w'),indent=2)"` then `python PD5/check_recovery_report.py $env:TEMP\mutated_count.json` -- expected: exit 1 FAIL with "count 1 != recorded count 2" (an incomplete op is never counted as completed)
- `python -m py_compile PD5/check_recovery_report.py` -- expected: exit 0

**Manual checks (if no CLI):**
- README reading order points to contract doc → check script → fixtures, and notes the negative check (fabricated 200-with-incomplete absent from retry_completed) plus that no source/receipt files were modified; `git status` shows only new files under `PD5/`.
