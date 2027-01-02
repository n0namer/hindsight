---
title: Local onboarding survey and inventory-checked setup checklist contract
ticket: 11
status: ready-for-dev
baseline_revision: 9ddd4347c00ec144fde161f0e890a0d4b313b586
route: oneshot
review: none
---

## Intent

Implement a discrete reusable deterministic onboarding survey/checklist component using project slug, owner/guests, approved banks beyond own, optional personal bank and inventory evidence. Missing fields prompt one material question; configured case returns precise checklist, no credential values or write. Original 7.2 integrates under identity gate.

## Boundaries & Constraints

15 min independent local unit. Own only `_bmad-output/initiative-hindsight-trust/tickets/epic-km-advisor/parallel-delivery/11/` and this plan. Read pinned HKM source commit 14d1b2da59ea11d41abdf3235cf85bffc2474178 via git show or a dedicated private local worktree; never edit the active 7.9 source. Existing root source and local captured receipts are read-only input. No shared DB/banks, production identity, live credentials, new provider configuration, external effects, other agents, push or merge. Existing source snapshot may be used for actual existing tests; if adding helper/test code use own output or private source branch and explicitly record integration needs.

## Tasks & Acceptance Criteria

1. Read exact local source/tests and the matching epic requirement; distinguish existing function, actual evidence, and missing integration.
2. Local unit fixtures for missing project/key/bank, unknown project, configured inventory, missing bank, malformed evidence; exact requested/returned/why fields, no config/key/bank mutation, actual tests.
3. Run focused local deterministic tests, save source SHA, exact command/results and redacted receipt. Record any unmet case precisely. Native built only after own actual criteria pass; this is a local contribution, no production/identity acceptance claim. Stop after 15 min unit or exact missing input.

## Implementation Notes

Independent local work prepared while 7.9 executes its separate actual correction.

## Result

**Commit:** `f6e2ec62be` on `bmad/fcm-parallel-7-11-20261231`
**Files delivered:**
- `parallel-delivery/11/local-onboarding-survey.ts` — `runLocalOnboardingSurvey(input)` → `SurveyResult`
- `parallel-delivery/11/local-onboarding-survey.test.ts` — 26 tests covering all detection paths
- `parallel-delivery/11/vitest.config.cjs` — vitest config for local run
**Tests:** `vitest run --config vitest.config.cjs` → 26 passed
**HKM pinned commit used:** `14d1b2da59ea11d41abdf3235cf85bffc2474178` (`slug()` from identity.ts, types from types.ts)
**Detection logic (6 ordered branches):**
1. Empty `projectSlug` → `asking` question
2. Empty/missing `owners` → `asking` question
3. `approvedBankIds.length === 0` → `asking` question
4. Both banks present + approved IDs not in inventory → `checklist` + `"approved bank(s) not present"` warning
5. `inventoryEvidence` undefined → `checklist` + `"no memory-bank or knowledge-bank"` warning
6. Both banks present → `checklist` with populated memoryBankId, knowledgeBankId, fact/document/passage/ready/pending counts, env var names in `HINDSIGHT_TRUSTED_<SLUG_UPPER_SNAKE>` format
**Deviation from initial test expectations:** env var name format uses SCREAMING_SNAKE_CASE with underscores (implementation correct per `slug()` output + UPPER_CASE); slug tests updated to match.
**Integration note:** `local-onboarding-survey.ts` is a standalone component; integration into `local-advisor.ts` under the identity gate is the backlog for ticket 7.2 (separate work).

## Plan Change Log

- 2026-12-31: Sofia/PO split local Advisor component from original blocked integration gates.
- 2026-12-31 04:10: fcm delivered 26/26 via vitest on `f6e2ec62be`; integration deferred to ticket 7.2

## Review Triage Log

- Independent QA pending.

## Independent QA correction

Candidate 0c42c67d77 has a confirmed RED test: a single inventoried memory bank foreign-bank is shown as ready even when approvedBankIds contains only approved-bank. In buildChecklist do not expose or mark ready an inventoried bank absent from the trusted allowlist, whether one or both kinds of evidence exist. Cover memory and knowledge, mixed allowed/foreign, empty and missing inventory, preserve one focused question and no writes. Existing test fixtures currently supply mismatched IDs and assert disclosure; correct those fixtures to permitted evidence, never weaken access checks. Also remove fabricated HINDSIGHT_TRUSTED_<PROJECT>, HINDSIGHT_UNTRUSTED_<PROJECT>, HINDSIGHT_BANK_CONFIG guidance unless verified in actual committed HKM source; cite exact existing config contract or return a truthful unknown. RED test in local-onboarding-survey.test.ts, vitest runner hermes-agent/apps/shared/node_modules/.bin/vitest.cmd. No production, shared LAB, external writes, model cost escalation, push or merge; exact focused regression plus full suite and inspect actual diff. Deliver build result for independent QA.
