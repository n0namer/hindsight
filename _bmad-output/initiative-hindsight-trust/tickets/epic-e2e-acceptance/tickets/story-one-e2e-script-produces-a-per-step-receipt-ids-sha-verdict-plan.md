---
title: 'One E2E script produces a per-step receipt (ids, sha, verdict)'
ticket: 1
status: done
baseline_revision: aab9a56f2ae1340766dee1f16b5ec6bd520a71b4
route: oneshot
review: none
---

## Independent controller acceptance

Two actual isolated E2E runs PASS with identical input SHA, completed batch operation d3d3fcb9-dff1-3e94-7aba-6f2ed60aad8f and one synthetic document. Fresh read-only actual API verified exactly one document and same completed operation plus expected internal operations. Prior shared fixture incident preserved; independent shared guard receipt confirms repaired run isolation. Strict negative knowledge-search leg remains 4.2 (SKIP explicit). Accepted lane commit 41027574abe00338829906c3d7bd146a29233377. Plan: C:/Users/USER/Documents/DEV/hindsight-engine-qa-parallel/ticket-4-1/_bmad-output/initiative-hindsight-trust/tickets/epic-e2e-acceptance/tickets/story-one-e2e-script-produces-a-per-step-receipt-ids-sha-verdict-plan.md (SHA256 d3cc6620f2a3ac36a39bc78452e4a4469b3eb02bae7ac1675922251ba1aa4d7a).

Local isolated E2E core only; no production acceptance.
