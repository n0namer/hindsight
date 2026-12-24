# ADR-0010: Cross-Project Knowledge Reuse and Publication

- **Status:** Proposed
- **Date:** 2026-12-18
- **Scope:** initiative-hindsight-trust; binds HKM ADR-0004, conflict-register C5/C6, ADR-untagged-policy; **revises ADR-0008** (project-scoped read and filter semantics for shared-library reads) and is bounded by ADR-0009 (identity, access control, trust domains). ADR-0008 is revised, not superseded.

## Context

Knowledge earned in one project (decisions, discoveries, lessons) can improve work in another - for the owner, colleagues, or clients. Reuse must not mix access rights, context, or provenance: a fact valid in project A is not automatically readable, attributable, or publishable in project B. Hindsight already runs trust domains as separate banks (personal `hermes`, project banks, guests via per-bank MCP); tags are a retrieval filter, not a boundary (C2); `reflect` is single-bank (C5); the Knowledge Manager holds a powerful tenant key and stays owner-only (C6). ADR-untagged-policy is accepted (verifier PASS 8/8): every new memory carries `project:<slug>` or an explicit global marker, and project-scoped search is `all_strict` on `[project(,domain)]`. ADR-0009 makes a bank a trust-domain boundary and gates unfiltered reads to named owner/operator identities. Publication is therefore a governed COPY with its own gate, not a shared pointer into the source bank.

## Decision

**Precedence rule.** Where (a) and (f) could be read together, (f) wins: there is no write outside the publication path, and auto-publication is a narrowing inside that path, never an exception to it. Any auto-publication must first pass (g), then the owner-signed category list, then (h). Client-derived content is never auto-published. Reads of published records follow (i).

**a) Publication gate.** RECOMMENDED: owner-confirmed first. A candidate is shown with source bank, excerpt, sanitized text, and destination; nothing is copied before an explicit yes. Automatic publication is allowed only when ALL of the following hold: (g) passes (eligible source bank), the record's category is on the owner-signed allowlist (OQ1), and (h) returns `approve`. "Generic engineering lessons" is an illustration, not a normative category. If a classifier calls client-derived content generic, the copy is still held.

**b) Sanitization.** REQUIRED: every publication is checked for client data, personal data, credentials, and project-specific context. Following ADR-0004, the model proposes the classification and deterministic policy validates it; uncertain cases are held, not published. The deterministic policy is the (h) contract, not the model's judgment.

**c) Provenance.** REQUIRED: the published record keeps `source_bank`, `source_document_id`, `source_project`, publication date, sanitizer decision and findings, approver, and the gate evidence for any auto-publication (bank check, category, check versions). Provenance is metadata for audit and revocation; reads never dereference back into the source bank. **Revocation is decided here:** the owner, or the owner of the source bank, revokes by writing a tombstone keyed to the provenance record; consumers see the tombstone and the record stops being served. How a changed source is updated is OQ2.

**d) Shared library circuit.** RECOMMENDED: a separate permissioned circuit (`shared-mem` / shared knowledge bank) with its own allowlist. Consumers are read-only; writes happen only through the publication path. Access is per-bank MCP or a library-scoped KM instance - never the owner's KM key (C6).

**e) Synthesis.** RECOMMENDED: `reflect` stays single-bank (C5). Cross-bank synthesis is local fan-out: the caller recalls from allowed banks (including the shared library per (i)), then composes in its own context keeping per-fact provenance. No server-side cross-bank reflect until Hindsight supports it.

**f) No implicit writes.** REQUIRED: no record is written into the shared library outside the publication path; the shared library is never a curation fallback destination. Auto-publication (a) is a mode of that path and is subordinate to (f), (g), and (h). A record without `project:<slug>` or explicit `scope:global` cannot be published (extends ADR-untagged-policy #2).

**g) Bank-eligibility gate (REQUIRED, deterministic).** Auto-publication is impossible for records whose source bank is a guest/client trust domain; only owner-owned project banks are eligible. The check reads bank identity from server-owned configuration (ADR-0009), never from content or a model classification, and runs before the category check. The category allowlist is signed in writing by the owner and versioned with the library configuration. From a guest/client bank, every copy is owner-confirmed under (a).

