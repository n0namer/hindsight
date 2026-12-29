---
tracker_id: ""
id: 7
type: epic
title: "KM as Advisor"
parent: initiative-hindsight-trust
covers: [R2, R3, R4]
sources: []
companions: []
after: []
assignee: ""
refined: true
hitl: false
risk: medium
---

# KM as Advisor

## Description

Knowledge Manager guides a connecting agent instead of answering blindly: when the caller has no project, key or bank it asks which project the agent works on, runs a short onboarding survey, cites stored best practices, and gives exact key and config steps; it never writes and never advises global by default. Serves parent R2 (identity), R4 (routing) and R3 (no silent fallback).

## Outcome

For the Hermes memory owner and any agent connecting to KM: proactive dialogue identifies gaps in reusable knowledge, asks focused questions and incorporates answers into a grounded structured proposal; an unconfigured caller is asked which project it works on instead of silently getting global advice, and a configured caller gets an inventory-checked setup checklist plus evidence-backed warnings that cite stored KM best practice; the advisor only reads and advises, so every write stays on the normal ingest path (parent R2/R3/R4 signal: no unbound caller, no silent fallback).

## Requirements

- R1 (parent R4): the advisor acts in every KM aspect - inventory, search/recall, reflect, preview, ingest, operation status, archive and assist - and each aspect's trigger from the behavior table produces its advisor behavior (message, question, warning or checklist), never a silent answer.
- R2 (parent R2): a caller without project, key or bank is asked which project it works on and surveyed (project slug, owner/guests, banks read beyond its own, personal bank?) before any advice is given.
- R3 (parent R3): an unknown project never becomes global - without a project the advisor asks; it searches or advises global only on an explicit scope:global, and it flags untagged legacy instead of quoting it as project fact.
- R4 (parent R3): the advisor is read-only - it never writes to banks, never ingests, never changes config, keys or permissions; its maximum action is a warning plus exact steps, and all writes stay on the normal ingest path.
- R5 (parent R3): every warning carries evidence - what was requested, what returned, and why (requested tags, counts, evidence IDs) - so a reader can reproduce the check.
- R6 (parent R4): advice cites the hermes-knowledge best-practice document "KM-architecture-and-usage" (bank-per-trust-domain, tags != security, strict modes, omission, read vs write, reflect single-bank, per-caller keys) by document id, not from model memory.
- R7 (parent R3): where the behavior table says fail-closed the advisor asks, warns or refuses to advise instead of proceeding - inventory miss, project question without project, empty reflect tags, preview with tags but no project, review/uncertain ingest classification, repeated source, not_found or long-pending operation, archive on the wrong bank/parser, and onboarding.
- R8 (parent R4): ingest guidance explains a review/uncertain classification (relationship/confidence), shows evidence IDs and offers source-type/project refinement; a repeated sourceHash points at the existing document and operation and offers update/version instead of a duplicate.
- R9 (parent R4): operation and archive guidance explains not_found or long-pending operations (defect selectMemoryOperationId or async lag) without blind retry, and archive warnings name target bank, parser version and calculated IDs.
- R10 (parent R2): with a project given, inventory is checked (banks exist, project tags, keys) and the answer is an exact checklist - key label -> env name, .hindsight/config.toml, trusted_project_dirs.
- R11 (parent R2): a guest caller is never offered foreign banks - inventory and suggestions stay inside the caller's allowed banks.
- R12 (parent R3): no second dispatcher - the advisor only proposes; permissions, bank selection and routing stay server-side (OperationValidator allowlist), and it never overrides or re-routes a server decision.

- R13 (parent R4; dialogue contract 2026-12-10/11): retrieve scoped evidence, detect gaps in reusable knowledge, and ask at most one focused question per turn. Check evidence-bound questions, no fabricated IDs and no unnecessary questions if evidence is sufficient.
- R14 (parent R4): resume with correlationId, priorContext and answers by questionId; incorporate answers, preserve scope/provenance, do not repeat answered questions, and return a reusable structured proposal requiring approval where applicable. Check a multi-turn synthetic dialogue and zero advisor writes.
- R15 (parent R4): route confirmed new knowledge through existing preview, exact server-side approval, ingest, operation status, readback and replay. Check retrievable fact/reference with provenance, zero duplicate terminal writes, and no writes on unresolved or unapproved input.

