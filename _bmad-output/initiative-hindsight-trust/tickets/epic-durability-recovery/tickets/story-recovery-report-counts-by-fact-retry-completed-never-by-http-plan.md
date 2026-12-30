---
title: 'Recovery report counts by fact (retry_completed), never by HTTP 200'
type: 'feature'
ticket: 5
created: '2026-12-30'
status: ready-for-dev
baseline_revision: '5a62c961baefd95a0e16b3a62ce48a7b13532749'
final_revision: 'dc39e148c4f7aa6c4817d9e84c8d908e4876a4f5'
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

**Delta 1 (2026-12-30, main session, oneshot):**
- Shipped the full self-contained artifact under `parallel-delivery/5/`:
  - `recovery-report-contract.md` — authoritative contract: snapshot schema, operation-entry schema, three bucket definitions and precedence, four invariants (disjointness, existence, no-200-as-completion, no fabrication), poller terminal semantics (with poller.py line refs), canonical 3.18 fixture provenance, check-script usage.
  - `check_recovery_report.py` — pure stdlib (json only, ~90 lines): reads a timestamped snapshot, bucketizes each `async_operations` row by verified terminal fact, asserts observed count+id-set equals the `expected` block per bucket, enforces disjointness/existence invariants and a canonical-flag guard, prints per-bucket counts + ids and a PASS/FAIL line; exit 0 = PASS, exit 1 = FAIL.
  - `samples/sample_recovery_terminal.json` — canonical positive fixture (canonical: true) derived from the accepted 3.18 receipt (`run_id 1798483575-35313`, operation_id_sha256 `0bb5d9694a085313ddcc2df22471c96e8dfa5195cdf6116018e315161297aa80`, pending×4→completed over 5 polls @1s) plus one fact-verified `failed` op and one synthetic fabricated-200-with-incomplete op; expected: retry_completed=1 / retry_failed=1 / http200_not_completed=1 with the correct id sets.
  - `samples/sample_recovery_200_not_terminal.json` — synthetic negative fixture (canonical: false): all three ops accepted (200/202) with no verified terminal completion (one fabricated `terminal:"completed"` with verified:false); expected: retry_completed=0, all three in http200_not_completed.
  - `samples/expected_output.txt` — captured PASS run of the canonical fixture.
  - `README.md` — reading order (contract → check → fixtures) + verification commands + explicit "what was not changed" (no source/receipt edits).
- Verified on the repo root (all four plan commands): canonical → exit 0 PASS; negative → exit 0 PASS; mutated-negative (expected retry_completed count 1→2) → exit 1 FAIL with "count 1 != recorded count 2"; py_compile → exit 0.
- No production code, receipts, or fixtures outside `parallel-delivery/5/` were modified; only the plan file plus new files under `parallel-delivery/5/` are staged (7 files, 557 insertions).

## Plan Change Log

## Review Triage Log

### 2026-12-30 — Review pass (quick, inline)
- intent_gap: 0
- bad_spec: 0
- patch: 0
- defer: 0
- reject: 0
- addressed_findings:
  - none

## Verification

**Commands:** (paths run from the repository root; `PD5` = `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/parallel-delivery/5`)
- `python PD5/check_recovery_report.py PD5/samples/sample_recovery_terminal.json` -- expected: exit 0 PASS (canonical: retry_completed = 1 with the 3.18-derived operation_id, retry_failed = 1, http200_not_completed = 1, each listing its ids), see `PD5/samples/expected_output.txt`
- `python PD5/check_recovery_report.py PD5/samples/sample_recovery_200_not_terminal.json` -- expected: exit 0 PASS (negative: retry_completed = 0, all 200-with-incomplete ops in http200_not_completed)
- Mutated negative check (fabricated 200-with-incomplete moved into retry_completed must fail): `python -c "import json,os; d=json.load(open('PD5/samples/sample_recovery_terminal.json')); d['expected']['retry_completed']['count']=2; json.dump(d,open(os.path.join(os.environ['TEMP'],'mutated_count.json'),'w'),indent=2)"` then `python PD5/check_recovery_report.py $env:TEMP\mutated_count.json` -- expected: exit 1 FAIL with "count 1 != recorded count 2" (an incomplete op is never counted as completed)
- `python -m py_compile PD5/check_recovery_report.py` -- expected: exit 0

