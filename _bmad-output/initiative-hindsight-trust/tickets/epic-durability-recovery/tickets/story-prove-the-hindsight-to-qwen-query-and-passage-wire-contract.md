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

Complete one bounded config-only-A local QA unit for batch embedding and a non-embedding tenant override. Reuse 3.15's independently reviewed `PASS_NARROW` synthetic query/passage tracer only for its matching source, model and baseline configuration. This unit does not prove startup/recovery preflight: that requires a distinct dimensions-unset and controlled backend-down setup. The controller must add a separate 3.16 startup/recovery story after 3.14 and make 3.12 wait for 3.16 before production cutover.

## Requirements

1. **Baseline reuse and config split** (R1, R2)
   **Given** `../receipts/3.15-local-api-wire-v2-verifier-addendum.json` (`PASS_NARROW`), source `b3f6d41c2ffcb2eb1ff01a68eb1d293e92fe4912`, model digest `ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d` and normalized baseline config SHA-256 `fc99e0573afc9034065b6df59e0a906de5e024909802eef475e7b93187fd967b`
   **When** Codex compares the relevant API source tree/import path, model endpoint/digest and baseline embedding configuration before adding a tenant extension
   **Then** it records each match and may cite 3.15 for baseline query/passage only. A ticket-only repo HEAD change needs an identical relevant API tree hash. The tenant-extension config gets a separate full-config hash and an embedding-field subset comparison; it is not mislabelled as the baseline hash. On an unexplained source/model/embedding-config mismatch, return BLOCKED or repeat query/passage within this one bounded setup if time permits. Do not rerun direct SDK or liveness on a matching baseline.

2. **Synthetic batch ingress** (R1)
   **Given** a fresh run-owned QA API, transparent proxy and uniquely named pg0 with distinct free loopback ports and synthetic inputs
   **When** Codex induces a batch through the real Hindsight API
   **Then** one independently captured Ollama `/v1/embeddings` ingress request contains at least two ordered inputs; expected and observed input/body SHA-256 hashes match, upstream and Hindsight statuses are 2xx, model is `qwen3-embedding:0.6b`, `mode_present=false`, and every returned vector is finite 1024d. Record measured prefix counts and real-LF/no-literal-backslash-n predicates per input; no mock or separate single-input requests count as batch.

3. **Source-confirmed tenant override** (R1, R2)
   **Given** Terra's source finding that `main.py:374-378` loads `HINDSIGHT_API_TENANT_EXTENSION=module:Class`
   **When** Codex places a scratch-only `DefaultTenantExtension` subclass whose `get_tenant_config` returns `{'recall_max_tokens': 777}`, starts only the disposable API with that module, and calls `GET /v1/default/banks/<synthetic>/config`
   **Then** the effective `recall_max_tokens` is 777 while the source default is 2048; the receipt names the source and route. A tenant-context synthetic recall or equivalent real API embedding call has independent ingress hashes and 2xx finite1024 response, with the same model and query/passage prefix contract as baseline. Record the full tenant config hash separately and verify embedding-relevant values unchanged. Do not override embedding fields or touch an existing bank.

4. **Run ownership, redacted result and limit** (R1, R2)
   **Given** PASS, FAIL or BLOCKED on batch/tenant
   **When** Codex ends the one local run
   **Then** it records API/proxy/pg0 PID-to-listener ownership before data-bearing requests and verifies the same PIDs absent and ports closed after stop, with commands and exit codes. Create and stage new `../receipts/3.14-batch-tenant.json` with source/model/baseline and tenant config hashes, capture case hashes, status/vector/prefix predicates, override field/default/effective values, cleanup and exact limits. Preserve original BLOCKED `3.14-wire-contract.json` and `3.14-local-api-remaining.json`. No raw text, bodies, vectors, credentials or Compose in the repo.

Verify: One isolated batch+tenant QA setup, one bounded execution of 5–30 minutes, and independent review of the staged redacted receipt. `git status --short -- _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.14-batch-tenant.json` must show a new staged path. A narrow `PASS_BATCH_TENANT` can close only this 3.14 unit and cannot select variant A or authorize 3.12. If the source-supported tenant route or batch capture fails, return exact FAIL/BLOCKED. Typed adapter variant B is considered only after an observed config-only-A contract failure, in a separate scoped decision.

## Boundaries

- write_scope: run-owned isolated WSL scratch extension/API/proxy/pg0/QA bank, temporary variant-A configuration and new redacted batch+tenant receipt only. No application source edit, model transfer, shared system-test bank sweep, VPS or production change.
- read_scope: current Hindsight source/config, 3.15 addendum/v2, staged 3.14 partial receipts, installed WDA Ollama model identity and 3.1 marker evidence.
- Startup `test` probe requires `HINDSIGHT_API_EMBEDDINGS_OPENAI_DIMENSIONS` unset. Recovery `ping` requires a controlled backend-down state through the run-owned proxy. Both are excluded here and belong to proposed 3.16, whose completion and final variant decision must gate 3.12. 3.1 image lineage and 3.13 stored-vector compatibility remain separate.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md
- prerequisite — story-capture-isolated-wsl-api-query-and-passage-through-ollama.md; `../receipts/3.15-local-api-wire-v2-verifier-addendum.json` (`PASS_NARROW`)
- partial evidence — `../receipts/3.14-wire-contract.json`; `../receipts/3.14-local-api-remaining.json` (both historical BLOCKED)

## Notes

- Decision 2026-12-28: split the remaining proof at the configuration/state boundary. 3.14 owns baseline batch and scratch tenant override; proposed 3.16 owns dimensions-unset startup `test`, backend-down recovery `ping`, and final variant-A decision after 3.14. Controller must add 3.16 and change 3.12 dependency before dispatch.
- NotebookLM mapping is unavailable; HKM is not used for memory lookup.