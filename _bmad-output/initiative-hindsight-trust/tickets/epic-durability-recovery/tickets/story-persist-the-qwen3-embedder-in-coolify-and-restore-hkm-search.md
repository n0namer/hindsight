---
id: 12
type: story
title: "Persist the Qwen3 embedder in Coolify and restore HKM search"
parent: epic-durability-recovery
covers: [R1, R2]
after: [1, 11, 13, 14, 16, 17]
refined: true
hitl: false
risk: high
---

# Persist the Qwen3 embedder in Coolify and restore HKM search

## Description

After 3.11 technical QA, 3.13 stored-vector canary compatibility, 3.14 actual SDK wire proof, 3.16 startup and recovery preflight proof, 3.17 no-TenantExtension baseline batch proof, and 3.1 current-image marker verification all pass, pin the API image verified by 3.14 and sidecar from 3.11 by digest in Hindsight Coolify Compose, apply only the proven embedding configuration, and restore bounded Knowledge Manager search. This is the production cutover for Hermes VPS `main/t_8bfd5455`.

## Requirements

1. **Cutover gate and rollback** (R1)
   **Given** tracked 3.11 technical QA, 3.13 stored-vector canary PASS, 3.14 isolated SDK and QA API wire PASS, and 3.1 readiness-marker PASS receipts
   **When** Codex captures the live Coolify raw Compose and API embedding settings before edits
   **Then** it stores a protected backup with checksum, exact restore command and a read-back comparison; without these it makes no production change.

2. **Persistent local endpoint** (R1)
   **Given** the sidecar digest from 3.11 and tested API image/config digest from 3.14, with 3.1 readiness/retry markers carried forward
   **When** Codex changes and redeploys the Hindsight Coolify application
   **Then** the saved raw Compose declares both images by digest, applies the proven model/mode/prefix contract from 3.14, points embeddings to the local endpoint, and the running containers match the saved control-plane configuration after a second redeploy.

3. **Search and readiness** (R1, R2)
   **Given** a preselected existing bank, known memory id and query, recorded before switching without writing a memory
   **When** Knowledge Manager inventory and project search run with bounded timeout and attempts
   **Then** inventory succeeds, search returns the known result without `EmbeddingsUnavailableError` or HTTP 500, `/health/live` is 200, `/health/ready` is 200, and a direct embedding probe returns finite 1024d vectors.

4. **Provider isolation and recovery** (R1)
   **Given** Gonka DeepSeek primary with GLM 5.3 fallback and the existing reranker
   **When** the cutover is observed
   **Then** those settings and stored vectors are unchanged, and API embedding configuration and request evidence show no new PlusVibe embedding traffic. If any gate fails, the worker executes the saved rollback and records the restored Compose checksum and post-rollback health/search results.

5. **Tracked cutover receipt** (R1, R2)
   **Given** the cutover or a stopped/rolled-back attempt
   **When** Codex reports 3.12 to the Loop
   **Then** it creates and stages `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.12-hkm-cutover.json` outside the story plan, containing 3.1/3.11/3.13/3.14 gate receipt IDs, backup SHA-256 and protected restore pointer, API and sidecar digests, readiness/retry marker carryover, Compose validation/read-back exit codes, two redeploy observations, bounded health/HKM search codes and hashed cases, PlusVibe embedding traffic evidence, rollback result if used, and limits. No private memory text, secrets or raw Compose appears in the repo.

Verify: Record the Coolify read-back, `docker compose config` or equivalent validation, both running image digests, two redeploy checks, health probes and three bounded HKM inventory/search attempts in the staged repo receipt; `git status --short -- _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.12-hkm-cutover.json` must show an added/modified path. Keep the executable rollback command and raw backup only in protected VPS storage, referenced by an opaque pointer and checksum in the repo. Any failed gate is FAIL with rollback evidence, not a success claim.

## Boundaries

- Must not change: LLM routing, Gonka DeepSeek/GLM fallback, reranker, database vectors or bank content; no retain/re-embed operation in this story.
- write_scope: Hindsight Coolify raw Compose, API embedding settings, and the redacted repo cutover receipt named above only; read_scope: 3.1, 3.11, 3.13 and 3.14 receipts, current Hindsight deployment, HKM inventory/search.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md
- prerequisite — story-prove-startup-and-backend-recovery-embedding-preflights.md; accepted `../receipts/3.16-embedding-preflights-v2-verifier-addendum.json` (`PASS_A_SCOPED_LOCAL`) proves only the tested local startup/recovery configurations. No-extension baseline batch remains 3.17; production image lineage 3.1 and stored-vector compatibility 3.13 remain separate gates, with no production PASS inferred.
- prerequisite — story-prove-baseline-batch-without-tenant-extension.md; accepted `../receipts/3.17-baseline-batch.json` required for a no-TenantExtension cutover

## Notes

- Source: Hermes VPS `main/t_ee6684ac` and migration `main/t_8bfd5455`; live API container at diagnosis was `api-iimetojv5mvhtoffvtuqirrr`. Confirm the current container and Coolify app at execution time.
- Open question: Which existing bank, memory id and query provide a safe known-result search without adding content? Select and record them before cutover; if none can be verified, stop.
- Risk: high because an unpersisted Compose edit can revert on redeploy. Additional check: independently read back the saved Coolify Compose and running image digest after the second redeploy.
