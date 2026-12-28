---
id: 15
type: story
title: "Capture isolated WSL API query and passage through Ollama"
parent: epic-durability-recovery
covers: [R1, R2]
after: [11]
refined: true
hitl: false
risk: high
---

# Capture isolated WSL API query and passage through Ollama

## Description

Complete the narrow missing tracer in paused 3.14 (run `20261228-181917-f2e5`): two real Hindsight HTTP operations that reach the existing WDA Ollama model through an independent capture point. The 3.14 partial receipt records direct SDK query/passage/batch finite 1024d vectors, an isolated WSL current-checkout API liveness 200 and seven matching source markers. Reuse those observations without re-running infrastructure discovery, direct SDK cases or source-marker comparisons. They are input evidence only.

## Requirements

1. **Run-owned local QA setup** (R2)
   **Given** the existing WSL venv `/home/user/hindsight-api-slim-qa-20261211/.venv/bin/python`, the current checkout `C:\Users\USER\Documents\DEV\hindsight-engine-qa` (previous source SHA `595fe05472103b67090ddf08d0b0648e9365269f`) and the existing WDA Ollama `/v1` endpoint serving `qwen3-embedding:0.6b` (previous model digest `ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d`)
   **When** Terra records the actual checkout SHA, imports from `PYTHONPATH=/mnt/c/Users/USER/Documents/DEV/hindsight-engine-qa/hindsight-api-slim` (or the corresponding isolated Loop checkout) and confirms the existing host-gateway model identity
   **Then** it launches the API from a fresh scratch directory with an empty `.env`, a sanitized environment, `HINDSIGHT_API_DATABASE_URL=pg0://wire315-<run-nonce>:<free-db-port>`, and three distinct free loopback ports for API, pg0 and capture proxy. Start the existing venv Python with `-m hindsight_api.main --host 127.0.0.1 --port <free-api-port>`; verify the imported source path, new pg0 identity and listening endpoints before any request. Never assume port 8888 or a default database is free. Do not rely on the previous temporary `hindsight314_boot.py`.

2. **Endpoint-specific configuration and independent ingress** (R1)
   **Given** one clean synthetic document and one query chosen and hashed before the calls
   **When** Terra configures `HINDSIGHT_API_EMBEDDINGS_PROVIDER=openai`, `HINDSIGHT_API_EMBEDDINGS_OPENAI_MODEL=qwen3-embedding:0.6b`, `HINDSIGHT_API_EMBEDDINGS_OPENAI_DIMENSIONS=1024`, `HINDSIGHT_API_EMBEDDINGS_OPENAI_BASE_URL=http://127.0.0.1:<capture-port>/v1` and an empty passage prefix, with the query prefix `Instruct: Retrieve relevant passages for the given query.` followed by a real LF and `Query: `
   **Then** a run-owned local transparent HTTP forwarding proxy at the Ollama ingress boundary independently captures the inbound `/v1/embeddings` body bytes before forwarding them unchanged to the verified WDA endpoint. Capture raw body SHA-256, ordered SHA-256 of every decoded UTF-8 input string, observed model and whether `mode` is present, upstream HTTP code and returned vector count/dimensions/finiteness; forward the actual upstream response without synthesizing vectors. The request input hashes must match the predeclared expected strings (including the real LF for query), with exactly one query instruction and no passage prefix or sidecar-only `mode`. Keep raw bodies, vectors and any credential headers out of the repo.

