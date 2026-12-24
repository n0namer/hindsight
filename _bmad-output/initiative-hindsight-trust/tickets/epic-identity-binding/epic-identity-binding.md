---
tracker_id: ""
id: 2
type: epic
title: "Caller identity binding"
parent: initiative-hindsight-trust
covers: [R2]
sources: []
companions: []
after: []
refined: true
hitl: false
risk: high
---
# Caller identity binding
## Outcome
For the Hermes memory owner: an unknown or missing caller key is rejected (401/403), never served from the static hermes bank; every known key is bound to exactly the banks it may use; the production migration runs in one owner-approved window with rollback.
## Requirements
- R1 (parent R2): every credentialed caller holds its own issued key, mapped server-side to exactly its allowed banks via an allowed_key_ids allowlist; no-auth callers stay read-only/internal.
- R2 (parent R2): an unknown or missing caller key is rejected fail-closed (401/403), never served from the static hermes bank; negative coverage passes every change: no-key 401, bogus key 401, non-allowlisted key 403 under enforce, foreign-bank read 404.
- R3 (parent R2): guard runs audit on real traffic, flips to enforce only after a live readback attributes every request; production migration is staged (audit → key identity → per-caller allowlist → enforce) in one owner-approved window, each stage with a rehearsed, verified rollback.
## Done when
- [ ] R1–R3 met: per-caller key→bank binding proven (pilot C1 PASS 6/6) with negative 401/403/404 coverage; staged enforce migration executed in the owner-approved window with rollback verified.
## Notes
- Decision: 2026-12-18 physical bank per guest trust-domain is the isolation boundary; tenant-schema split deferred until a second tenant must share one bank (ADR-0009 D1, owner-delegated).
- Decision: 2026-12-18 tags are metadata, never authorization; per-caller keys + server-owned allowlist are the boundary; legacy shared key survives until each caller is keyed, verified and enforce is owner-approved.
## Boundaries
- Manager strict matching and the Coolify compose pin belong to epic-manager-scope; operational rollback rehearsal belongs to epic-ops-observability; must not change bank content without owner approval.
## References
- parent — _bmad-output/initiative-hindsight-trust/initiative-hindsight-trust.md, R2; plan — artifacts/c1-production-migration.md, key-issuance-plan.md, caller-inventory.md; evidence — artifacts/c1-pilot-failclosed.md, verify/report-c1-pilot.json; adr — architecture-hindsight-trust/adr-0009-identity-access.draft.md (PASS 9/9)

- Decision 2026-12-24: sliced into preparatory stories (no production change) + owner-gated enforce window. The pilot C1 PASS 6/6 is already evidenced; production remains parked by owner (solo mode). Tracer = story 1 (reproducible pilot fail-closed harness + recorded artifact). DRAFT, awaiting approval.
