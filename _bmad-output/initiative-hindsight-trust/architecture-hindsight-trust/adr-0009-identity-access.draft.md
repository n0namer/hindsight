# ADR-0009: Identity, Access Control and Trust Domains

STATUS: Proposed · run 20261217-135145-f28f · 2026-12-18 · scope: epic-identity-binding + epic-manager-scope · revises ADR-0008 (one shared bank)

## CONTEXT
- Two layers, no caller identity at either: Manager /mcp admits any holder of the one MANAGER_AUTH_TOKEN (MCPHub OAuth fronts ~10 clients onto the same literal upstream header); Hindsight API :8888 admits any holder of the one HINDSIGHT_API_TENANT_API_KEY (tenant `default`, schema `public`, no TENANT_USERS).
- 13 callers inventoried (15 rows include 2 no-auth pseudo-entries - worker/internal and /health; 11 rows key-for-enforce=Y; caller-inventory.md, verifier PASS 7/7). One shared key per layer means a guest admitted anywhere inherits every bank, including the owner's personal `hermes`.
- Tags are not a wall: the omission bug (empty tags under strict = no filter, C7), client-supplied tags can lie (C2), and untagged legacy is reachable unfiltered (ADR-0008).
- Guard state is not a control to rely on: audit mode ran 2026-12-17 19:50Z with allowed_key_ids=0 and was rolled back per c1-production-migration.md L5 (2026-12-18 readback); an earlier env-name spot check saw guard env names, so the live container state must be read back before any enforce claim. Independently, ApiKeyTenantExtension only ever sets a schema and never a per-key id, so enforce without a key-identity source would deny all (audit `unknown_api_key=missing`).
- Pilot proof (verify/report-c1-pilot.json, PASS 6/6): with two static keys, no-auth/bogus key = 401, each caller lists and sees only its own bank, foreign bank /stats = 404, read-only.

## DECISION
1. A physical Hindsight bank is a trust-domain boundary. Guest/client domains get their own bank; the owner's personal memory stays in `hermes`. Tags never widen a boundary. KM admission follows the same boundary (C6): the KM upstream Hindsight credential is owner-only and guests are never admitted to KM; guest access is per-bank MCP (`/mcp/<bank>/`) or, where a shared knowledge layer is needed, a project-bounded KM instance scoped to that project's bank. Guest isolation is owner-gated to implement.
2. Every caller that holds a credential gets its own key. The server maps key -> identity -> allowed banks; a caller's bank set is server-owned data, not a caller claim. No-auth pseudo-entries (worker/internal context, `/health`) hold no key and stay read-only/internal.
3. Tags are metadata for retrieval, never authorization. No tag value (`project:`, `domain:`, `global`) can grant access to a bank or to another project's facts.
4. Two-layer authorization, provisional until KM has subject identity: KM authenticates the subject and issues a scoped token (project + bank); Hindsight's OperationValidator validates it. KM never trusts caller-declared scope; Hindsight never resolves identity from content. KM today has one shared inbound bearer and no subject identity, and the OperationValidator extension is absent from the production image. Missing pieces: a KM subject source (per-caller Manager tokens, or MCPHub OAuth client->subject mapping) and a token contract - claims carry key id, bank/project audience and TTL; the caller->key->banks registry is server-owned. Provisional, gated by OQ1 (owner: Owner + Hindsight maintainer); until both pieces exist the legacy shared keys stay and no caller receives a scoped token.
5. Unknown or missing caller gets no bank: fail-closed (401/403), never a static default bank. Pilot-proven with 2 static keys (PASS 6/6); this is the target state - production still admits the one shared key.
6. Unfiltered behavior depends on identity, not only on tags: the deliberate global/untagged read is a privilege of named identities - `owner` (personal memory authority) and `operator` (ops/probe identity, read-only) - each holding its own key, not of any authenticated caller. ADR-0008's shared-bank read stays for those identities but becomes identity-gated; ADR-0008 is revised, not deleted.

## CONSEQUENCES
+ Guests and colleagues can be admitted without inheriting the owner's memory; isolation no longer relies on client honesty.
+ Existing callers keep working during migration: the legacy shared key survives until each caller is keyed and verified.
- More keys to rotate and reconcile across Manager env, MCPHub headers, and WDA/VP49 client secrets (13 callers; 11 keyed for enforce).
- Enforce needs more than allowed_key_ids: a fresh guard deploy with a live readback (the last known audit deploy was rolled back), a key-identity source, and a populated allowlist. Enforcing now equals deny-all.
- Migration stages: S0 inventory + audit on real traffic (attribute missing-key requests); S1 key-identity source (StaticKeysTenantExtension or registry validator, c1-static-keys-plan option C) with the legacy key kept; S2 per-caller keys + bank allowlists populated, still audit; S3 enforce + rotate/retire the shared key. Tenant-schema split (option B / S1 migration) is DEFERRED per the owner 2026-12-18 position: physical banks are the trust boundaries, tenant schemas only if a second tenant must share one bank.
- Evidence to preserve per stage: pilot report 6/6, guard audit samples, caller inventory, configuration readback.

## OPEN QUESTIONS
Resolved/deferred since the review: the tenant-schema split is deferred by the owner (revisit only if a second tenant must share one bank), and guest KM admission is decided in D1 with owner-gated implementation; former OQ1/OQ2 are no longer open, and OQ2's access-mechanism half is now D1.

1. Scoped-token format and registry: what Hindsight validates (key id, signed claim with bank+project audience, TTL) and where the caller->key->banks registry lives. **Owner + Hindsight maintainer** decide. Gate: before S2.
2. Cross-bank recall fan-out (C5) per identity: is fan-out permitted, and must the token name `recall_additional_banks` explicitly? **Owner + KM owner** decide. Gate: before S2.
3. Operator probes and the Control-plane UI: keep keys (today marked "no key needed" for enforce) or retire them to read-only tokens? **Owner + ops** decide. Gate: before S3.
4. Key-rotation ownership for each of the 13 callers and the retirement date of the legacy shared key. **Owner + ops (per-caller maintainers)** decide. Gate: before S3.

## Revision notes (2026-12-18)
- decision-4 / adversarial-b (D4 not implementable): D4 names KM subject authentication (per-caller Manager tokens or MCPHub OAuth client->subject mapping), the scoped-token contract (key id, audience, TTL, server-owned registry), and is provisional, gated by OQ1 with a named owner.
- adversarial-c / C6 (guest with KM token bypass): D1 decides KM upstream credential owner-only, guests never admitted to KM, guest access per-bank MCP or a project-bounded KM instance.
- context-claims-vs-evidence (i) (guard deployment contradiction): CONTEXT cites the 2026-12-18 readback (audit rolled back, live state to re-read); CONSEQUENCES says enforce needs a fresh deploy, not only allowed_key_ids.
- context-claims-vs-evidence (ii) (caller count): 13 verified callers (15 rows incl. 2 no-auth pseudo-entries; 11 key-for-enforce=Y) in CONTEXT and CONSEQUENCES.
- open-questions-real-and-owned / adversarial-a: tenant split recorded as deferred per the owner position; every remaining OQ has an owner and a gate.
- decision-2 caveat: D2 scoped to credentialed callers; no-auth pseudo-entries hold no key.
- decision-5 caveat: D5 marked pilot-proven target, production not yet enforcing.
- decision-6 caveat: `operator` defined; ADR-0008 revised-not-deleted wording.
