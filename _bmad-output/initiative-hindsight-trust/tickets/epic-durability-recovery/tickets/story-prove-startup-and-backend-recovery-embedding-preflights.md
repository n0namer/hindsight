---
id: 16
type: story
title: "Prove startup and backend recovery embedding preflights"
parent: epic-durability-recovery
covers: [R1, R2]
after: [14]
refined: true
hitl: false
risk: high
---

# Prove startup and backend recovery embedding preflights

## Description

Use the independently accepted `../receipts/3.14-batch-tenant-v2-verifier-addendum.json` (`PASS_BATCH_TENANT_NARROW`) as the 3.14 prerequisite. It proves batch and tenant-context query with a scratch TenantExtension active in both cases; it does not prove a separate no-extension baseline batch. Match 3.15 query/passage by source, model and embedding fields, then capture startup `['test']` and backend-down recovery `['ping']` through one disposable local WSL API, uniquely named pg0 and transparent loopback proxy. Return a final config-only A verdict scoped to the tested local configurations, or an observed failure and a separate scoped variant-B decision. This does not prove production image lineage, stored-vector compatibility or 3.12 cutover readiness.

## Requirements

1. **Run ownership and source identity** (R1, R2)
   **Given** the exact accepted 3.14 v2 verifier addendum with `PASS_BATCH_TENANT_NARROW`, the unchanged original `3.14-batch-tenant.json` and 3.16 blocker receipt both marked `BLOCKED`, the 3.15 `PASS_NARROW` addendum, the current checkout, the explicit run-owned WSL QA venv, an empty scratch `.env` and a sanitized process environment
   **When** Codex starts the disposable API, proxy and pg0 on three distinct free loopback ports with a unique synthetic bank
   **Then** it verifies the addendum file SHA-256 `9febbf2dc1af25c48f91b5073ebd2ed0ace62a2725b5b1d4d508ed7a5bab8ad7`, its source receipt hash `db224ee892cf387dcb98e539b5321e316a6e87f18917f663f1686681a5b42a23`, source tree `2c6196a9e3e639a4e315e05c4fbd67f213f5d338`, model digest `ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d`, baseline config SHA-256 `fc99e0573afc9034065b6df59e0a906de5e024909802eef475e7b93187fd967b` and tenant config SHA-256 `bb4ad4c1e32eda91acbe4cf46f5d96a3b0d32c0205b5be45e03910ff5216b6a1`. It compares source tree/import path, model endpoint/digest and embedding-relevant fields with 3.15 and the new run, records a separate dimensions-unset config hash, and records API/proxy/pg0 PID-to-listener ownership before requests. The scratch TenantExtension and its unchanged embedding fields are stated explicitly; a missing or mismatched gate is BLOCKED before injection.

2. **Startup dimension probe** (R2)
   **Given** the unknown model with dimensions unset and healthy proxy forwarding to Ollama
   **When** the API initializes its OpenAI embeddings backend
   **Then** a separately delimited startup capture window contains the actual `['test']` embedding request, the expected and observed ordered UTF-8 input and raw body SHA-256, exact model, absent unsupported `mode`, upstream HTTP 2xx and one finite 1024d vector. The API initializes with dimension 1024; `/health/live` alone is not evidence of this request.

3. **Down-state and same-process recovery** (R1, R2)
   **Given** successful startup and a still-running API
   **When** the run-owned proxy alone returns a bounded transient error for an actual synthetic API embedding operation, then resumes unmodified forwarding before the next operation
   **Then** the failed operation is observed as a transient embeddings-down state, readiness reports the embeddings reason while liveness stays up, and the next operation in the same API PID first reaches a separately captured recovery `['ping']` probe. Record every retry and response in the failure window; after forwarding resumes, `['ping']` and the operation return upstream/API 2xx with finite 1024d vectors, readiness recovers, and no restart or shared Ollama outage occurs. If retries mask the down-state, no `['ping']` appears, or the next operation fails, report FAIL/BLOCKED with the exact observation.