**Manual checks (if no CLI):**
- README reading order points to contract doc → check script → fixtures, and notes the negative check (fabricated 200-with-incomplete absent from retry_completed) plus that no source/receipt files were modified; `git status` shows only new files under `PD5/`.

## Auto Run Result

- **Summary of change:** Delivered the offline, deterministic QA artifact for ticket 3.5 — the recovery report contract that counts `retry_completed` only by a verified terminal fact (async operation observed `completed`), never by HTTP 200 accept. This is the independent parallel-delivery lane under `epic-durability-recovery/parallel-delivery/5/`, mirroring the ticket 3.6 `metric-predicates/` pattern. It matches the parent card `t_506ca9b4` acceptance (hindsight-heal.py must count `retry_completed` from the body, not from HTTP 200).
- **Files changed:**
  - `recovery-report-contract.md` — authoritative contract: snapshot/operation-entry schema, three bucket definitions and precedence, four invariants (disjointness, existence, no-200-as-completion, no fabrication), poller terminal semantics (poller.py line refs), 3.18 fixture provenance, check-script usage.
  - `check_recovery_report.py` — pure-stdlib check (json only): bucketizes `async_operations` by verified terminal fact, asserts each bucket's count + id set against the `expected` block, enforces disjointness/existence and a canonical-flag guard; exit 0 = PASS, exit 1 = FAIL.
  - `samples/sample_recovery_terminal.json` — canonical fixture (canonical: true) derived from the accepted 3.18 receipt (run_id 1798483575-35313, operation_id_sha256 0bb5d969…aa80), plus one fact-verified `failed` op and one synthetic fabricated-200-with-incomplete op.
  - `samples/sample_recovery_200_not_terminal.json` — synthetic negative fixture (canonical: false): three accepted ops, no verified terminal completion.
  - `samples/expected_output.txt` — captured PASS run of the canonical fixture.
  - `README.md` — reading order + verification commands + explicit "what was not changed".
  - `story-…-http-plan.md` — this plan file (spec): Delta 1 implementation notes, PD5-relative verification commands, triage log, and this result.
- **Review findings breakdown:** Review pass was clean (quick/inline): 0 patches, 0 deferred, 0 rejected. No defects found; nothing to fix.
- **Follow-up review recommended:** false (single small offline stdlib artifact; no review-driven fixes).
- **Verification performed:** all four plan commands run from the repo root on Python 3.15.2 — (1) canonical fixture → exit 0 PASS (retry_completed=1, retry_failed=1, http200_not_completed=1 with correct id sets); (2) negative fixture → exit 0 PASS (retry_completed=0, all three in http200_not_completed); (3) mutated negative (recorded retry_completed count forced to 2) → exit 1 FAIL "count 1 != recorded count 2" (fabricated 200-with-incomplete is never counted as completed); (4) `python -m py_compile` → exit 0. Manual: README points contract → check → fixtures; `git status` shows only new PD5 files plus this plan.
- **Residual risks:** Offline/deterministic only — no live `hindsight-heal.py` or service was exercised; the live report-vs-`GET /operations` comparison and the parent card's owner release gate remain open on `t_506ca9b4`. Verification command 3 is documented for Windows PowerShell (`$env:TEMP\mutated_count.json`); POSIX shells would use `$TMPDIR`-equivalent paths.

## Independent controller QA RED — JSON verified flag coercion

Existing terminal and 200-not-terminal samples independently PASS, but `check_snapshot` accepts a mutated canonical completed record whose literal JSON `verified` is the string `"false"`, rather than the boolean `true`: it returns the completed ID and zero errors. This violates the recovery-report contract and the user's explicit typed JSON validation requirement. Root: `bool(op.get("verified"))` coerces nonempty strings. Add focused regression for literal boolean type, malformed `verified` and missing/duplicate operation identity (no double count); reject malformed source data, preserve legitimate completed/failed/incomplete buckets and exact 3.18 accepted receipt. Local deterministic contract only; actual deployed outage remains 3.4. Existing 3.5 original native run is paused dev-verify after self-marking done, preserved commits `dc39e148c4` and `3768431004`; reopen and repair with BMAD, final status built rather than self-done. Keep 7.9 global admission priority before new repair, no shared DB writes, no other agents, push or merge.
