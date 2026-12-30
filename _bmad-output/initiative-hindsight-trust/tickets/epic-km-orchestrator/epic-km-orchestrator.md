---
tracker_id: ""
id: 9
type: epic
title: "KM orchestrator (bank routing, registry, autopilot)"
parent: initiative-hindsight-trust
covers: [R1, R2, R3, R4, R7]
sources: ["_bmad-output/initiative-hindsight-trust/prd-km-orchestrator.md"]
companions: []
after: []
assignee: ""
refined: true
hitl: false
risk: high
---

# KM orchestrator (bank routing, registry, autopilot)

## Description

Knowledge Manager acts as the orchestrator over memory: it decides the bank and the project tag for every write and read from the authenticated caller identity and a server-owned bank registry instead of trusting the caller. Owner projects stay tags inside `hermes`; a physical bank exists only at a trust-domain boundary (guest/client domain, or the shared library per ADR-0010). Requested bank names are ignored, autopilot acts within policy with audited owner overrides, and lifecycle or failure paths fail closed or hold for owner review. Serves parent R1 (isolation), R2 (identity), R3 (no silent fallback), R4 (routing) and R7 (ops).

## Outcome

For the owner of Hermes memory: no caller can pick or create a bank, every fact lands in the bank its trust domain allows and carries its project tag, a guest sees only its own `guest-*` bank, and an owner read across banks keeps per-fact provenance. When KM is down or signals conflict, the request is refused or held for review with a receipt - never silently written to `hermes` or another project. Every automatic action is reversible or audited, and destructive ones wait for the owner.

## Requirements

- R1 (parent R4): the bank and project tag of every write and read are derived server-side from the authenticated caller identity and the server-owned registry; a requested bank name is ignored or rejected, never honored, and naming a bank creates nothing. Check: a call naming a foreign or nonexistent bank lands in the caller's registered bank or is refused, and the bank list is unchanged.
- R2 (parent R4): retrieval is project-tagged - owner project writes go to `hermes` with `project:<slug>`, a missing or unknown project is written `project:unscoped` (or the advisor asks/refuses), never silent global, and a new project slug creates only a tag, never a bank. Check: A-scoped recall returns A facts only in both directions, an unscoped write is visible as `project:unscoped`, and a new slug leaves the bank list unchanged.
- R3 (parent R2): identity admission - an unknown or missing caller is refused 401/403 and never defaults to `hermes`; owner, operator and guest resolve to server-owned bank sets (owner: all owned banks, unfiltered read; operator: read-only unfiltered probe; guest: own `guest-*` bank only via per-bank MCP, no KM admission); the KM upstream Hindsight credential stays owner-only. Check: negative matrix no-key 401, bogus 401, guest to a foreign bank 403/404, guest to KM refused.
- R4 (parent R2): the registry is the only authority for bank existence - each record names bank, trust domain, status and allowed identities; duplicates are rejected; rename needs owner approval and a migration record; only an owner-confirmed entry authorizes a bank, and Hindsight auto-create-on-first-write is a consequence, never a trigger. Check: registry readback matches every change, a duplicate is refused, an unapproved rename is refused.
- R5 (parent R1): guest trust-domain banks - an owner-confirmed registry entry for a guest domain creates `guest-<domain-slug>` (lowercase, server-assigned, immutable, no caller input) on the first approved write; an ordinary new project creates no bank. Check: the first approved guest write creates exactly that bank and the guest reads it back.
- R6 (parent R1): fan-out read - the owner may read across all allowed banks explicitly with per-fact provenance preserved; guests are single-bank and a guest fan-out is denied. Check: owner recall over `hermes` + `shared-mem` returns facts each tagged with their source bank, and the same call as guest is refused.
- R7 (parent R3): autopilot - default behavior is the optimal action without asking; an explicit owner instruction overrides it for that request only and the override is audited; autopilot is bounded by the registry/policy and never edits policy; every action is reversible-or-audited and reported in a receipt; destructive actions (delete bank/document, permission change) stay owner-gated. Check: an override appears in the audit trail with its request scope, and an autopilot attempt to create an unregistered bank is refused.
- R8 (parent R7): lifecycle - a registered bank with zero documents is flagged in inventory for owner review and never auto-deleted; archive marks it inactive (read-only, new writes refused, data retained); delete is owner-only with explicit approval, a verified backup/export and a registry tombstone; a guest bank archives when its trust domain ends. Check: an archived bank refuses writes and keeps its data, and a delete without a verified backup is refused.
- R9 (parent R3): failure modes fail closed - KM down returns a retry-safe receipt or refusal and never falls back to `hermes`; an unknown project never goes global; conflicting signals (content/tag vs identity/registry, or multi-project) are resolved by identity+registry and held for owner review, never auto-routed across projects; an unknown caller is 401/403. Check: a fault-injected KM outage produces no write to `hermes`, and a conflict is held, not routed.
- R10 (parent R1, R2, R4): the five PRD acceptance scenarios pass as one recorded E2E suite - multi-project isolation both directions; guest denial; owner fan-out with provenance and guest denial; no caller-chosen bank; trust-domain creation vs tag-only. Check: the suite is green with recorded evidence per scenario.

## Done when