**h) Sanitizer contract (REQUIRED).**
- Inputs: source text plus metadata (`source_bank`, `source_project`, `source_document_id`, category).
- Outputs: sanitized text, a findings list (check, match span, severity, verdict), and one decision: `approve` or `hold`.
- Deterministic checks (all run; any blocking-severity finding = hold): credential/secret patterns (API keys, tokens, passwords, private-key blocks); PII detectors (emails, phone numbers, person names, addresses, account IDs); client-name deny-list (owner-maintained); project-context scrub (internal hosts/URLs, filesystem paths, database/schema names, ticket identifiers).
- Model role: advisory only - it may propose extra redactions and classify context, but it cannot approve; its output is recorded as advice.
- Failure mode: any check that errors, times out, or cannot load its deny-list produces `hold`. There is no fail-open path.
- Hold queue: held records wait in an owner-visible queue; release is an explicit owner action recorded with the approver identity, and a released record is re-run through all checks first.
- Evidence: findings list, check versions, and decision are stored in the provenance record (c).

**i) Library read semantics (REQUIRED).** A shared record's project tag is `project:shared`; its source project is provenance metadata (`source_project` in (c)), never a retrieval tag on the shared copy. Consumer reads use `tags_match: any_strict` over `[project:<consumer>, project:shared]` on a read-only allowlist, so a project-scoped consumer sees its own project facts plus shared facts and nothing else. Unfiltered reads of the library remain an owner/operator privilege (ADR-0009 §6), never a guest default. A query never relies on an empty tag set (C7: empty tags under strict = no filter); the shared tag is always sent explicitly. If per-bank MCP is the chosen transport (OQ4), the library bank may be read directly under its own key, with the same any_strict rule inside that bank.

## Alternatives considered

1. One shared bank filtered by tags - rejected: tags are not a security boundary (C2).
2. Shared library writable by all agents - rejected: mixes rights and provenance.
3. Server-side cross-bank reflect - unavailable in deployed Hindsight (C5).
4. Publish everything "useful" automatically - rejected: no owner gate, high leak risk.
5. Auto-publication gated by content classification only - rejected: the classifier is fallible while the source bank is known deterministically (g).

## Consequences

+ Reuse improves work quality without weakening isolation; each bank keeps its trust domain.
+ Provenance keeps every reused fact attributable, auditable, and revocable (tombstone in (c)).
+ A read-only shared circuit limits the blast radius of a bad publication.
+ The source-bank gate (g) makes client-data auto-publication structurally impossible, not merely policy-forbidden.
- Owner review is a bottleneck until trusted categories are defined and signed.
- Sanitization can miss a leak; deterministic checks reduce but do not eliminate that risk, which is why holds fail closed.
- Local synthesis repeats context per caller (cost) but adds no second memory dispatcher.
- Shared copies can go stale against their source; no auto-sync by design (OQ2).

## Open questions

Each OQ has an owner and a decision gate; none blocks the owner-confirmed path.

1. Which categories are safe for auto-publication? **Owner** signs the allowlist in writing. Gate: before the first auto-publication is enabled.
2. When a source record changes, is its shared copy revoked and republished, or left stale with a pointer? **Owner** decides (revocation itself is decided in (c)). Gate: before auto-publication is enabled.
3. One shared circuit for all colleagues, or one library per trust domain? **Owner** decides; the access-mechanism half overlaps ADR-0009 OQ2 (per-bank MCP vs separate KM instance) and is resolved there. Gate: before the `shared-mem` pilot.
4. Is a consumer grant a per-user KM token or a per-bank MCP endpoint, and how does it compose with the OperationValidator allowlist? **Owner + KM owner** decide; overlaps ADR-0009 OQ2/OQ3. Gate: before the first consumer is admitted.
5. Do the existing HKM `project:stargrad|neouniver|shared` tags and `scope` field become the canonical vocabulary for shared records? **Owner + HKM maintainer** decide. Gate: before the first record is written (schema freeze).

## Revision notes (2026-12-18)

- adversarial-a (a/f contradiction; fallible content gate): (a) now requires g) bank-eligibility gate + the owner-signed category list + h) approve; an explicit precedence rule states (f) wins; client-derived content never auto-publishes. (f) reworded to "no writes outside the publication path".
- adversarial-b (sanitizer undefined): added h) sanitizer contract - inputs/outputs, four deterministic checks, model advisory only, fail-closed hold, owner release queue, evidence in provenance.
- adversarial-c (read semantics under strict filtering): added i) library read semantics - explicit `project:shared` tag, any_strict over `[project:<consumer>, project:shared]`, owner/operator-only unfiltered reads, no empty-tag reliance (C7); Scope now declares ADR-0010 revises ADR-0008.
- open-questions-real-and-owned: every OQ now has an owner and a gate; OQ3/OQ4 cross-link ADR-0009 OQ2/OQ3.
- cross-check-c caveat (revocable vs OQ2): revocation is now a decision in (c) (tombstone); OQ2 is only the update-propagation policy.
- cross-check-a caveat (allowlist must be owner-signed): stated in (a) and (g).
