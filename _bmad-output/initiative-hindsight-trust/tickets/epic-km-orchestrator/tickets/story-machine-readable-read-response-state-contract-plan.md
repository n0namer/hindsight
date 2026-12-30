---
title: Machine-readable read response state contract
ticket: 48
status: ready-for-dev
baseline_revision: 1456eff1ecfe524113f3cf913b604341c69d6c6a
route: oneshot
review: none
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

No implementation or acceptance yet.

## Plan Change Log

- 2026-12-30: PO prepared independent local 9.48, preserving 9.35 actual integration gate.

## Review Triage Log

- Independent QA pending.
