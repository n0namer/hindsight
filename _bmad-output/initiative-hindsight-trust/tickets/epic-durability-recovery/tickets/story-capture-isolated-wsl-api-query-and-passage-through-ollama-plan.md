---
title: "Capture isolated WSL API query and passage through Ollama"
type: chore
ticket: 15
created: "2026-12-28"
status: done
baseline_revision: b3f6d41c2ffcb2eb1ff01a68eb1d293e92fe4912
route: full
route_source: pinned
risk: high
review: 'thorough'
review_source: 'pinned'
lenses_ran: [blind-hunter, edge-case-hunter, verification-gap, intent-alignment]
review_loop_iteration: 0
followup_review_recommended: false
context: []
warnings: [oversized]
deferred: []
---

<intent-contract>

## Intent

**Problem:** The original v1 and v2 3.15 receipts are both BLOCKED. Independent PO review found that v2 already contains separately derived list/recall identity hashes, a captured full-input hash that proves the synthetic passage was unprefixed, pre-request PID listener ownership, finite 1024d upstream results and cleanup. The v2 receipt's auxiliary `matching_memory` calculation happened before recording recall hashes, and its passage-prefix count was constant; neither field is to be used as proof. The paused Codex Loop run is `20261228-184055-6804`.

**Approach:** Perform read-only verification of the staged v2 receipt and saved `/tmp/wire315-harness-v2.py`; do not launch the API or harness. Write and stage a separate redacted verifier addendum with a narrow PASS or exact BLOCKED finding. Preserve both original BLOCKED receipts as historical records. 3.14 may consume only the verified narrow tracer evidence and must complete its other gates separately.

## Boundaries

**Always:** Check staged `../receipts/3.15-local-api-wire-v2.json`, v1 history and harness source. Confirm harness SHA-256 `2e2f705725c4c675569c6846455272b6a249a4a2d53508f29546327224ebcea0`, source SHA `b3f6d41c2ffcb2eb1ff01a68eb1d293e92fe4912`, model digest `ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d` and normalized config hash from receipt. Stage only `../receipts/3.15-local-api-wire-v2-verifier-addendum.json` as the new tracked output.

**Never:** Execute a third API/harness run; start or restart API/proxy/pg0/Ollama; modify v1/v2 receipt, harness, 3.14 artifacts, source, VPS, production or banks. Do not change the original v2 `status: BLOCKED` or `failure` fields. The addendum is a separate verifier conclusion, not a rewrite of the run.

## Acceptance

1. **Independent identity field provenance.** Inspect the matching harness source: list hashes are computed from `items[0].id` and `items[0].document_id`; recall hashes are computed from the selected `results[i].id` and `results[i].document_id`. Recompute equality of the four saved hashes and SHA-256 of `doc-<run_id>` against both document hashes. Explain that the earlier `matching_memory` boolean is auxiliary and does not create the four hashes; the later independent field hashes and comparisons are the identity evidence. If any field path or hash is absent/mismatched, BLOCKED.

2. **Exact capture bytes.** Recompute SHA-256 of the replay fixture's plain passage and the query prefix (with a real LF) plus replay query. Match them to captured decoded input hashes and predeclared expected hashes/body hashes. The retained passage's `passage_prefix_occurrences=[0]` was hardcoded and must be excluded from measured evidence. A full-input hash match to the exact plain fixture proves no added passage prefix under SHA-256 collision assumptions. Record measured query prefix count, real LF, literal-backslash-n absence, model and mode absence. If hashes do not match, BLOCKED.

3. **Ownership, wire result and cleanup.** Verify harness order: `ss -ltnp` PID/listener map for API, pg0 and proxy and pg0 directory is captured before `window='retain'`; map PIDs to process commands and allocated ports. Confirm Hindsight retain/list/recall HTTP 200; retain/recall proxy captures upstream HTTP 200, one decoded finite 1024d vector each, and matching model/input counts. Confirm post-stop absence of the same PIDs and closed ports from saved independent observations; optional fresh read-only PID/port check may supplement them. Record exact fields and exit codes, not a generic cleanup boolean. If ownership or cleanup cannot be verified, BLOCKED.

4. **Separate verdict.** Create redacted staged `../receipts/3.15-local-api-wire-v2-verifier-addendum.json` with receipt/harness SHA-256, source/model/config identifiers, per-check evidence references and recomputations, SHA-based prefix inference and its limit, PID/port observations, exit codes, `PASS_NARROW` or exact BLOCKED reason, and exclusions. No raw bodies, vectors, credentials or private content. `PASS_NARROW` accepts only this isolated synthetic retain/list/recall tracer for the same source/model/config. Batch, startup/preflight, tenant override, variant selection, ONNX comparison, stored-vector compatibility, image lineage and production remain outside 3.15.

## Completion criteria

