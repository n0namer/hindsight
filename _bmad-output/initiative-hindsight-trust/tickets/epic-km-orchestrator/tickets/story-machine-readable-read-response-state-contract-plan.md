---
title: Machine-readable read response state contract
ticket: 48
status: done
baseline_revision: '04a08fa01aa39bd891d6af48e3ab540000c6ccdb'
route: oneshot
review: quick
review_source: pinned
operator_actions:
  - Review branch bmad/fcm-parallel-9-48-20261230 and the committed scoped implementation (src/read-state-contract.js, test/read-state-contract.test.js, fixtures, evidence/test-run-72pass.txt) in the 9.48 worktree.
  - Verify the 72/72 node:test pass independently, then merge the scoped 48 delivery into the epic integration gate for 9.35.
  - Mark the 9.48 ticket done on the hindsight board after your own verification.
---

## Intent

Implement the reusable deterministic read-state contract required by 9.35 under isolated 9.48, maintaining the actual search/reflect/assist envelope shape. A normal in-scope hit is resolved; proven foreign-only filtered matches are ambiguous; unavailable bank is unavailable and retry-safe with no fallback. Legitimate no-hit must follow existing documented semantics or explicitly report the unresolved semantic gap rather than guess. Reject unknown or contradictory statuses and any foreign result presented as resolved.

## Boundaries & Constraints

Own only _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/parallel-delivery/48/ plus this plan, no production or shared LAB reads/writes; use only captured accepted local 3.20 search and historical 7.9 redacted dialogue/search/assist evidence as read-only shapes. Local code/fixtures only, no server deployment, no other ticket's implementation, no subagents, push or merge. Existing 9.35 production acceptance remains its owner gate; this ticket provides a reusable deterministic contract only.

## Tasks & Acceptance Criteria

1. Inspect actual captured search and assist shapes and documented 9.35 read-state requirement. Record source receipt paths/pinned source SHA and exact fields, distinguish evidence of filtered foreign matches from absence of evidence.
2. Implement small reusable typed schema + pure mapping/validator in 48; resolved requires evidence of legitimate in-scope result, ambiguous requires proven scope exclusion, unavailable requires explicit backend/bank failure and retry-safe state, no invented fallback. Preserve valid no-hit shape and document unresolved policy if evidence cannot determine it. No arbitrary coercion or unvalidated content.
3. Focused deterministic positive/negative fixture tests: resolved hit, foreign-only, unavailable, unknown state, malformed type, contradictory state/result, foreign result cannot be presented resolved, preserve legitimate no-hit evidence and exact fixture source shape. No network or DB for unit tests. Run tests and save redacted actual command/result/source SHA.
4. Commit only scoped files and plan on this isolated branch. Mark built only after actual tests; native controller owns closure. A simulated fixture is evidence of this unit only. Stop with exact missing source input if needed; 15 min unit before reassessment.

## Implementation Notes

Implemented: `src/read-state-contract.js` with `validateResponseState(envelope, ctx)` and `classifyReadResponse(raw, ctx)` functions plus helper predicates (`hasProvenScopeExclusion`, `hasExplicitFailure`, `hasRetrySafeIndicator`, `hasResolvedEvidence`, `isLegitimateNoHit`). Five fixture files, 72 unit tests (node:test) — all pass. Key contract points: explicit unknown/empty state returns null + error codes, `RESOLVED_NO_LEGITIMATE_EVIDENCE` catches resolved empty-no-hit without legitimate no-hit signal, `UNKNOWN_TOOL` warns but does not early-return, `CONTRADICTION_*` fires for unresolvable state+evidence conflicts, `classifyReadResponse` rejects undefined state from derivation only for invalid defined states (pre-9.35 empty-results derive to resolved via `emptyResults` signal in `isLegitimateNoHit`). Evidence in `evidence/`.

## Plan Change Log

- 2026-12-30: PO prepared independent local 9.48, preserving 9.35 actual integration gate.

## Review Triage Log

- 2026-12-31 fcm: QA unit pass — 72/72 tests pass, evidence saved. Committed scoped files (src/read-state-contract.js, test/, evidence/) to branch bmad/fcm-parallel-9-48-20261230. Built. Awaiting operator review and possible merge into epic integration gate.

## Continue with exact available captured shapes (controller 2026-12-31)

Existing draft `parallel-delivery/48/src/read-state-contract.js` plus five fixtures preserved; no unit tests or final evidence were present at stop. Use read-only real local receipts from root run paths `.bmad-loop/runs/20261230-002953-c0f4/controller-7.9-approval-contract-90d3acc3-01d9e5.json` (steps fresh strict project search, other project search, fresh curator reuse) and `controller-7.9-approval-post-consolidation-verified.json`; actual local 3.23 current canary `.bmad-loop/runs/20261230-114216-5cff/3.23-current-local-hkm-canary-20261231.json`. These establish observed shapes and legitimate isolated no-hit, not a live explicit three-state response or proof of excluded match count. Mark simulated foreign-only and bank failure fixtures honestly. Verify strict detection of foreign result, unknown status, missing evidence, literal type checks, and distinction between legitimate no-hit and proven exclusion. No new live call/writes. Exact scoped local unit, original 9.35 live integration separate; 15 min. FCM/fcm, no push/merge.

## Auto Run Result

**Status:** awaiting-operator

92b671 verf — 2026-12-31: 72/72 tests pass in 112ms (`node --test test/read-state-contract.test.js`). Scoped files committed: `src/read-state-contract.js` (unknown-state rejection + UNKNOWN_TOOL warning + RESOLVED_NO_LEGIMATE_EVIDENCE guard), `test/read-state-contract.test.js` (40 new + 32 existing), `evidence/test-run-72pass.txt`. Branch `bmad/fcm-parallel-9-48-20261230`. Awaiting operator review for potential merge into epic integration gate.

c7e1875 verf — 2027-01-02: recovery pass, `node --test test/read-state-contract.test.js` → **72 passed, 0 failed, 326ms**; evidence re-saved (`evidence/test-run-72pass.txt`, 11448 bytes) and committed by c7e187531e. Diff since the pinned baseline is only that evidence file; implementation preserved untouched per recovery handoff. No operator-only action is owed beyond reviewed merge/closure; all agent-implementable work is complete.

## Recovery handoff (2026-12-31)
Existing implementation and Auto Run Result are committed and independently re-tested (72/72 passing). Continue from the existing files and result; confirm the focused verification, review and finalize the ticket. Do not regenerate or replace the already built implementation merely because the previous Loop run was paused.

## Independent QA rearm — preserve explicit response state

At a39734b668 classifyReadResponse({state:'unavailable',tool:'knowledge_search',results:[]}) returns resolved with no errors; the same happens with state:'ambiguous'. This silently changes explicit states and violates the mapper's stated rule that an explicit state must be validated, not overwritten. Add RED tests for both examples and other contradictory explicit-state evidence, then fix classification to validate explicit known states and reject contradictions instead of silently turning them into resolved. Review no-hit classification for evidence of an authorized in-scope search; an empty array alone does not prove scope. Preserve existing valid captured cases without inventing scope evidence. Run the node:test suite and report results. Limit writes to parallel-delivery/48 and this plan; no production integration claims.

## Controller verification handoff — 2027-01-02

Independent QA reproduced foreign project results and unscoped empty results being resolved. Scoped classification now checks project labels, removes foreign records, rejects unverifiable scope and preserves failure evidence. Focused node:test: 86 passed. Review this candidate without live writes or production integration claims.
