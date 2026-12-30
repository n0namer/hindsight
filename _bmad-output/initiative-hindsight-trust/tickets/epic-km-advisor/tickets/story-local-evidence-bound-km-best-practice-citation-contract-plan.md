---
title: Local evidence-bound KM best-practice citation contract
ticket: 12
status: ready-for-dev
baseline_revision: 9ddd4347c00ec144fde161f0e890a0d4b313b586
route: oneshot
review: none
---

## Intent

Prepare reusable typed evidence-citation validation for KM-architecture-and-usage. Citation must be actual retrieved document ID supplied by scoped trusted evidence, never assumed or fabricated. Missing, foreign or mismatched document yields citation unavailable. Original 7.4 owns live retrieval/integration.

## Boundaries & Constraints

15 min independent local unit. Own only `_bmad-output/initiative-hindsight-trust/tickets/epic-km-advisor/parallel-delivery/12/` and this plan. Read pinned HKM source commit 14d1b2da59ea11d41abdf3235cf85bffc2474178 via git show or a dedicated private local worktree; never edit the active 7.9 source. Existing root source and local captured receipts are read-only input. No shared DB/banks, production identity, live credentials, new provider configuration, external effects, other agents, push or merge. Existing source snapshot may be used for actual existing tests; if adding helper/test code use own output or private source branch and explicitly record integration needs.

## Tasks & Acceptance Criteria

1. Read exact local source/tests and the matching epic requirement; distinguish existing function, actual evidence, and missing integration.
2. Local fixture tests for exact existing evidence ID, absent target, wrong target, invented ID, unauthorized scope and missing evidence; actual redacted test results, no real policy invented.
3. Run focused local deterministic tests, save source SHA, exact command/results and redacted receipt. Record any unmet case precisely. Native built only after own actual criteria pass; this is a local contribution, no production/identity acceptance claim. Stop after 15 min unit or exact missing input.

## Implementation Notes

Independent local work prepared while 7.9 executes its separate actual correction.

## Plan Change Log

- 2026-12-31: Sofia/PO split local Advisor component from original blocked integration gates.

## Review Triage Log

- Independent QA pending.
