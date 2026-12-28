---
id: 14
type: story
title: "Prove the Hindsight-to-Qwen query and passage wire contract"
parent: epic-durability-recovery
covers: [R1, R2]
after: [11, 15]
refined: true
hitl: false
risk: high
---

# Prove the Hindsight-to-Qwen query and passage wire contract

## Description

Complete one corrected bounded config-only-A v2 local QA attempt for batch embedding and a non-embedding tenant override. Preserve staged BLOCKED `../receipts/3.14-batch-tenant.json`: its two singleton requests and wrong tenant body oracle are harness nonproof, not a provider failure. Reuse 3.15's independently reviewed `PASS_NARROW` synthetic query/passage tracer only for its matching source, model and baseline configuration. This unit does not prove startup/recovery preflight: that requires a distinct dimensions-unset and controlled backend-down setup. The controller must add a separate 3.16 startup/recovery story after 3.14 and make 3.12 wait for 3.16 before production cutover.

## Requirements

1. **Baseline reuse and config split** (R1, R2)
   **Given** `../receipts/3.15-local-api-wire-v2-verifier-addendum.json` (`PASS_NARROW`), source `b3f6d41c2ffcb2eb1ff01a68eb1d293e92fe4912`, model digest `ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d` and normalized baseline config SHA-256 `fc99e0573afc9034065b6df59e0a906de5e024909802eef475e7b93187fd967b`
   **When** Codex compares the relevant API source tree/import path, model endpoint/digest and baseline embedding configuration before adding a tenant extension
   **Then** it records each match and may cite 3.15 for baseline query/passage only. A ticket-only repo HEAD change needs an identical relevant API tree hash. The tenant-extension config gets a separate full-config hash and an embedding-field subset comparison; it is not mislabelled as the baseline hash. On an unexplained source/model/embedding-config mismatch, return BLOCKED or repeat query/passage within this one bounded setup if time permits. Do not rerun direct SDK or liveness on a matching baseline.

2. **Synthetic batch ingress** (R1)
   **Given** a fresh run-owned QA API, transparent proxy, uniquely named pg0 and two distinct synthetic chunks/items under one `document_id`
   **When** Codex sends one retain through the real Hindsight API after checking `memory_engine.py:7563-7590`, `orchestrator.py:3039-3046` and `embedding_coalescer.py:134-143,169-216`
   **Then** one independently captured Ollama `/v1/embeddings` ingress contains at least two ordered inputs if coalescing actually occurs. Predeclare hashes for exact ordered inputs and the SDK JSON body including `model`, `input`, `dimensions=1024`, `encoding_format=base64` and actual key order; independently observed input/body SHA-256 must match. Both HTTP legs are 2xx, model is `qwen3-embedding:0.6b`, `mode_present=false`, and every returned vector is finite 1024d. Record measured prefix and LF predicates. If same-document chunks still make singleton ingresses, return BLOCKED/harness nonproof, not variant-A FAIL. No mock or separate singleton requests count as batch.

3. **Source-confirmed tenant override** (R1, R2)
   **Given** `main.py:374-378` loads `HINDSIGHT_API_TENANT_EXTENSION=module:Class`
   **When** a scratch-only `DefaultTenantExtension` subclass returns `{'recall_max_tokens': 777}` from `get_tenant_config`, and Codex calls `GET /v1/default/banks/<synthetic>/config`
   **Then** effective `recall_max_tokens` is 777 versus source default 2048. A synthetic tenant-context recall or equivalent real API embedding has independently captured ingress hashes, 2xx finite1024 and unchanged model/prefix contract. Expected body uses exact configured SDK serialization: `model`, `input`, `dimensions=1024`, `encoding_format=base64` in actual key order. Prior observed body SHA-256 `331f2e3bbe4b76cac19abba204a38f1e6cd4fbe93ad7a8d6bc09632f1f8dc05b` matched the 3.15 SDK form; old expected oracle omitted fields. Record distinct tenant full-config hash and unchanged embedding fields. Do not touch an existing bank.

4. **Run ownership, redacted result and limit** (R1, R2)
   **Given** PASS, FAIL or BLOCKED on batch/tenant
   **When** Codex ends the one local run
   **Then** it records API/proxy/pg0 PID-to-listener ownership before data-bearing requests and verifies the same PIDs absent and ports closed after stop, with commands and exit codes. Create and stage new `../receipts/3.14-batch-tenant-v2.json` with source/model/baseline and tenant config hashes, harness version/hash, capture case hashes, actual serialized body fields/order, status/vector/prefix predicates, override field/default/effective values, cleanup and exact limits. Preserve all historical BLOCKED receipts, including `3.14-batch-tenant.json`. No raw text, bodies, vectors, credentials or Compose in the repo.

Verify: One corrected isolated batch+tenant QA attempt of 5–30 minutes, and independent review of the staged redacted receipt. `git status --short -- _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.14-batch-tenant-v2.json` must show a new staged path. A narrow `PASS_BATCH_TENANT` can close only this 3.14 unit and cannot select variant A or authorize 3.12. If the source-supported tenant route or batch capture fails, return exact FAIL/BLOCKED. Typed adapter variant B is considered only after an observed config-only-A contract failure, in a separate scoped decision.

## Boundaries

- write_scope: run-owned isolated WSL scratch extension/API/proxy/pg0/QA bank, temporary variant-A configuration and new redacted `3.14-batch-tenant-v2.json` receipt only. No application source edit, model transfer, shared system-test bank sweep, VPS or production change.
- read_scope: current Hindsight source/config, 3.15 addendum/v2, staged 3.14 partial receipts, installed WDA Ollama model identity and 3.1 marker evidence.
- Startup `test` probe requires `HINDSIGHT_API_EMBEDDINGS_OPENAI_DIMENSIONS` unset. Recovery `ping` requires a controlled backend-down state through the run-owned proxy. Both are excluded here and belong to proposed 3.16, whose completion and final variant decision must gate 3.12. 3.1 image lineage and 3.13 stored-vector compatibility remain separate.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md
- prerequisite — story-capture-isolated-wsl-api-query-and-passage-through-ollama.md; `../receipts/3.15-local-api-wire-v2-verifier-addendum.json` (`PASS_NARROW`)
- partial evidence — `../receipts/3.14-wire-contract.json`; `../receipts/3.14-local-api-remaining.json`; `../receipts/3.14-batch-tenant.json` (historical BLOCKED, unchanged)

## Notes

- Decision 2026-12-28: split the remaining proof at the configuration/state boundary. 3.14 owns baseline batch and scratch tenant override; proposed 3.16 owns dimensions-unset startup `test`, backend-down recovery `ping`, and final variant-A decision after 3.14. Controller must add 3.16 and change 3.12 dependency before dispatch.
- NotebookLM mapping is unavailable; HKM is not used for memory lookup.
- V2 correction: old harness SHA-256 `c537484574361b0f955b8beecd3849d5cc7b35f636cfffc554499802d14d4701` used distinct document IDs, so the prior two singleton requests are harness nonproof. If same-document distinct chunks do not produce one batch ingress, propose a separate component wire test with a narrower claim; do not infer provider failure.
