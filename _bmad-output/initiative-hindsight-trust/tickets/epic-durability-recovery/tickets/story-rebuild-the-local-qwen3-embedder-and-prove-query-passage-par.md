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

Verify and preserve the existing VPS Qwen3-Embedding-0.6B INT8 ONNX POC's reproducible technical QA, reusing its saved source and verification report when their hashes match. This supplies the pinned sidecar to 3.13 and 3.14; stored production-vector compatibility belongs to 3.13. The 2026-12-25 aggregate cosine smoke (0.99946) is not a parity baseline.

## Requirements

1. **Reproducible image** (R1)
   **Given** the POC at `/opt/data/hindsight-embedder-poc/service`, candidate source commit `fe2dd055b883034eb344f31e70d8900904a68bd5`, its model cache and saved `verification.json`
   **When** Codex confirms current source HEAD and report SHA-256 `7c31a2ab8ba115bf83506a9bff3db6dc26acc26f3b9273c2dba8546cf898973c`
   **Then** it reuses the recorded lock/model/image digests and QA commands if internally consistent. Rebuild only if the saved evidence fails this check, recording the reason and new digest.

2. **Independent query and passage parity** (R1)
   **Given** a reference independent of the candidate image for both embedding modes, recovered from an archived prior build/vectors or a separately pinned reference implementation, with the original input text, model revision, preprocessing method, vector or reproducible vector digest, and a tolerance chosen before the comparison
   **When** the QA script embeds those exact inputs with the rebuilt image
   **Then** separate query and passage comparisons pass, every vector is finite and 1024-dimensional, and the script records per-case measurements and a machine-readable PASS result.

3. **No fabricated baseline** (R1)
   **Given** the earlier aggregate cosine value but no matching reference inputs or vectors
   **When** the worker cannot recover an independent baseline or a comparison fails
   **Then** the QA result is BLOCKED or FAIL with the missing evidence named; no downstream compatibility or cutover story treats it as PASS.

4. **QA isolation** (R1)
   **Given** the current live API uses the PlusVibe embeddings endpoint
   **When** 3.11 builds and tests the sidecar
   **Then** production Coolify Compose, API embedding settings, database vectors, bank content and live traffic are unchanged.

5. **Tracked QA receipt** (R1)
   **Given** a QA run on the VPS, including a result limited by unavailable production examples
   **When** Codex reports 3.11 to the Loop
   **Then** it creates and stages `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.11-qwen-qa.json` in the repository worktree, outside the story plan, with the POC source SHA, dependency lock and model checksums, image digest, independent reference provenance, query/passage case SHA-256 values, dimension, per-case metric and tolerance, exact commands and exit codes, result and explicit limits. The receipt contains no private input text, vector values, credentials or raw configuration.

Verify: Check the current POC HEAD and SHA-256 of saved `verification.json` against the known evidence, then inspect its locked build, image/model digests, query/passage case hashes, dimensions, metrics and exit codes. Re-run the expensive build only if that evidence is invalid or missing. Copy only redacted fields and the explicit production-data limit into the staged repo receipt; `git status --short -- _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.11-qwen-qa.json` must show an added/modified path outside the Loop plan. `PASS_WITH_PRODUCTION_DATA_LIMIT` is technical QA, not 3.13 compatibility PASS.

## Boundaries

- Must not change: production Compose, API settings, stored embeddings, bank content or LLM/reranker providers.
- write_scope: `/opt/data/hindsight-embedder-poc/service` build files, isolated VPS QA artifacts, and the redacted repo receipt named above only.
- read_scope: existing POC and model cache, prior parity records, selected stored-vector evidence. Read-only DB queries only if needed to identify an existing reference.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md

## Notes

- Source: Hermes VPS `main/t_ee6684ac` and parity gap `main/t_c95b2ea8`; Terra found the POC source but no saved parity input/reference vectors. The exact model cache path is still to be inventoried.
- Evidence inputs: VPS POC HEAD `fe2dd055b883034eb344f31e70d8900904a68bd5`; saved `verification.json` SHA-256 `7c31a2ab8ba115bf83506a9bff3db6dc26acc26f3b9273c2dba8546cf898973c`; preserved Codex plan ref `refs/attempt-preserve-dirty/20261228-143428-7a22-a04b2e2e-1`. Confirm live files and hashes before reuse.
- Limit: the VPS QA report `PASS_WITH_PRODUCTION_DATA_LIMIT` does not prove parity for existing production vectors; record this exact limit until a representative authorized production-data reference is checked.
- Risk: high because a technically healthy embedder could be incompatible with stored vectors or Hindsight wire calls. Those checks are owned by 3.13 and 3.14 before cutover.
