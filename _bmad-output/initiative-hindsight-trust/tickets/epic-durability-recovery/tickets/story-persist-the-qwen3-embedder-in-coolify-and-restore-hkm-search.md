---
id: 12
type: story
title: "Persist the Qwen3 embedder in Coolify and restore HKM search"
parent: epic-durability-recovery
covers: [R1, R2]
after: [1, 11]
refined: true
hitl: false
risk: high
---

# Persist the Qwen3 embedder in Coolify and restore HKM search

## Description

After 3.11 proves query and passage parity and 3.1 proves the deployed readiness image, persist the pinned local Qwen3 sidecar in the Hindsight Coolify Compose, switch only API embeddings to it, and restore bounded Knowledge Manager project search. This is the production cutover for Hermes VPS `main/t_8bfd5455`.

## Requirements

1. **Cutover gate and rollback** (R1)
   **Given** accepted 3.11 PASS evidence and 3.1 production readiness evidence
   **When** Codex captures the live Coolify raw Compose and API embedding settings before edits
   **Then** it stores a protected backup with checksum, exact restore command and a read-back comparison; without these it makes no production change.

2. **Persistent local endpoint** (R1)
   **Given** the pinned image digest from 3.11
   **When** Codex changes and redeploys the Hindsight Coolify application
   **Then** the saved raw Compose declares the sidecar by digest, the API points embeddings to its local endpoint, and the running container matches the saved control-plane configuration after a second redeploy.

3. **Search and readiness** (R1, R2)
   **Given** a preselected existing bank, known memory id and query, recorded before switching without writing a memory
   **When** Knowledge Manager inventory and project search run with bounded timeout and attempts
   **Then** inventory succeeds, search returns the known result without `EmbeddingsUnavailableError` or HTTP 500, `/health/live` is 200, `/health/ready` is 200, and a direct embedding probe returns finite 1024d vectors.

4. **Provider isolation and recovery** (R1)
   **Given** Gonka DeepSeek primary with GLM 5.3 fallback and the existing reranker
   **When** the cutover is observed
   **Then** those settings and stored vectors are unchanged, and API embedding configuration and request evidence show no new PlusVibe embedding traffic. If any gate fails, the worker executes the saved rollback and records the restored Compose checksum and post-rollback health/search results.

Verify: Record the exact Coolify read-back, `docker compose config` or equivalent validation, running image digest, two redeploy checks, health probes and three HKM inventory/search attempts (each with a fixed timeout), with status codes and known memory id. The report must include pre/post redacted config diff, backup SHA-256, rollback command, and zero new PlusVibe embedding requests. Any failed gate is FAIL with rollback evidence, not a success claim.

## Boundaries

- Must not change: LLM routing, Gonka DeepSeek/GLM fallback, reranker, database vectors or bank content; no retain/re-embed operation in this story.
- write_scope: Hindsight Coolify raw Compose and API embedding settings only; read_scope: 3.11 and 3.1 evidence, current Hindsight deployment, HKM inventory/search.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md

## Notes

- Source: Hermes VPS `main/t_ee6684ac` and migration `main/t_8bfd5455`; live API container at diagnosis was `api-iimetojv5mvhtoffvtuqirrr`. Confirm the current container and Coolify app at execution time.
- Open question: Which existing bank, memory id and query provide a safe known-result search without adding content? Select and record them before cutover; if none can be verified, stop.
- Risk: high because an unpersisted Compose edit can revert on redeploy. Additional check: independently read back the saved Coolify Compose and running image digest after the second redeploy.
