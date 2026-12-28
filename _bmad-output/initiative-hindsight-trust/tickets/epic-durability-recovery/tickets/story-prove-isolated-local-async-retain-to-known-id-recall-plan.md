---
title: 'Prove isolated local async retain to known-id recall'
type: 'chore'
ticket: '18'
created: '2026-12-28'
status: done
baseline_revision: e4d9c7bdce04ebf1bddbe7c7aa3ab7daa17bc34d
route: 'oneshot'
risk: 'medium'
review: 'thorough'
context: []
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Problem:** 3.15 proves synchronous local retain/list/recall, while 3.16/3.17 prove scoped embedding preflight/batch. The async retain → terminal operation → readback → known-ID recall path has no single local receipt. The stopped Loop run `20261228-213554-7ab5` produced no test or receipt; its execution reason is unproven.

**Approach:** Run one fresh, owned WSL API/pg0/transparent Ollama proxy against the current checkout and one nonce-derived synthetic bank. Record health, async retain, bounded completed operation, list readback, recall of the exact listed ID, independent finite1024 embedding capture and complete cleanup. Stage a redacted `../receipts/3.18-local-search-e2e.json`. This proves only the tested local source/model/config; 3.13 historical-vector provenance, 3.1 production image, 4.1 production-equivalent QA and 3.12 cutover remain separate.

## Boundaries

**Always:** Check accepted 3.15–3.17 addendum verdicts/hashes and current source/import/model/config identity. Use `/home/user/hindsight-api-slim-qa-20261211/.venv/bin/python` only if it imports this checkout. Launch with a scratch empty `.env`, sanitized environment, unique pg0 identity/data directory, unique bank/document, three free loopback ports and owned API/proxy/pg0 PID-to-listener records. Use the 3.15 baseline OpenAI embedding config: `HINDSIGHT_API_DATABASE_URL=pg0://<nonce>:<db-port>`, `HINDSIGHT_API_EMBEDDINGS_PROVIDER=openai`, `HINDSIGHT_API_EMBEDDINGS_OPENAI_BASE_URL=http://127.0.0.1:<proxy-port>/v1`, `HINDSIGHT_API_EMBEDDINGS_OPENAI_MODEL=qwen3-embedding:0.6b`, `HINDSIGHT_API_EMBEDDINGS_OPENAI_DIMENSIONS=1024`, passage prefix empty, query prefix exactly `Instruct: Retrieve relevant passages for the given query.\nQuery: ` with a real LF, `HINDSIGHT_API_LLM_PROVIDER=none`, `HINDSIGHT_API_RETAIN_EXTRACTION_MODE=chunks`, `HINDSIGHT_API_RERANKER_PROVIDER=rrf`, and unset `HINDSIGHT_API_TENANT_EXTENSION`. Supply only a local placeholder OpenAI key. Compute a normalized config hash and compare the embedding fields with accepted inputs; record differences explicitly.

**Never:** Use a shared database/bank, stop/reconfigure Ollama, edit source, previous receipts, VPS or production. Never infer terminal completion from retain 200 or known-ID recall from a nonempty result. Keep raw text, response bodies, vectors and secrets out of the repo.

## Requirements and acceptance

1. Launch `<venv>/bin/python -m hindsight_api.main --host 127.0.0.1 --port <api-port>` from current checkout with the owned config. Record Git commit/source-tree/import path, model endpoint/digest, config hash, API/proxy/pg0 PIDs and listeners. Local source has no image digest: record `NOT_APPLICABLE_LOCAL_SOURCE_RUN`, not a production image claim.
2. `GET /health/live` and `GET /health/ready` return 200. One `POST /v1/default/banks/<bank>/memories` with `{"items":[{"content":"<synthetic canary>","document_id":"<doc>"}],"async":true}` returns 2xx, `success=true`, `async=true`, nonempty `operation_id`. Poll `GET /v1/default/banks/<bank>/operations/<id>` at a fixed interval for at most 60 seconds; record each HTTP/status, poll count and elapsed time. Only `status=completed` passes; failed, missing ID and timeout are FAIL/BLOCKED.
3. After completion, `GET /v1/default/banks/<bank>/memories/list?limit=10` returns the canary document and its memory ID. `POST /v1/default/banks/<bank>/memories/recall` with the predeclared synthetic query returns 2xx and `results[*].id` equal to that listed ID and the same document ID. Record hashes of input, document and IDs; independent proxy capture proves real API-issued embedding request windows, expected model/input/body hashes, upstream 2xx and finite 1024d outputs.
4. Stop only owned API/proxy/pg0; record shutdown commands/exits, absent PIDs and closed ports, then remove owned scratch data. Stage redacted `../receipts/3.18-local-search-e2e.json` with per-step PASS/FAIL/SKIP reasons, identity, terminal sequence, known-ID equality, embedding capture, cleanup and limits. A rerun creates a new nonce/bank/pg0 directory, so no duplicate is written to a shared bank. Obtain independent receipt review; no 3.13 provenance is required for a newly created synthetic bank.