4. **Final local variant decision** (R1, R2)
   **Given** accepted 3.15 query/passage and 3.14 `PASS_BATCH_TENANT_NARROW` evidence on matching source/model/embedding fields, plus the 3.16 startup and recovery observations
   **When** Codex evaluates config-only variant A
   **Then** `PASS_A_SCOPED_LOCAL` is allowed only if all four case groups pass and the separate baseline, tenant and dimensions-unset config hashes explain the tested variants; its batch claim is limited to the scratch TenantExtension context. A no-extension baseline batch is `NOT_TESTED`, not inferred from equal embedding fields. If the proposed 3.12 configuration has no TenantExtension, a minimal no-extension batch with two captured inputs and finite 1024d outputs is still required before broadening that claim. If A fails in an observed case, record it and return a scoped typed-adapter-B decision to the controller; do not implement B or call the local result a production PASS.

5. **Redacted proof and cleanup** (R1, R2)
   **Given** the run, including any FAIL or BLOCKED outcome
   **When** Codex reports the result
   **Then** it preserves `../receipts/3.16-embedding-preflights.json` as the immutable prior `BLOCKED` receipt and creates/stages a new `../receipts/3.16-embedding-preflights-v2.json` for this attempt. The v2 result links the exact 3.14/3.15 addenda and prior blocker, records separate baseline/tenant/dimensions-unset config hashes, independent capture windows, request hashes, model/source identifiers, HTTP and command exit codes, finite 1024d checks, health, same-PID evidence, `PASS_A_SCOPED_LOCAL` or observed failure/B decision, exact cleanup and no-extension batch limit. Raw bodies, vectors, credentials, private text and raw Compose stay outside the repo. Any missing proof prevents PASS.

Verify: One run-owned setup and finite failure/recovery attempt, bounded to 5–30 minutes. Parse the new staged v2 receipt; verify the exact 3.14 `PASS_BATCH_TENANT_NARROW` and 3.15 `PASS_NARROW` addenda, source/config/model identity, startup `['test']` and recovery `['ping']` independent captures, same-process health, scoped A/B decision and PID/listener cleanup with exit codes, then obtain independent review. A receipt that only shows direct SDK requests, liveness or proxy mocks cannot pass.

## Boundaries

- write_scope: run-owned WSL scratch API/proxy/pg0 and synthetic bank; new redacted `../receipts/3.16-embedding-preflights-v2.json` only.
- read_scope: current `embeddings.py` and `retain/embedding_utils.py`, accepted 3.14 v2 verifier addendum and its unchanged BLOCKED original, 3.15 addendum, prior 3.16 BLOCKED receipt, installed Ollama model identity.
- Must not change: application source, 3.14 artifacts, shared API/database/bank, Ollama service, VPS, Coolify or production. Inject failure only at the run-owned proxy; stop if that isolation cannot be proved.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md, Requirements R1 and R2
- source — hindsight-api-slim/hindsight_api/engine/embeddings.py, OpenAIEmbeddings initialization and dimension probe
- source — hindsight-api-slim/hindsight_api/engine/retain/embedding_utils.py, generate_embeddings_batch and ensure_embeddings_reachable
- prerequisite — story-prove-the-hindsight-to-qwen-query-and-passage-wire-contract.md; accepted `../receipts/3.14-batch-tenant-v2-verifier-addendum.json` (`PASS_BATCH_TENANT_NARROW`, scratch TenantExtension in both cases); original `../receipts/3.14-batch-tenant.json` stays BLOCKED
- matching input — story-capture-isolated-wsl-api-query-and-passage-through-ollama.md; `../receipts/3.15-local-api-wire-v2-verifier-addendum.json` (`PASS_NARROW` query/passage for matching source/model/config)
- limit — `../receipts/3.14-local-api-remaining.json` (historical startup preflight NOT_RUN; do not treat as PASS)
- prior attempt — `../receipts/3.16-embedding-preflights.json` (BLOCKED; preserve unchanged)

## Notes

- Decision 2026-12-28: 3.14 supplies only `PASS_BATCH_TENANT_NARROW` through its v2 verifier addendum. 3.16 follows it for startup and recovery; any A verdict is scoped to the tested local configurations, with no-extension batch still unproven. 3.12 also waits on separate 3.1 image-lineage and 3.13 stored-vector gates.
- Risk: high because a healthy Ollama request or `/health/live` can mask an absent startup or recovery path. Additional check: independent reviewer compares the two ingress capture windows and same API PID before accepting PASS.
- NotebookLM mapping is unavailable; HKM is not used for memory lookup.
