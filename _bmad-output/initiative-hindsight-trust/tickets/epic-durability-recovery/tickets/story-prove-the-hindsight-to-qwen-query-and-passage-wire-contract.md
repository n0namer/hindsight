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

Prove a safe Hindsight-to-Qwen contract with the actual OpenAI SDK and QA API using synthetic text. Use the already installed WDA/WSL Ollama model as the first local candidate, as directed by the user. The pinned ONNX sidecar remains a reference, not an assumed equivalent. Try the supported config-only path first; use a typed adapter in a QA API image only if the config path fails. Production and POC sidecar source remain unchanged.

Prerequisite 3.15 owns the isolated current-checkout WSL API query/passage tracer and supplies its accepted redacted receipt and replay recipe. Consume that evidence before resuming the remaining API suite. Reuse query/passage cases only when the exact tested source, local endpoint/model digest and relevant configuration match; otherwise repeat them. Batch, startup/preflight, tenant override, reference comparison, marker carryover and final variant selection remain in 3.14. If a variant changes, run the full suite against that variant. A blocked or failed 3.15 requires controller reassessment before resuming 3.14.

## Requirements

1. **Evaluate config-only variant A** (R1)
   **Given** WDA Ollama already serves `qwen3-embedding:0.6b` to WSL, while the pinned ONNX sidecar uses a different model ID and explicit `mode=query|passage`; Hindsight has typed `encode_query`, document/default embedding, `QUERY_PREFIX`, `PASSAGE_PREFIX`, and `OPENAI_EXTRA_BODY`
   **When** Codex tests the actual Ollama OpenAI endpoint and model ID with the intended query instruction followed by a real LF and `Query: `, and an empty passage prefix
   **Then** it records the actual request bytes and proves exactly one query instruction, no accidental passage prefix, 2xx and finite 1024d vectors. A literal backslash-n, duplicate instruction or wrong model is FAIL. Do not send the sidecar-only `mode` field to Ollama or claim ONNX equivalence from API success. Variant A is a hypothesis, not an accepted configuration.

2. **Actual SDK and API proof** (R1)
   **Given** the existing WDA/WSL Ollama model, the pinned 3.11 sidecar reference and synthetic query and passage texts
   **When** an isolated test sends real OpenAI SDK calls, then QA Hindsight sends query, passage, batch, startup/preflight, and tenant-override cases
   **Then** the selected endpoint receives the expected model and exact prepared bytes for every case; each returns 2xx rather than 422/400 and finite 1024d vectors. Record whether the endpoint was Ollama or the pinned sidecar, and compare the Ollama candidate against the frozen ONNX reference without treating synthetic parity as stored-vector compatibility. Mock-only or single-request evidence is insufficient. If variant A fails any case, implement typed adapter variant B in Hindsight QA code and run the same suite.

3. **QA image and marker carryover** (R2)
   **Given** 3.1's accepted readiness/retry marker evidence
   **When** Codex selects the proven variant
   **Then** the tested QA API source/image digest and config hash are recorded, and its readiness/retry markers still match accepted behavior. A WSL source run with exact source SHA is sufficient to prove this story's local wire cases for config-only variant A; it cannot establish production image lineage, which remains a separate 3.1/3.12 gate. Variant B needs a newly built QA image. No production image or Compose is changed.

4. **Tracked evidence** (R1, R2)
   **Given** PASS, FAIL or BLOCKED
   **When** Codex reports to the Loop
   **Then** it creates and stages `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.14-wire-contract.json` outside its plan, with selected variant and endpoint, source/QA-image/model digests, config and synthetic request-byte hashes, observed model and no-double-prefix results for all five case types, HTTP codes, test/build exit codes, marker checks and limits. Record `mode` only where supported. It contains no input text, memory text, vectors, keys or raw Compose.

Verify: Run the isolated actual-SDK contract test and QA API query/passage, batch, startup and tenant-override probes against the selected local endpoint. Every case must exit 0 and show 2xx finite 1024d vectors with byte-level model/prefix evidence, supported mode evidence and no double prefix. The test database and processes must be unique to this run; do not use the shared system-test helper's default bank sweep. Variant A passes only if all checks pass; otherwise variant B must pass the same checks. `git status --short -- _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.14-wire-contract.json` shows an added/modified path. If neither variant passes, return BLOCKED with exact failing case; do not attempt 3.12. An Ollama PASS proves the local API wire contract only; production cutover and archived vector compatibility remain separate gates.

## Boundaries

- Must not change: production API/Compose, sidecar POC source, stored vectors, bank content, unrelated embedding providers or LLM/reranker settings.
- write_scope: QA embedding config and receipt for variant A; Hindsight API embedding integration, focused tests and QA image build only if variant B is needed. read_scope: pinned POC contract, Hindsight typed call sites/config, 3.1 marker evidence.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md
- prerequisite — story-capture-isolated-wsl-api-query-and-passage-through-ollama.md; expected receipt `../receipts/3.15-local-api-wire.json`

## Notes

- Source: Terra read-only inspection of POC `service/app.py`, live `/app/api/hindsight_api/engine/embeddings.py`, typed `encode_query`, and config support for `QUERY_PREFIX`, `PASSAGE_PREFIX`, `OPENAI_EXTRA_BODY`. The original 422/400 concern and variant A are source-based hypotheses; no actual SDK request had been observed at ticket writing.
- Risk: high because a healthy sidecar can still reject every Hindsight request. Additional check: capture both observed request modes at the sidecar boundary, not only API status codes.
