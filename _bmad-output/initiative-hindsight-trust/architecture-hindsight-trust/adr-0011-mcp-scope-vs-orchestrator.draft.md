# ADR-0011: MCP Client Scope vs Orchestrator Authority

- **Status:** Proposed
- **Date:** 2026-12-22 · run 20261217-135145-f28f
- **Scope:** initiative-hindsight-trust; bounded by ADR-0009 (bank = trust-domain boundary, tags never authorization); realizes prd-km-orchestrator.md D1-D5. Does not revise ADR-0009.

## Context

- A per-bank MCP endpoint `/mcp/<bank>/` (single-bank mode) scopes ONE client connection: the bank is implicit in the URL and tools take no `bank_id`. `/mcp/` (multi-bank) exposes an explicit `bank_id` parameter. Scope = what one connection can reach.
- The Knowledge Manager is a separate service with its own credentials and policy: it decides memory/reference/both/skip, can write BOTH banks (`hermes` + `hermes-knowledge`), filters by project on read, and the owner may read several banks (fan-out) while guests are single-bank.
- Physical banks are trust-domain boundaries; tags are metadata, not authorization (ADR-0009 §1/§3).
- Bank creation happens only at a registered trust-domain boundary (PRD D3/D2); Hindsight auto-create-on-first-write is a consequence, never a trigger.
- Observed failure mode: a missing MCP tool or a single-bank connection was read as "capability missing", and the pressure was to widen a client's MCP scope so a test would pass.

## Decision

- **D1 Client scope is a property of the connection, not of authority.** `/mcp/<bank>/` reaches one bank with no `bank_id`; `/mcp/` reaches banks named by explicit `bank_id`. Neither endpoint grants a bank - identity and the server-owned bank set do (ADR-0009 D2). **Who may use which endpoint:** the owner may use both; a guest may use only `/mcp/<its own bank>/`; `/mcp/` (multi-bank) is owner-only.
- **D2 KM is the orchestrator for routed memory.** It is a separate service with its own credentials and policy: it classifies memory/reference/both/skip, may write `hermes` and `hermes-knowledge`, and filters by project on read. Callers never pick the bank (PRD D2). **Write authority is subject-scoped:** the owner's identity may write its banks through KM; unknown callers are refused. **Guests are NOT admitted to KM** (ADR-0009 D1, PRD D5) - they reach only their own bank through `/mcp/<their bank>/` read-only. KM's upstream Hindsight credential is owner-only and never delegated.
- **D3 Bank set per identity is server-owned.** Owner reads fan out across allowed banks with per-fact provenance; guests are single-bank and reach it only through `/mcp/<their bank>/` (PRD D4, ADR-0009 D2).
- **D4 Creation only at a trust-domain boundary.** A bank exists only from an owner-confirmed registry entry (PRD D2/D3); auto-create-on-first-write is a consequence of that entry, never its trigger.
- **D5 Tags never widen a boundary.** `project:`, `domain:`, `scope:global` are retrieval metadata, never authorization (ADR-0009 D3).
- **D6 Test-path rule.** A missing MCP tool or a single-bank client connection blocks only that TEST PATH (edge), not the capability. **The Sentinel decides per case; the default is to move the check to the server-side API inside the container.** Exposing a tool on a client endpoint requires an explicit story with its own AC. It is never silently skipped, and a client's MCP scope is never widened to make a test pass.

## Consequences

+ Client reach and orchestrator authority stay separable: a narrow MCP connection no longer masquerades as a missing capability, and tests stop driving scope changes.
+ Guests remain single-bank and owner fan-out stays explicit, so isolation does not depend on client honesty.
- Tests that need another bank require container-side API access or an exposed tool - more setup per test, recorded as the path's limit.
- Multi-bank `/mcp/` stays an owner/operator surface; admitting a guest there would be a boundary violation, not a config tweak.

## Acceptance

1. A test needing a bank outside the client's connection either runs against the server-side API inside the container or records the blocked TEST PATH with its reason; no config change widens the client's MCP scope.
2. KM writes land in `hermes` and `hermes-knowledge` with a project tag; project-scoped reads return only the caller's project; owner fan-out keeps per-fact provenance and guest fan-out is denied.
3. A new project slug produces only `project:<slug>` (or `project:unscoped`); the only bank-creating event observed is a registered trust-domain entry (PRD D3).