The verifier addendum is the only new work product. PASS_NARROW requires all four checks and independent review of the addendum. The original v2 receipt remains BLOCKED with `harness_reported_status: PASS` as a historical fact. A missing observation yields BLOCKED with its precise field. Do not propose or run a third tracer to resolve an interpretive gap; return the decision to the controller.

</intent-contract>

## Code Map

- `/tmp/wire315-harness-v2.py` — saved read-only harness source; SHA-256 above.
- `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.15-local-api-wire-v2.json` — staged original v2 BLOCKED receipt.
- `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.15-local-api-wire.json` — preserved v1 BLOCKED receipt.
- `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.14-wire-contract.json` — partial downstream evidence, read-only.

## Tasks & Acceptance

- [ ] Read-only inspect staged v2 receipt and matching harness digest; verify source/model/config identifiers and preserve v1/v2 history.
- [ ] Recompute list/recall identity relations and fixture/captured input hashes; document why auxiliary boolean and constant passage counter are not relied upon.
- [ ] Check pre-retain PID listener ownership, Hindsight/upstream finite1024 records and run-owned cleanup without starting a service.
- [ ] Write and stage redacted `3.15-local-api-wire-v2-verifier-addendum.json`; obtain independent review; hand narrow PASS or precise BLOCKED to controller and 3.14.

## Implementation Notes

- The v2 harness computed `matching_memory` before saving recall hashes, but then separately computed `H(item['id'])` and `H(item['document_id'])` from the actual recall result and compared both with separately saved list hashes. Acceptance depends on those later field hashes, not the boolean's order.
- The v2 harness hardcoded `passage_prefix_occurrences=[0]`; it also captured SHA-256 of the decoded inbound passage input. Match that hash to SHA-256 of the exact plain synthetic passage to prove no added bytes. State the collision assumption and do not call the counter measured.
- The saved harness asserted source/model identity before the calls. Its pre-request `ss` listener map was captured before `window='retain'`; the receipt names API, pg0 and proxy PIDs and ports. The existing post-harness audit records them absent and closed. Recheck read-only if useful; do not launch a new service.

## Plan Change Log

- 2026-12-28, run `20261228-184055-6804`: original plan repaired from empty frontmatter; first v1 tracer later returned BLOCKED.
- 2026-12-28, v2 attempt: corrected capture was executed once, but its original receipt was marked BLOCKED because independent reviewers read a pre-hash auxiliary comparison and constant prefix counter as missing evidence.
- 2026-12-28, review-only re-drive: independent PO analysis found the saved field hashes and full-input capture hash sufficient for a narrower proof. This plan authorizes only a verifier addendum and review, not another run; old receipts stay BLOCKED.

## Review Triage Log

- Resolve the two v2 audit objections with the exact field provenance and full-input hash argument. Any reviewer who finds a real missing observation returns precise BLOCKED rather than requesting a third run by default.

## Verification

- Parse staged v2 JSON and confirm its hash against the addendum; check `/tmp/wire315-harness-v2.py` SHA-256. Independently recompute passage, query and document hashes from replay fixtures/nonce and compare the four identity hashes.
- Inspect saved harness order and receipt pre-request listener records; confirm both upstream responses are 200 with finite 1024d vectors, all three Hindsight calls 200, and run-owned PIDs/ports absent after stop.
- `python -m json.tool _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.15-local-api-wire-v2-verifier-addendum.json`; `git status --short -- _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.15-local-api-wire-v2-verifier-addendum.json` must show staged added path; run `git diff --cached --check` and inspect addendum for raw bodies/vectors/credentials. No API/harness command is a verification step.

## Auto Run Result — historical v2 attempt

Status: blocked. The single v2 run reported retain/list/recall and upstream HTTP 200 with finite 1024d vectors. Its original receipt records BLOCKED because the harness computed an auxiliary identity comparison before saving recall hashes and wrote constant zero passage-prefix counts. The staged v2 receipt and v1 receipt remain unchanged. The new verifier verdict belongs only in the separate addendum; this historical result is not a PASS.

## Controller acceptance — 2026-12-28

- Narrow 3.15 acceptance: `3.15-local-api-wire-v2-verifier-addendum.json` records independent review and `PASS_NARROW`; the original v1/v2 receipts remain `BLOCKED`. The controller re-parsed the addendum and recomputed the fixture/input hashes, list/recall ID and document hash equalities, HTTP/vector predicates, and saved PID/port cleanup predicates without a third API run.
- Loop run `20261228-184055-6804` was stopped after its worker reported `task_complete` but the controller remained `dev-running`. The task's automated finalization did not complete; this `done` status is a documented manual acceptance of the narrow result, not a claim that the Loop completed or that HKM/VPS is working.
- The saved post-harness cleanup observations lack their original commands, timestamps and individual exit codes. Story 3.14 still owns batch, startup/preflight, tenant override and other wire checks; stored-vector compatibility, image lineage and production cutover remain separate gates.