3. **Two real API cases** (R1, R2)
   **Given** a fresh disposable `wire315-<run-nonce>` bank and synthetic one-chunk ASCII content without surrounding whitespace, no external LLM credentials and no production services
   **When** Terra uses synchronous `POST /v1/default/banks/<qa-bank>/memories` with `items:[{content:<synthetic passage>,document_id:<run-id>}]` and `async:false`, then `POST /v1/default/banks/<qa-bank>/memories/recall` with `query:<synthetic query>`
   **Then** both Hindsight responses are 2xx, the retain produces a real memory, and recall returns that memory. Use the existing `chunks` extraction mode (`HINDSIGHT_API_RETAIN_EXTRACTION_MODE=chunks`, which skips the LLM) and `HINDSIGHT_API_RERANKER_PROVIDER=rrf` to bound the QA operation. Use only a dummy local LLM configuration as in the earlier liveness harness; any required non-embedding provider call must use a deterministic run-owned local stub, never an external provider. Independently correlate capture events to each API call by running serially and delimiting the capture window; startup probes cannot count as either case. For each case, at least one corresponding real upstream Ollama embedding response is 2xx with the expected input count and one finite 1024d vector per input. The required passage and query are compared to expected hashes computed independently before the call; nonmatching, ambiguous or absent capture is FAIL/BLOCKED. No API-source edit, mocked embedding, direct SDK substitute or raw database seeding passes this story.

4. **Reproducible handoff and cleanup** (R1, R2)
   **Given** successful or unsuccessful execution
   **When** Terra stops the run-owned API, proxy and disposable pg0 and rechecks their identities/ports
   **Then** the receipt records cleanup, exact failing check if any, the source SHA and import path, model digest, normalized relevant configuration hash, run ID and hashed bank/document IDs, predeclared cases and expected/observed input hashes, raw request-body hashes, captured model and prefix/mode predicates, Hindsight and upstream statuses, vector-count/finite1024 checks and actual command exit codes. Include the replay recipe (launch/config/proxy/call order and synthetic fixture generation) sufficient for 3.14 to recreate the run from the checkout without a vanished temporary file. The only tracked deliverable is `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.15-local-api-wire.json`, created and staged outside the plan. Preserve the existing 3.14 receipt/plan.

Verify: One bounded attempt using the existing WSL venv and Ollama; parse the staged JSON receipt and verify the two captured API cases against Requirements 1–4. `git status --short -- _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.15-local-api-wire.json` must show an added/modified staged path. Every required check must pass for PASS; return FAIL on a demonstrated contract error or BLOCKED with the exact missing operation/evidence if the setup or test cannot complete. Preserve partial evidence and terminate only resources owned by this run. No retry loop over infrastructure; hand the specific blocker back to the controller. 3.14 reuses the query/passage receipt only for the same source, model/endpoint and relevant config, then completes the remaining cases. 3.12 remains gated on full 3.14 and the other original dependencies.

## Boundaries

- write_scope: run-owned WSL scratch harness, ephemeral API/proxy/pg0/QA bank, and the staged 3.15 receipt only. No changes to application source, shared venv, existing local API or database, Ollama model files/settings, Docker, VPS, production, existing banks/vectors, or 3.14 partial evidence. No model transfer or shared system-test helper bank sweep.
- read_scope: current checkout API/config/pg0/retain code, 3.14 partial receipt and blocked plan, prior local model identity and existing WSL venv.
- Batch, independently captured startup/preflight, tenant override, full variant decision, ONNX-reference comparison, runtime marker verification and image lineage remain outside 3.15. An actual variant-A failure returns to the controller for reassessment; no adapter implementation in this story.

## References

- parent — `../epic-durability-recovery.md`
- handoff — `story-prove-the-hindsight-to-qwen-query-and-passage-wire-contract.md` and its blocked plan
- partial evidence — `../receipts/3.14-wire-contract.json` (`ollama_direct_sdk_followup`, `isolated_api_startup_smoke`, `source_marker_readback_2026_12_28`, `ollama_reachability_readback_2026_12_28`)
- current source — `hindsight-api-slim/hindsight_api/api/http.py` (retain/recall), `hindsight-api-slim/hindsight_api/config.py` (environment fields), `hindsight-api-slim/hindsight_api/pg0.py` (`pg0://` named instance), `hindsight-api-slim/hindsight_api/engine/retain/fact_extraction.py` (`chunks` mode)

## Notes

- Decision 2026-12-28: one bounded tracer for Terra, before the remaining 3.14 acceptance; keep production and stored-vector compatibility gates unchanged.
- Prior `/health/live` 200 and model listing prove only prior local startup and reachability. If the current source, venv or verified local model is unavailable, record the exact blocker instead of recreating infrastructure.
