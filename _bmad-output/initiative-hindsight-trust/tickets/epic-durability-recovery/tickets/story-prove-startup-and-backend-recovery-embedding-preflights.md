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

After 3.14 has an independently accepted `PASS_BATCH_TENANT` receipt, prove two remaining embedding requests through the current Hindsight API and the existing WDA/WSL Ollama `qwen3-embedding:0.6b`: the unknown-model dimension probe `['test']` at startup and the `['ping']` recovery probe after a controlled backend failure. Use one disposable local WSL API, uniquely named pg0 and transparent loopback capture proxy. Combine matching 3.15 query/passage, 3.14 batch/tenant and these two preflights for the final config-only variant-A verdict, or return an observed failure and a separate scoped variant-B decision. This is a local gate for 3.12, not production image lineage or stored-vector compatibility.

## Requirements

1. **Run ownership and source identity** (R1, R2)
   **Given** an accepted 3.14 `PASS_BATCH_TENANT` receipt, the 3.15 `PASS_NARROW` query/passage addendum, the current checkout, the explicit run-owned WSL QA venv, an empty scratch `.env` and a sanitized process environment
   **When** Codex starts the disposable API, proxy and pg0 on three distinct free loopback ports with a unique synthetic bank
   **Then** it checks source tree/import path, model endpoint/digest and embedding-relevant fields against the accepted inputs, records the baseline, 3.14 tenant and dimensions-unset full-config hashes separately, and records the API/proxy/pg0 PID-to-listener map and pg0 directory before any data-bearing request. The OpenAI embedding model is `qwen3-embedding:0.6b`, dimensions are unset only in the startup variant, and the effective config confirms this before startup. A missing accepted 3.14 receipt, unexplained config/source mismatch, venv, identity or isolated port is BLOCKED before injection.

2. **Startup dimension probe** (R2)
   **Given** the unknown model with dimensions unset and healthy proxy forwarding to Ollama
   **When** the API initializes its OpenAI embeddings backend
   **Then** a separately delimited startup capture window contains the actual `['test']` embedding request, the expected and observed ordered UTF-8 input and raw body SHA-256, exact model, absent unsupported `mode`, upstream HTTP 2xx and one finite 1024d vector. The API initializes with dimension 1024; `/health/live` alone is not evidence of this request.

3. **Down-state and same-process recovery** (R1, R2)
   **Given** successful startup and a still-running API
   **When** the run-owned proxy alone returns a bounded transient error for an actual synthetic API embedding operation, then resumes unmodified forwarding before the next operation
   **Then** the failed operation is observed as a transient embeddings-down state, readiness reports the embeddings reason while liveness stays up, and the next operation in the same API PID first reaches a separately captured recovery `['ping']` probe. Record every retry and response in the failure window; after forwarding resumes, `['ping']` and the operation return upstream/API 2xx with finite 1024d vectors, readiness recovers, and no restart or shared Ollama outage occurs. If retries mask the down-state, no `['ping']` appears, or the next operation fails, report FAIL/BLOCKED with the exact observation.

4. **Final local variant decision** (R1, R2)
   **Given** accepted 3.15 query/passage and 3.14 batch/tenant evidence on matching source/model/embedding configuration, plus the 3.16 startup and recovery observations
   **When** Codex evaluates config-only variant A
   **Then** A is PASS only if all four case groups pass and the separate baseline, tenant and dimensions-unset config hashes and relevant-field comparisons explain every variant. If A fails, record the observed case and return a scoped typed-adapter-B decision to the controller; do not implement B or call the local result a production PASS.

5. **Redacted proof and cleanup** (R1, R2)
   **Given** the run, including any FAIL or BLOCKED outcome
   **When** Codex reports the result
   **Then** it creates and stages `../receipts/3.16-embedding-preflights.json` outside the plan. The receipt links the accepted 3.14/3.15 evidence, records separate baseline/tenant/dimensions-unset config hashes, independent capture windows, expected/observed request hashes, model/source identifiers, HTTP and command exit codes, finite 1024d checks, before/during/after health, same-PID evidence, final A PASS or observed failure/B decision, exact cleanup commands and post-stop absence of the owned PIDs/closed ports. Raw bodies, vectors, credentials, private text and raw Compose remain outside the repo. Any missing proof prevents PASS.

Verify: One run-owned setup and finite failure/recovery attempt, bounded to 5–30 minutes. Parse the staged receipt; verify accepted 3.14 `PASS_BATCH_TENANT` and 3.15 `PASS_NARROW`, source/config/model identity and variant hashes, startup `['test']` and recovery `['ping']` independent captures, same-process health, final A/B decision and PID/listener cleanup with exit codes, then obtain independent review. A receipt that only shows direct SDK requests, liveness or proxy mocks cannot pass.

## Boundaries

- write_scope: run-owned WSL scratch API/proxy/pg0 and synthetic bank; new redacted `../receipts/3.16-embedding-preflights.json` only.
- read_scope: current `embeddings.py` and `retain/embedding_utils.py`, accepted 3.14 batch/tenant receipt plus preserved partial receipts, 3.15 addendum, installed Ollama model identity.
- Must not change: application source, 3.14 artifacts, shared API/database/bank, Ollama service, VPS, Coolify or production. Inject failure only at the run-owned proxy; stop if that isolation cannot be proved.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md, Requirements R1 and R2
- source — hindsight-api-slim/hindsight_api/engine/embeddings.py, OpenAIEmbeddings initialization and dimension probe
- source — hindsight-api-slim/hindsight_api/engine/retain/embedding_utils.py, generate_embeddings_batch and ensure_embeddings_reachable
- prerequisite — story-prove-the-hindsight-to-qwen-query-and-passage-wire-contract.md; accepted `../receipts/3.14-batch-tenant.json` (`PASS_BATCH_TENANT` required; startup/recovery excluded)
- matching input — story-capture-isolated-wsl-api-query-and-passage-through-ollama.md; `../receipts/3.15-local-api-wire-v2-verifier-addendum.json` (`PASS_NARROW` query/passage for matching source/model/config)
- limit — `../receipts/3.14-local-api-remaining.json` (historical startup preflight NOT_RUN; do not treat as PASS)

## Notes

- Decision 2026-12-28: 3.14 owns batch and tenant `PASS_BATCH_TENANT`; 3.16 follows it for startup and backend-down recovery and the final local variant-A decision. 3.12 waits for an independently accepted 3.16 receipt, alongside separate 3.1 image-lineage and 3.13 stored-vector gates.
- Risk: high because a healthy Ollama request or `/health/live` can mask an absent startup or recovery path. Additional check: independent reviewer compares the two ingress capture windows and same API PID before accepting PASS.
- NotebookLM mapping is unavailable; HKM is not used for memory lookup.
