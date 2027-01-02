---
tracker_id: ""
id: 9
type: epic
title: "KM orchestrator (bank routing, registry, autopilot)"
parent: initiative-hindsight-trust
covers: [R1, R2, R3, R4, R7]
sources: ["_bmad-output/initiative-hindsight-trust/prd-km-orchestrator.md", "_bmad-output/initiative-hindsight-trust/user-bank-policy-20270102.md"]
companions: []
after: []
assignee: ""
refined: true
hitl: false
risk: high
---

# KM orchestrator (bank routing, registry, autopilot)

## Description

Knowledge Manager routes knowledge using authenticated caller identity, approved policy and a bank registry, while discovering existing banks across allowed Hindsight instances. The owner direction dated 2027-01-02 replaces the historical absolute ban on project banks with adaptive organization; old data and completed historical evidence remain intact. Destructive actions, writes and permissions retain their existing gates.

## Outcome

An agent can understand its permitted instances and banks, receive evidence-grounded organizational guidance and query permitted banks with provenance. The curator may propose a project or area bank when appropriate; discovery alone grants no permission and existing data is not silently migrated.

## Requirements

- R1 (parent R4): server-side identity, registry and policy authorize every read and write destination; an authenticated caller may select among banks permitted for a read, while foreign or unknown selections are refused and naming a bank never creates it. Check: an allowed explicit read succeeds with provenance, foreign and nonexistent selections fail closed, and no bank or write is created by a read.
- R2 (parent R4): project-scoped operations remain isolated while HKM can propose an appropriate existing or newly authorized project/area bank instead of mandating tags inside `hermes`; unknown project never silently becomes global. Check: A/B searches remain isolated in both directions, a separate authorized project bank can be selected, and a new slug alone causes no unapproved write.
- R3 (parent R2): identity admission - an unknown or missing caller is refused 401/403 and never defaults to `hermes`; owner, operator and guest resolve to server-owned bank sets (owner: all owned banks, unfiltered read; operator: read-only unfiltered probe; guest: own `guest-*` bank only via per-bank MCP, no KM admission); the KM upstream Hindsight credential stays owner-only. Check: negative matrix no-key 401, bogus 401, guest to a foreign bank 403/404, guest to KM refused.
- R4 (parent R2): inventory may discover existing unregistered banks without granting permissions; the server-owned registry and policy authorize routing and creation. Bank identity is qualified by instance and bank kind; duplicates within that identity and unapproved renames are refused. Check: a legacy discovered bank is listed as unverified, denied for unauthorized routing, and becomes available only after an authorized registry decision.
- R5 (parent R1): an owner-confirmed guest-domain entry continues to authorize its guest bank; project and area banks may also be authorized by policy. Discovery or a project slug alone never creates a bank or triggers a write. Check: an approved guest bank and an approved project bank are separately routable; unapproved creation is refused.
- R6 (parent R1): fan-out read - the owner may read across all allowed banks explicitly with per-fact provenance preserved; guests are single-bank and a guest fan-out is denied. Check: owner recall over `hermes` + `shared-mem` returns facts each tagged with their source bank, and the same call as guest is refused.
- R7 (parent R3): autopilot - default behavior is the optimal action without asking; an explicit owner instruction overrides it for that request only and the override is audited; autopilot is bounded by the registry/policy and never edits policy; every action is reversible-or-audited and reported in a receipt; destructive actions (delete bank/document, permission change) stay owner-gated. Check: an override appears in the audit trail with its request scope, and an autopilot attempt to create an unregistered bank is refused.
- R8 (parent R7): lifecycle - a registered bank with zero documents is flagged in inventory for owner review and never auto-deleted; archive marks it inactive (read-only, new writes refused, data retained); delete is owner-only with explicit approval, a verified backup/export and a registry tombstone; a guest bank archives when its trust domain ends. Check: an archived bank refuses writes and keeps its data, and a delete without a verified backup is refused.
- R9 (parent R3): failure modes fail closed - KM down returns a retry-safe receipt or refusal and never falls back to `hermes`; an unknown project never goes global; conflicting signals (content/tag vs identity/registry, or multi-project) are resolved by identity+registry and held for owner review, never auto-routed across projects; an unknown caller is 401/403. Check: a fault-injected KM outage produces no write to `hermes`, and a conflict is held, not routed.
- R10 (parent R1, R2, R4): a recorded E2E suite proves adaptive project/area organization, continued legacy access, project isolation, guest denial, permitted fan-out with provenance and fail-closed creation. Check: each scenario records IDs, SHA and positive/negative outcomes; old tag-only evidence remains historical rather than proof of this revised suite.

