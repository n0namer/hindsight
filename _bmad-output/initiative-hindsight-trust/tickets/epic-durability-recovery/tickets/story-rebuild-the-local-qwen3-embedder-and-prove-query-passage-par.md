---
id: 11
type: story
title: "Rebuild the local Qwen3 embedder and prove query/passage parity in QA"
parent: epic-durability-recovery
covers: [R1]
after: []
refined: true
hitl: false
risk: high
---

# Rebuild the local Qwen3 embedder and prove query/passage parity in QA

## Description

Make the existing VPS Qwen3-Embedding-0.6B INT8 ONNX POC reproducible and prove separate query and passage parity before any production change. This is the build and QA gate for 3.12. The 2026-12-25 aggregate cosine smoke (0.99946) is evidence of a past experiment, not a parity baseline.

## Requirements

1. **Reproducible image** (R1)
   **Given** the POC at `/opt/data/hindsight-embedder-poc/service` and its existing model cache
   **When** Codex records the source revision, exact model cache path and model artifact checksums, locks the build dependencies, and builds from that state
   **Then** a clean rebuild has a pinned image digest and starts without an unpinned model or dependency download.

2. **Independent query and passage parity** (R1)
   **Given** a reference independent of the candidate image for both embedding modes, recovered from an archived prior build/vectors or a separately pinned reference implementation, with the original input text, model revision, preprocessing method, vector or reproducible vector digest, and a tolerance chosen before the comparison
   **When** the QA script embeds those exact inputs with the rebuilt image
   **Then** separate query and passage comparisons pass, every vector is finite and 1024-dimensional, and the script records per-case measurements and a machine-readable PASS result.

3. **No fabricated baseline** (R1)
   **Given** the earlier aggregate cosine value but no matching reference inputs or vectors
   **When** the worker cannot recover an independent baseline or a comparison fails
   **Then** the QA result is BLOCKED or FAIL with the missing evidence named, and 3.12 is not started.

4. **QA isolation** (R1)
   **Given** the current live API uses the PlusVibe embeddings endpoint
   **When** 3.11 builds and tests the sidecar
   **Then** production Coolify Compose, API embedding settings, database vectors, bank content and live traffic are unchanged.

Verify: From a clean checkout of the recorded POC revision, run the committed lockfile build and its documented parity command twice; both runs must return PASS with identical input hashes, 1024d and per-mode tolerance evidence. The worker must publish the exact commands, exit codes, image digest and redacted QA artifact paths. A missing baseline yields BLOCKED, never PASS.

## Boundaries

- Must not change: production Compose, API settings, stored embeddings, bank content or LLM/reranker providers.
- write_scope: `/opt/data/hindsight-embedder-poc/service` build files and isolated QA artifacts only.
- read_scope: existing POC and model cache, prior parity records, selected stored-vector evidence. Read-only DB queries only if needed to identify an existing reference.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md

## Notes

- Source: Hermes VPS `main/t_ee6684ac` and parity gap `main/t_c95b2ea8`; Terra found the POC source but no saved parity input/reference vectors. The exact model cache path is still to be inventoried.
- Open question: Can a matching independent query *and* passage baseline be recovered from authorized artifacts or stored-vector provenance? If not, stop before 3.12 and return the evidence gap to the controller.
- Risk: high because a semantically different model output could make existing memories unsearchable while all HTTP probes pass. Additional check: inspect a held-out known-result retrieval in QA before production cutover.