- [ ] A caller can never choose its bank: the registry-derived bank is the only destination, and no new project slug creates a bank.
- [ ] Owner project writes carry `project:<slug>` (or `project:unscoped`) and A/B isolation passes in both directions.
- [ ] An unknown caller is 401/403, a guest is confined to its `guest-*` bank, a guest fan-out is denied while the owner fan-out keeps per-fact provenance.
- [ ] An owner-confirmed guest registry entry creates its bank on the first approved write; archive and delete behave per the lifecycle gate with a tombstone and verified backup.
- [ ] KM-down and conflicting-signal paths fail closed or hold for review, never routing to `hermes` or another project.
- [ ] The five PRD acceptance scenarios pass as one E2E suite with recorded IDs and SHAs.

## Boundaries

- Out: tenant schemas (deferred, PRD OQ1); shared-library publication mechanics (ADR-0010); production E2E with fault injection (initiative R6 stays with epic-e2e-acceptance - the E2E here proves only the orchestrator's five acceptance scenarios); Hindsight recall-engine internals.
- Must not: change bank content without owner approval; create a bank outside an owner-confirmed registry entry; auto-delete or auto-archive data.
- Touch point: Hindsight API (production `api-iimetojv5mvhtoffvtuqirrr`) - guard/enforce; owner: epic-identity-binding.
- Touch point: Knowledge Manager (production) - strict scope; owner: epic-manager-scope.
- Touch point: Coolify (service `hindsight`) - compose pin; owner: epic-manager-scope.

## References

- parent — _bmad-output/initiative-hindsight-trust/initiative-hindsight-trust.md, Requirements R1, R2, R3, R4, R7
- prd — _bmad-output/initiative-hindsight-trust/prd-km-orchestrator.md (D1-D7, Autopilot Principle, 5 acceptance scenarios, 6 OQ)
- adr — _bmad-output/initiative-hindsight-trust/architecture-hindsight-trust/adr-0009-identity-access.draft.md (trust-domain banks, caller identity, guest admission)
- adr — _bmad-output/initiative-hindsight-trust/architecture-hindsight-trust/adr-0010-cross-project-reuse.draft.md (shared library circuit, publication)

## Notes

- Decision: 2026-12-21 the epic covers parent R1, R2, R3, R4 and R7. Production E2E with fault injection (initiative R6) stays with epic-e2e-acceptance; the E2E here proves the orchestrator's five acceptance scenarios only, so the two epics do not overlap.
- Decision: 2026-12-21 the epic waits on epic-identity-binding: bank derivation consumes bound caller identity (per-caller keys), so that is a whole-epic gate, not a per-story order.
- Decision: 2026-12-21 tracer bullet = story 1: registry read plus one routed owner write through registry -> resolution -> write -> receipt.
- Assumption: the registry is a server-owned file or table inside the KM deployment read at request time; story 1 settles its exact schema.
- Open question: OQ1 tenant schemas deferred; OQ2 fan-out permission and scoped-token contract (`recall_additional_banks`); OQ3 custom project-bounded KM instance for a guest; OQ4 shared-library consumer grant; OQ5 canonical tag vocabulary; OQ6 archive retention and guest-bank deletion window - each has its owner in the PRD.

## Registry field contract

Contract for the read-only `knowledge_registry` tool (story 22, G1). Deployed response: caller role plus one entry per visible bank, exactly `{bankId, trustDomain, active}`. Owner sees all owned entries, operator reader entries, guest only its own `guest-*` bank; inactive entries are kept with `active: false`; an unknown caller is refused. No field ships without a line here and no line describes a field the tool does not return.

| field | owner visibility | guest visibility | never exposed |
|---|---|---|---|
| bankId (deployed, raw) | own banks as stored; owner redaction is OWNER-DECISION | no | raw id to guest |
| bankId (redacted display id) | not used | own bank only (story 21) | any foreign bank |
| trustDomain | yes | own bank only | foreign trust domains |
| active | yes; inactive kept as `false` | own bank | - |
| counts | OWNER-DECISION (G2) | no | until decided |
| created_at | OWNER-DECISION (G2) | no | until decided |
| tags | OWNER-DECISION (G2) | no | until decided |
| tenant | no | no | always |
| schema | no | no | always |
| db paths | no | no | always |
| foreign bank names | yes (owner entries are all owned) | no (403/404) | guest |
| aliases | no (not deployed) | no (NLM refs unresolved; least privilege) | until owner decides |

Sources: NLM source `3a256449` confirms strict bank isolation, that `bank_id` can encode tenant/user/env, and that tenant schema and `bank_id` are hidden by default; "foreign banks, schema and paths hidden" is part cited, part inference. Uncited policy choices are marked OWNER-DECISION (G2): owner-visible counts/created_at/tags (PRD D9), owner bankId redaction, and the guest display-id derivation (alias or hash, story 21). Deployed evidence: story-registry-tool.md, registry-tool-overlay.md.

- Decision 2026-12-30 (owner-directed parallel delivery): separate independent local/read-only work from production and shared-fixture acceptance. Keep original identifiers, all acceptance criteria, owner gates and active workers. Every lane uses its own worktree and fixture; final integration remains a barrier. 9.44–9.48 are disjoint local reusable contract implementations, not substitutes for blocked runtime acceptance. 9.18/19/21/26 explicitly consume their outputs; 9.46 reuses completed 9.39 exact-key proof without changing it. 9.13/9.35 retain existing blocked plans and consume implementation in their resumption brief; no production mutation or owner-policy change.