- R11 (parent R2, R4): each permitted Hindsight instance has an independent identity and bank catalog; first discovery and later refresh are idempotent and do not conflate equal bank IDs across instances. Check: two isolated endpoints with the same bank ID remain distinct after repeat discovery and an unknown instance fails closed.
- R12 (parent R2, R4, R7): catalog entries distinguish discovered facts, inferred classifications, project/area, purpose, freshness and approved access, without making discovery an authorization grant. Check: stale or inaccessible inventory cannot expand access and legacy entries remain available within existing permissions.
- R13 (parent R1, R4): the curator uses documented practices and context to suggest organization and find analogies across explicitly permitted banks with per-result instance/bank provenance; naming prefixes alone are not authorization. Check: mixed development/marketing examples receive grounded suggestions, authorized analogies identify their sources, and a foreign bank is excluded.

## Done when

- [ ] Existing and newly authorized project/area banks can be routed without silent global fallback, and prior data remains accessible under its original permissions.
- [ ] Two allowed Hindsight instances with equal bank IDs remain isolated and repeat discovery creates no duplicate catalog records; unavailable or unauthorized instances fail closed.
- [ ] The curator proposes grounded organization, asks for missing material context and searches permitted banks with per-result provenance; project and guest isolation pass in both directions.
- [ ] Owner-approved guest creation, archive, verified export/delete and refusal of unauthorized actions retain their prior controls.
- [ ] The revised end-to-end scenarios record IDs, SHAs, receipts and negative checks; no historical tag-only test is misrepresented as proof of the new policy.

## Boundaries

- Out: tenant schemas (deferred, PRD OQ1); shared-library publication mechanics (ADR-0010); production E2E with fault injection (initiative R6 stays with epic-e2e-acceptance - the E2E here proves only the orchestrator's five acceptance scenarios); Hindsight recall-engine internals.
- Must not: change bank content without owner approval; create a bank outside an owner-confirmed registry entry; auto-delete or auto-archive data.
- Touch point: Hindsight API (production `api-iimetojv5mvhtoffvtuqirrr`) - guard/enforce; owner: epic-identity-binding.
- Touch point: Knowledge Manager (production) - strict scope; owner: epic-manager-scope.
- Touch point: Coolify (service `hindsight`) - compose pin; owner: epic-manager-scope.

## References

- parent — _bmad-output/initiative-hindsight-trust/initiative-hindsight-trust.md, Requirements R1, R2, R3, R4, R7
- historical prd — _bmad-output/initiative-hindsight-trust/prd-km-orchestrator.md (D1/D3 absolute project-bank prohibition superseded by owner direction; other controls retained)
- owner direction — _bmad-output/initiative-hindsight-trust/user-bank-policy-20270102.md
- local candidate — C:/Users/USER/Documents/DEV/hindsight-knowledge-manager-worktrees/codex-advisor-7-local at 88fde34e957e4026910c9b98ce482698789ad154; preserve this owner and use independently owned candidate worktrees for implementation. Follow that repository AGENTS.md and hindsight-knowledge-manager skill.
- adr — _bmad-output/initiative-hindsight-trust/architecture-hindsight-trust/adr-0009-identity-access.draft.md (trust-domain banks, caller identity, guest admission)
- adr — _bmad-output/initiative-hindsight-trust/architecture-hindsight-trust/adr-0010-cross-project-reuse.draft.md (shared library circuit, publication)

## Notes

- Decision: 2027-01-02 owner direction replaces the old absolute prohibition of owner project/area banks; retain server authorization, existing write/lifecycle gates, legacy data and historic evidence. Architecture companions and ADRs remain historical and are not silently edited or ratified.
- Source conflict: historical PRD D1/D3 and ADR-0008 require tag-only owner projects; revised R1/R2/R4/R5/R10 and new R11–R13 require adaptive banks, multi-instance discovery and catalog. Architect review and an updated architecture decision are needed before implementation acceptance.
- Replan impact: R1 affects 9.1, 9.3 and 9.30; R2 affects 9.4, 9.29, 9.33, 9.34 and 9.43; R4 affects 9.1, 9.2, 9.20–9.24, 9.32, 9.33, 9.35, 9.45 and 9.48; R5 affects 9.6; R10 affects 9.12 and 9.40–9.43. Completed stories stay historical; unstarted dependants require re-slicing, and active/blocked plans and owners remain untouched. In particular 9.12 still has a blocked legacy tag-only production plan and must not be resumed as acceptance for the revised policy. Existing 9.47/9.48 remain active; 9.48 requires integration review against revised R4, without changing its active plan. Stories 9.49–9.51 are separately scoped components; before dispatch verify the BMAD ticket-store/code-root routing and independently owned HKM worktrees, then 9.52 integrates and 9.53 proves the local end-to-end behavior.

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
