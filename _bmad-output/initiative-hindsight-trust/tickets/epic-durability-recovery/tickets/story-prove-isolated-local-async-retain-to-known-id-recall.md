---
id: 18
type: story
title: "Prove isolated local async retain to known-id recall"
parent: epic-durability-recovery
covers: [R1, R2]
after: [15, 16, 17]
refined: true
hitl: false
risk: medium
---

# Prove isolated local async retain to known-id recall

## Description

Run one real local Hindsight search path after the accepted 3.15 query/passage, 3.16 preflight and 3.17 baseline batch evidence. Unlike 3.15's synchronous retain/list/recall tracer, this scenario verifies an **asynchronous retain reaches terminal completion before readback and recall of the same known canary ID**. Use only a disposable current-checkout WSL API, run-owned pg0 and transparent proxy to the already available Ollama `qwen3-embedding:0.6b`. The result is a scoped local synthetic E2E input; epic 4.1 still requires a production-equivalent QA stand and fault/isolation legs.

## Requirements

1. **Matched inputs and isolated launch** (R1, R2)
   **Given** `3.15-local-api-wire-v2-verifier-addendum.json` (`PASS_NARROW`), `3.16-embedding-preflights-v2-verifier-addendum.json` (`PASS_A_SCOPED_LOCAL`), `3.17-baseline-batch-v2-verifier-addendum.json` (`PASS_BASELINE_BATCH_NARROW`), and the unchanged 3.13 `BLOCKED` receipt
   **When** Codex starts a fresh WSL API from the current checkout using the explicit known QA venv, empty scratch `.env`, sanitized environment, unique pg0 data/identity and three distinct free loopback ports for API, pg0 and transparent Ollama proxy
   **Then** it records exact addendum file hashes, current Git commit and source-tree/import-path identity, model endpoint/digest, full effective config hash and embedding model/prefix/dimensions; a changed source/model/config is identified as a new local run, not inherited PASS. Record API/proxy/pg0 PID-to-listener ownership before requests. `HINDSIGHT_API_TENANT_EXTENSION` stays unset; the built-in default is allowed. No shared database, bank, service or default port is used.

2. **Health, canary and terminal operation** (R1, R2)
   **Given** a fresh nonce-derived bank and one synthetic canary document with a predeclared unique fact and query
   **When** Codex sends `GET /health/live`, `GET /health/ready`, then `POST /v1/default/banks/<bank>/memories` with `{"items":[{"content":"<synthetic canary>","document_id":"<doc>"}],"async":true}`
   **Then** both health endpoints return 200, retain returns 2xx with `success=true`, `async=true` and a nonempty `operation_id`, and bounded `GET /v1/default/banks/<bank>/operations/<operation_id>` polling reaches `status=completed` before readback. Record each HTTP status, operation ID hash, poll count, elapsed time and terminal state. `failed`, missing ID or timeout is FAIL/BLOCKED; do not infer completion from an HTTP 200 retain response.

3. **Readback and real recall** (R1, R2)
   **Given** the completed operation
   **When** Codex calls `GET /v1/default/banks/<bank>/memories/list?limit=10` and `POST /v1/default/banks/<bank>/memories/recall` with `{"query":"<synthetic query>"}`
   **Then** list readback returns the canary document and a recorded memory ID, and recall returns 2xx with `results[*].id` equal to that ID and matching `document_id` (compare hashes in the receipt). The transparent proxy independently records actual API-issued embedding request windows, model, ordered input/body SHA-256, upstream 2xx and finite 1024d outputs. A merely successful HTTP recall with no matching known ID, or a mock/direct SDK request, cannot pass.

4. **Redacted result and cleanup** (R1, R2)
   **Given** any run outcome
   **When** Codex finishes within 5–20 minutes
   **Then** it stops only owned API/proxy/pg0, records shutdown commands/exit codes, absent PIDs and closed listeners, removes the scratch pg0 data/bank, and creates/stages `../receipts/3.18-local-search-e2e.json` with per-step PASS/FAIL/SKIP reason, source/import/model/config identity, hashed synthetic input/document/IDs, HTTP/terminal/embedding evidence, cleanup and limits. Raw synthetic text, response bodies, vectors, credentials, private prompts and environment secrets stay out of Git. A rerun uses a new nonce, bank and pg0 directory, never adds a duplicate to a shared bank. No 3.13 historical-vector provenance is required for this new synthetic bank; 3.13, 3.1 production image lineage, 4.1 stand E2E and 3.12 cutover remain open.

Verify: Use the existing WSL QA venv path recorded by 3.15 (`/home/user/hindsight-api-slim-qa-20261211/.venv/bin/python`) only after checking it imports the current checkout. Launch form: `<venv>/bin/python -m hindsight_api.main --host 127.0.0.1 --port <api-port>` with explicit run-owned environment, `HINDSIGHT_API_DATABASE_URL=pg0://<nonce>:<db-port>`, OpenAI embedding base URL `http://127.0.0.1:<proxy-port>/v1`, model `qwen3-embedding:0.6b`, dimensions `1024`, `HINDSIGHT_API_LLM_PROVIDER=none`, extraction mode `chunks` and reranker `rrf`. Use bounded HTTP calls above; poll the operation for at most 60 seconds with a fixed interval and record every response. Parse and independently review the staged receipt, exact addendum hashes, known-ID equality and cleanup. If the operation route or local configuration differs at runtime, record the actual route/config and return a concrete blocker rather than claiming PASS.

## Boundaries

- write_scope: run-owned WSL scratch API/proxy/pg0, one unique synthetic bank, and redacted `../receipts/3.18-local-search-e2e.json` only.
- read_scope: current HTTP API routes/tests, accepted 3.15–3.17 addenda/receipts, 3.13 BLOCKED receipt, epic 4.1 scope and Ollama model identity.
- Must not change: application source, existing receipts, shared Ollama service, shared database/banks, VPS, Coolify or production. This local run does not accept epic 4.1 or 3.12.

## References

- local route proof — `../receipts/3.15-local-api-wire-v2.json` and `../receipts/3.15-local-api-wire-v2-verifier-addendum.json`; synchronous retain/list/recall matched known ID on one disposable API
- local contract — `../receipts/3.16-embedding-preflights-v2-verifier-addendum.json` and `../receipts/3.17-baseline-batch-v2-verifier-addendum.json`; scoped preflight and default-tenant batch proof
- stored-vector limit — `../receipts/3.13-stored-vector-compat.json` is BLOCKED for historical vector provenance and is not a gate for a new synthetic bank
- separate E2E scope — `_bmad-output/initiative-hindsight-trust/tickets/epic-e2e-acceptance/epic-e2e-acceptance.md` and its 4.1 draft require a production-equivalent QA stand and broader evidence
- HTTP route example — `hindsight-api-slim/tests/test_http_api_integration.py`, async retain → `/operations/{operation_id}` → memories/list; current routes in `hindsight-api-slim/hindsight_api/api/http.py`

## Notes

- NotebookLM mapping is unavailable; HKM was not used for memory search.
- ArchSteer saved model is stale and `hindsight-api-slim/.pytest_cache` is inaccessible in this checkout: record both as `UNAVAILABLE` context, without refreshing the model or touching the cache. This no-code isolated QA run verifies current routes/source directly; those environmental limits are not runtime PASS evidence or a gate for this local scenario.
- The local API is launched from the current checkout, so its identity is source commit/tree/import hash, not an image digest. Record image digest as `NOT_APPLICABLE_LOCAL_SOURCE_RUN`; production image digest remains a 3.1/3.12 gate.
