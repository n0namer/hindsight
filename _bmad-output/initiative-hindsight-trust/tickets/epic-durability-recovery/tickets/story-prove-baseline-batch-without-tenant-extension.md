---
id: 17
type: story
title: "Prove baseline batch without TenantExtension"
parent: epic-durability-recovery
covers: [R1, R2]
after: [14]
refined: true
hitl: false
risk: high
---

# Prove baseline batch without TenantExtension

## Description

The accepted `../receipts/3.14-batch-tenant-v2-verifier-addendum.json` proves `PASS_BATCH_TENANT_NARROW`; its batch and tenant cases both ran with a scratch TenantExtension. Prove the missing baseline on the current Hindsight checkout with **`HINDSIGHT_API_TENANT_EXTENSION` unset and no scratch/custom subclass configured**. Hindsight's built-in `DefaultTenantExtension` is expected and allowed. This 5–20 minute local unit can run independently of 3.16 after 3.14. A result here is a scoped local input to the final configuration decision, not a production image, stored-vector or cutover gate.

## Requirements

1. **Identity and isolation** (R1, R2)
   **Given** the exact accepted 3.14 v2 verifier addendum, current checkout, explicit run-owned WSL venv, empty scratch `.env` and sanitized process environment
   **When** Codex starts a disposable API, uniquely named pg0 and transparent independent Ollama ingress proxy on three distinct free loopback ports
   **Then** it records source tree and import-path identity, qwen3-embedding:0.6b endpoint/digest, full effective baseline config SHA-256, `dimensions=1024`, unset `HINDSIGHT_API_TENANT_EXTENSION`, no scratch/custom subclass, the built-in `DefaultTenantExtension` actually selected, effective `recall_max_tokens=2048` without custom override, and API/proxy/pg0 PID-to-listener ownership before requests. Match the 3.14 source/model and embedding model/prefix fields or report the difference; do not silently reuse 3.14's tenant-context evidence. Importing the `TenantExtension` base class is allowed.

2. **Real baseline batch** (R1, R2)
   **Given** a unique synthetic bank and one document id with two distinct, predeclared synthetic chunks
   **When** one synchronous retain call sends those two chunks under that same `document_id` through the real Hindsight API
   **Then** one independently captured Ollama `/v1/embeddings` ingress request from the API has `input_count >= 2`, preserves the expected ordered distinct inputs and exact SDK request body, and uses the expected model and `dimensions=1024`. Record predeclared expected and observed ordered UTF-8 input SHA-256 and exact raw request-body SHA-256. Two separate singleton embedding requests, a direct SDK-only probe or a proxy-generated batch cannot pass.

3. **Responses and cleanup** (R1, R2)
   **Given** the captured batch request
   **When** the proxy forwards it unchanged and the retain completes
   **Then** upstream and API return 2xx, the upstream vector count matches the input count and every vector is finite 1024d. Stop only the run-owned API/proxy/pg0 and record shutdown command exit codes, process exit, closed listeners and pg0 directory handling. A failed or unobserved request is FAIL/BLOCKED with the exact observation.

4. **Redacted result and scope** (R1, R2)
   **Given** any run result
   **When** Codex reports to the Loop
   **Then** it creates and stages `../receipts/3.17-baseline-batch.json` with verdict, exact 3.14 addendum ID and hash, source/import/model/config identifiers, unset extension variable and built-in default selection, effective `recall_max_tokens=2048` and no custom override, synthetic case hashes, independently captured input count/order/body hashes, HTTP status, vector checks, PID/listener map, cleanup exit codes and limits. Redact raw text, raw bodies, vectors, credentials, private prompts and environment secrets. `PASS_BASELINE_BATCH_NARROW` applies only to the tested local source/model/config; 3.1 image lineage, 3.13 stored-vector compatibility, 3.16 preflights and 3.12 production cutover remain separate gates.

Verify: Parse the staged receipt and have an independent reviewer compare the unset extension variable, built-in default selection and empty tenant override, effective `recall_max_tokens=2048`, unchanged embedding model/prefix, the one retain with two distinct chunks of one document id, the single independently captured `input_count >= 2` request with predeclared hashes, 2xx finite1024 responses and cleanup. Any missing identity, capture or ownership evidence prevents PASS.

## Boundaries

- write_scope: run-owned WSL scratch API/proxy/pg0 and synthetic bank; new redacted `../receipts/3.17-baseline-batch.json` only.
- read_scope: current retain/embeddings source and 3.14 v2 verifier addendum/source receipt, 3.16 plan for shared proof boundaries, local Ollama model identity.
- Must not change: source, 3.14/3.16 receipts or plans, shared API/database/bank, Ollama service, VPS, Coolify or production. No retained synthetic text outside the run-owned bank; clean up owned resources.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md, Requirements R1 and R2
- prerequisite — story-prove-the-hindsight-to-qwen-query-and-passage-wire-contract.md; `../receipts/3.14-batch-tenant-v2-verifier-addendum.json` (`PASS_BATCH_TENANT_NARROW`, extension active in both cases)
- related independent gate — story-prove-startup-and-backend-recovery-embedding-preflights.md; 3.16 startup and recovery proof
- downstream — story-persist-the-qwen3-embedder-in-coolify-and-restore-hkm-search.md; 3.12 also waits for 3.1/3.13/3.16

## Notes

- Decision 2026-12-28: 3.14 v2's equal embedding fields do not establish baseline batch runtime without a configured custom TenantExtension. The built-in default returns empty tenant overrides; this story supplies precisely the missing runtime observation.
- NotebookLM mapping is unavailable; HKM is not used for memory lookup.
