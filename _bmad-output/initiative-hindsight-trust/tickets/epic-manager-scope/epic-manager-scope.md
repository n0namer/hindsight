---
tracker_id: ""
id: 1
type: epic
title: "Manager strict scope"
parent: initiative-hindsight-trust
covers: [R1, R3, R4]
sources: []
companions: []
after: []
refined: true
hitl: false
risk: high
---

# Manager strict scope

## Description

Knowledge Manager in production returns only facts of the requested project: reflect, search (project-scoped and domain-only), assist and curation all use strict matching, empty tags can never silently widen the result, and the Coolify compose pin survives redeploys.

## Requirements

Each epic requirement maps to one or two initiative requirements (parent id noted). Every line is checkable on its own.

1. **R1 — strict reflect (parent: initiative R1):** project-scoped `reflect` sends `all_strict` and returns only the requested project's facts; verified on the QA bank positive (own facts found) and negative (foreign / untagged facts absent) in both directions.
2. **R2 — strict search (parent: initiative R1):** project-scoped and domain-only search apply strict matching — `all_strict` on `[project(,domain)]`; untagged legacy facts stay hidden under strict and remain reachable only on the unfiltered path reserved for owner/operator identities (ADR-0009 §6).
3. **R3 — omission guard (parent: initiative R3):** empty tags with strict intent are refused server-side (`assertStrictTags` refusal guard, C7); no client path silently widens the result set.
4. **R4 — strict assist (parent: initiative R1):** `assist` inherits the same strict scope resolution (project+domain passed through) and never widens on empty or absent tags.
5. **R5 — curation routing (parent: initiative R4):** curation recall/search use `all_strict` with `project:<slug|global>` + domain; classification routing passes project+domain to the write, and a project-less write is tagged `project:unscoped`, never silent global.
6. **R6 — deploy durability (parent: initiative R1, R3):** the Coolify compose pin keeps the strict image and env across redeploys; verified unchanged after a redeploy.

## Decisions

- 2026-12-17: **untagged = legacy-global** — hidden under strict modes, reachable only unfiltered (untagged-directive exception stands); ADR-untagged-policy ACCEPTED.
- 2026-12-17: **no backfill of the existing 21k facts** — strict filtering on the read paths costs and risks less than rewriting legacy facts; backfill requires separate owner approval.
- 2026-12-17: **strict reflect/search/domain deployed** — E1+E2 (then M4 search/curation strict on the combined overlay) deployed and independently verified (`hindsight-knowledge-manager:strict-20261217T143939Z` → `combined-20261217T184356Z`; PASS 10/10, combined diff review 5/5).
- 2026-12-18: **merged curation accepted** — M4 strict + M6 projectless merged: curation recall/search strict; project-less writes tagged `project:unscoped` (artifacts/curation-merged.md; folded into the full-combined curator prep).

## Outcome

For the Hermes memory owner: every project-scoped Knowledge Manager answer (reflect, search, assist, curation) stays inside its project; empty-tag calls fail closed instead of silently widening; untagged legacy is hidden under strict and reachable only by an explicit owner/operator unfiltered role; and the strict configuration survives redeploys via the Coolify compose pin.

## Done when

- [ ] R1: project-scoped reflect returns only the requested project's facts — proven positive and negative on the QA bank.
- [ ] R2: project-scoped and domain-only search hide untagged legacy under strict; unfiltered read only for owner/operator.
- [ ] R3: empty tags with strict intent are refused (omission guard); no client path widens silently.
- [ ] R4: assist resolves scope strictly (project+domain; no widening on empty tags).
- [ ] R5: curation routing passes project+domain; a project-less write is marked project:unscoped, never silent global.
- [ ] R6: the Coolify compose pin is verified unchanged after a redeploy.

## Boundaries

- Caller-key rejection, bank binding and the C1 migration belong to epic-identity-binding.
- Queue metrics and backup/rollback belong to epic-ops-observability; the end-to-end proof belongs to epic-e2e-acceptance.
- Must not change: bank content without owner approval; no 21k-fact backfill without separate owner approval.

## References

- parent — _bmad-output/initiative-hindsight-trust/initiative-hindsight-trust.md, Requirements R1/R3/R4
- decision — .opencode/teamwork/20261217-135145-f28f/artifacts/adr-untagged-policy.md; architecture/curation-merged.md (merged curation)
- evidence — .opencode/teamwork/20261217-135145-f28f/final.md; artifacts/tags-match-docs-alignment.md
- architecture — _bmad-output/initiative-hindsight-trust/architecture-hindsight-trust/adr-0009-identity-access.draft.md; adr-0010-cross-project-reuse.draft.md

## Notes

- Decision: 2026-12-18: tracer bullet = entry 1 "QA bank fixture and strict reflect proof" (thinnest path through the QA-bank, live tag-matching and evidence layers; the QA bank + token is its hitl starter). Parallel lanes = QA-bank proof (1-2), Manager source (3-6), deploy/pin (7-8). Deferred scope = identity-gated unfiltered read to epic-identity-binding, E2E suite to epic-e2e-acceptance.