## Boundaries

- Advisor only: it reads and advises through the existing knowledge_assist / knowledge_inventory / knowledge_preview tools; it never writes, ingests or changes bank content.
- Not a second dispatcher: permissions and routing stay server-side (OperationValidator allowlist); KM proposes, the server decides.
- Must not advise global scope by default: without a project, require a project or an explicit scope:global.
- Must not change: identity/key binding mechanics (owned by epic-identity-binding), Manager strict matching (owned by epic-manager-scope).

## Done when

- [ ] Live synthetic dialogue detects a missing fact, asks one focused question, incorporates the correlated answer into a reusable proposal, and retrieves the approved canonical ingest by expected ID and provenance; replay creates no duplicates and unapproved input creates no writes.
- [ ] An agent connecting without a project is asked which project it works on and is never given global advice or global search results (QA scenario (a) passes; explicit scope:global is the only exception).
- [ ] Every advisor warning in the QA record cites its evidence (what was requested, what returned, counts/IDs) and the hermes-knowledge document id for the best practice it applies (scenarios (d), (e)).
- [ ] Zero writes from the advisor in QA: before/after readback of banks, config and keys is unchanged across all pilot scenarios, and no ingest operation originates from an advisor call.
- [ ] All eight aspects (inventory, search/recall, reflect, preview, ingest, operation status, archive, assist) show their behavior-table behavior in the pilot QA record: asks on unknown project, checklist with project, no foreign banks for a guest, tag-without-project warning before write.
- [ ] Fail-closed aspects (behavior table column "yes") end in ask/warn/refuse, not in a silent result, and the server-side allowlist remains the only permission decision (no second dispatcher).

## References

- parent — _bmad-output/initiative-hindsight-trust/initiative-hindsight-trust.md, Requirements R2, R3, R4
- design — .opencode/teamwork/20261217-135145-f28f/artifacts/km-advisor-design.md
- behavior table — .opencode/teamwork/20261217-135145-f28f/artifacts/km-advisor-generalized.md
- adr — _bmad-output/initiative-hindsight-trust/architecture-hindsight-trust/adr-0009-identity-access.draft.md (KM admission, D1)

## Notes

- Decision: 2026-12-18 the advisor is read-only: it never writes to banks, ingests or changes config, keys or permissions; its maximum action is a warning plus exact steps (owner intent, km-advisor-design.md).
- Decision: 2026-12-18 the hermes-knowledge document "KM-architecture-and-usage" is the citation source for KM best practice; assist quotes it by id instead of relying on model memory.
- Decision: 2026-12-18 epic-km-advisor stays after epic-identity-binding: per-caller guidance needs bound caller identity first (tickets.toml order).

## Notes

- Decision 2026-12-24: sliced (epic was refined but had no stories). Tracer = story 1 (advisor contract + one fail-closed aspect: unknown project -> ask, never global). All stories read-only; no writes. DRAFT, awaiting approval.

- Decision 2026-12-29: owner reaffirmed proactive knowledge enrichment. Restore acceptance from Conversational Knowledge Intelligence at n0namer/hindsight-knowledge-manager@ebe2d2151cc5d9a75e4c46b0514b323a614be688:docs/architecture/CONVERSATIONAL_KNOWLEDGE_INTELLIGENCE.md. Existing advisor read-only boundary stands; approved writes use canonical ingest.

- Decision 2026-12-29: owner requested local 7.7–7.9 acceptance before VPS rollout. Local synthetic advisor development can precede production identity migration; production 7.1–7.6 and deployment remain gated by epic-identity-binding. Local 7.7–7.9 must prove scoped evidence, fail-closed behavior, explicit approval, and no duplicates in the isolated local instance.
