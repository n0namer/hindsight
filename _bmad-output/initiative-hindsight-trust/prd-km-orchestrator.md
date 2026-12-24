---
title: KM Orchestrator (Bank Routing) PRD
status: draft
created: 2026-12-21
updated: 2026-12-21
owner: Owner
---

# PRD: Knowledge Manager as Orchestrator over Memory

## Problem
New information arrives with no server-side rule for where it lands: production has two fixed banks (`hermes`, `hermes-knowledge`), one shared bearer, and project as a tag; only the owner and Hindsight's per-bank MCP exist; tenant model deferred; single-user now. Historical MEMORY_POLICY ("one bank + tags, never a bank per project") contradicts ADR-0009 (physical bank = trust-domain boundary) once a guest/client must be isolated. Without an orchestrator, callers pick banks ad hoc or silently write global. HKM recall attempt 2026-12-21 timed out at 90s (recorded; no result used).

## Users
- **Owner (current, single-user):** sole credentialed writer/reader; decides new banks, publication, deletes.
- **Future guests (multi-user later):** external/client callers; own trust-domain bank only; never admitted to KM or owner memory.

## Goals / Non-Goals
- Goal: KM decides bank + project tag for every write and read from caller identity and trust domain; creates a bank only when a trust-domain boundary requires it; callers never choose banks; fail closed on ambiguity.
- Non-Goal: per-project physical banks for ordinary owner projects; tenant schemas (deferred); auto-publication/shared-library mechanics (ADR-0010); implementation, code, deploy.

## Bank Selection & Creation Policy — DECISION
- **D1 Policy contradiction resolved:** trust domain governs bank scope, project tag governs retrieval. Owner-owned projects stay as tags inside `hermes` (MEMORY_POLICY stands for them: no bank per project). A new physical bank exists only at a trust-domain boundary (guest/client domain, or the shared library per ADR-0010). ADR-0009 supersedes MEMORY_POLICY only at that boundary.
- **D2 No caller-chosen bank:** the bank is derived server-side from caller identity + server-owned bank registry; any requested bank name is ignored or rejected.
- **D3 Creation rule:** the orchestrator creates a bank only from an owner-confirmed registry entry (trust-domain boundary). Hindsight auto-create-on-first-write is a consequence of that entry, never a trigger; a new project slug never creates a bank — it gets `project:<slug>` in `hermes`.
- **D4 Fan-out read:** owner may read across all allowed banks explicitly (per-fact provenance kept); guests are single-bank.

## Naming Scheme
- Owner personal + owner projects: existing `hermes` (project via `project:<slug>`; missing project writes `project:unscoped`).
- Knowledge/reference: existing `hermes-knowledge`.
- Shared library (read-only circuit): `shared-mem` (records tagged `project:shared` per ADR-0010).
- Guest/client trust domain: `guest-<domain-slug>` — lowercase, server-assigned, immutable, no caller input, registered before use.
- Collision/rename: registry rejects duplicates; rename requires owner approval and a migration record.

## Permissions
- **D5** Owner: may create banks (owner-confirmed registry), write/read all owned banks, unfiltered read, delete. Operator: read-only unfiltered probe identity. Guest: read-only inside own `guest-*` bank via per-bank MCP; no KM admission, no create, no cross-bank read. KM upstream Hindsight credential stays owner-only; unknown/missing caller fails closed 401/403 and never defaults to `hermes`.

## Lifecycle
- **D6** *Empty:* a registered bank with zero documents is flagged in inventory for owner review; never auto-deleted. *Archive:* registry marks inactive → read-only, new writes refused, data retained. *Delete:* owner-only, explicit approval + verified backup/export + registry tombstone; never automatic. Guest banks archive when the trust domain ends.

## Failure Modes
- **D7** *KM down:* fail closed — no silent fallback to `hermes` or a default bank; write returns a retry-safe receipt or refusal. *Unknown project:* never silent global; write tagged `project:unscoped` (or advisor asks/refuses), never auto-creates a bank. *Conflicting signals* (content/tag vs identity/registry, or multi-project): identity + registry win over content and tags; conflict is held for owner review, never auto-routed across projects. *Unknown caller:* 401/403.

## Autopilot Principle (owner clarification 2026-12-21)
Default behavior is AUTOPILOT: KM takes the optimal action using best practices without asking. An explicit owner instruction overrides the autopilot for that request only (audited). Autopilot is bounded by the server-owned registry/policy: it may create a bank only when a policy entry already authorizes that boundary (e.g. a guest domain registered once) - it never changes the policy itself. Every autopilot action is reversible-or-audited and reported in a receipt; low-confidence curation still goes to review (Hindsight bank policy), and destructive actions (delete bank/document, permission change) stay owner-gated.
- **D8 Audit receipt schema is a PRD decision:** fields = who (caller id), what (action+bank), why (autopilot override or policy), when (timestamp), result (receipt id/status), source (request id).
- **D9 Registry exposure:** guests see only their own bank with a redacted display id; owners may see counts/created_at/tags if the decision is accepted; never tenant/schema/paths/foreign names. Owner-visible counts/created_at/tags stays a decision, not a story (G2): it is a field-visibility policy on the read-only `knowledge_registry` tool with no new behavior, and NLM found no cited owner-metadata contract to implement against.

## Acceptance Scenarios
1. **Multi-project isolation:** owner projects A and B in `hermes`; A-scoped recall returns only A facts (zero B/untagged), and reverse.
2. **Guest denial:** unknown/guest caller to KM or `hermes` gets 401/403, never lands in `hermes`; a guest sees only its `guest-<domain-slug>` bank.
3. **Owner fan-out read:** owner identity recalls from `hermes` + `shared-mem` (+ owned guest banks if allowed) with per-fact source provenance; guest fan-out denied.
4. **No caller-chosen bank:** a call naming a foreign or nonexistent bank is rejected/overridden by the server-side registry; no bank is created for a new project slug.
5. **Trust-domain creation:** an owner-confirmed guest registry entry creates `guest-<slug>` on first approved write; an ordinary new project creates only a tag.

## Open Questions
- OQ1 Tenant schemas: deferred by owner; revisit only when several tenants must share one bank. **Owner**
- OQ2 Fan-out permission + scoped-token contract/naming (`recall_additional_banks`). **Owner + KM owner** (ADR-0009 OQ1/OQ2; gate before S2)
- OQ3 Custom project-bounded KM instance for a guest project (vs per-bank MCP only). **Owner + KM owner**
- OQ4 Shared-library consumer grant: per-bank MCP or library-scoped KM token. **Owner + KM owner** (ADR-0010 OQ4)
- OQ5 Canonical tag vocabulary (`project:stargrad|neouniver|shared|unscoped`, `scope`). **Owner + HKM maintainer** (ADR-0010 OQ5)
- OQ6 Archive retention period and guest-bank deletion window. **Owner + ops**