</intent-contract>

## Tasks & Acceptance

- [x] Check 3.15–3.17 accepted addenda, exact current API route/body in `hindsight_api/api/http.py` and `tests/test_http_api_integration.py`, source/import/model/config identity, venv and owned ports. If they differ, record the mismatch before launch.
- [x] Run health → one async retain → bounded completed operation → list readback → recall same ID; record HTTP/status/ID hashes and independent Ollama embedding capture with finite1024 checks.
- [x] Clean up owned processes/data and verify ports/PIDs absent; stage a redacted receipt and request independent review. Failed/missing step is not PASS.

## Verification

- `python -m json.tool _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.18-local-search-e2e.json` parses after the run. Review the receipt against every story requirement, then `git diff --cached --check`; this planning task creates no receipt.
- Architecture model snapshot is stale and `hindsight-api-slim/.pytest_cache` is inaccessible: record `UNAVAILABLE`. Neither is a gate for this no-code isolated QA scenario; verify current route/source directly. NotebookLM mapping is `UNAVAILABLE`, and HKM is not used for memory search.

## References

- Story — `story-prove-isolated-local-async-retain-to-known-id-recall.md`.
- Inputs — accepted `../receipts/3.15-local-api-wire-v2-verifier-addendum.json`, `../receipts/3.16-embedding-preflights-v2-verifier-addendum.json`, `../receipts/3.17-baseline-batch-v2-verifier-addendum.json`; 3.13 `../receipts/3.13-stored-vector-compat.json` remains BLOCKED for historical vectors.
- Route evidence — `hindsight-api-slim/tests/test_http_api_integration.py` async retain/operation/list and `hindsight-api-slim/hindsight_api/api/http.py` health, memories and operation routes.

## Plan Change Log

- 2026-12-28: Created a narrow plan after the stopped no-run Loop attempt; no runtime or receipt result is claimed here.
- 2026-12-28: The second Codex Loop worker returned an unfinished final after preflight without runtime or receipt. The operator stopped both Loop runs before their 600-second grace window; why each worker returned early is unknown. A bounded Codex executor ran the exact isolated scenario, and independent PO QA accepted its redacted receipt under `PASS_LOCAL_SEARCH_E2E`; the two Loop runs are not marked successful.

## Subsequent Bounded Execution and Independent Acceptance

`../receipts/3.18-local-search-e2e.json` (SHA-256 `f5a8d3bc3fcecd96f7e2a120148e644c538ee02c344c539444daa4214d76f219`) records live/ready 200, one async retain 200 with operation ID, five polls ending `completed` in 4.032 seconds, and list/recall 200 with the same memory and document ID hashes. Two real Ollama proxy captures returned finite 1024d vectors. Independent post-exit checks found all three PIDs absent, all three ports closed and the owned scratch directory removed.

Independent PO read-only QA recalculated prerequisite, source/config, input and SDK body hashes and checked operation chronology, ID equality and cleanup. `../receipts/3.18-local-search-e2e-verifier-addendum.json` records `PASS_LOCAL_SEARCH_E2E`. This manually accepted local ticket does not claim that either stopped Loop run completed. It does not accept HKM, production image/vector compatibility, the production-equivalent QA stand or cutover.
