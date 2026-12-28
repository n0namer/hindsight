---
id: 14
type: story
title: "Prove the Hindsight-to-Qwen query and passage wire contract"
parent: epic-durability-recovery
covers: [R1, R2]
after: [11]
refined: true
hitl: false
risk: high
---

# Prove the Hindsight-to-Qwen query and passage wire contract

## Description

Prove a safe Hindsight-to-sidecar contract with the actual OpenAI SDK and QA API using synthetic text. Try the supported config-only path first; use a typed adapter in a QA API image only if the config path fails. Production and POC sidecar source remain unchanged.

## Requirements

1. **Evaluate config-only variant A** (R1)
   **Given** POC `service/app.py` requires `mode=query|passage` and model `Qwen/Qwen3-Embedding-0.6B-Q`; Hindsight has typed `encode_query`, document/default embedding, `QUERY_PREFIX`, `PASSAGE_PREFIX`, and `OPENAI_EXTRA_BODY`
   **When** Codex tests exact model `Qwen/Qwen3-Embedding-0.6B-Q`, static `OPENAI_EXTRA_BODY={"mode":"passage"}`, an empty passage prefix, and query prefix `Instruct: Retrieve relevant passages for the given query.` followed by a real LF and `Query: `
   **Then** it records the actual request bytes and proves the prepared query text is embedded exactly once under passage mode and is equivalent to the intended query behavior. The value containing a literal backslash-n, duplicated instruction, wrong model, or accidental passage prefix is FAIL. Variant A is a hypothesis, not an accepted configuration.

2. **Actual SDK and API proof** (R1)
   **Given** the pinned 3.11 sidecar image and synthetic query and passage texts
   **When** an isolated test sends real OpenAI SDK calls, then QA Hindsight sends query, passage, batch, startup/preflight, and tenant-override cases
   **Then** the sidecar receives the expected model, mode and exact prepared bytes for every case; each returns 2xx rather than 422/400 and finite 1024d vectors. Mock-only or single-request evidence is insufficient. If variant A fails any case, implement typed adapter variant B in Hindsight QA code and run the same suite.

3. **QA image and marker carryover** (R2)
   **Given** 3.1's accepted readiness/retry marker evidence
   **When** Codex selects the proven variant
   **Then** the tested QA API image digest and config hash are recorded, and its readiness/retry markers still match accepted behavior. Variant A may reuse the verified current image; variant B needs a newly built QA image. No production image or Compose is changed.

4. **Tracked evidence** (R1, R2)
   **Given** PASS, FAIL or BLOCKED
   **When** Codex reports to the Loop
   **Then** it creates and stages `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.14-wire-contract.json` outside its plan, with selected variant, source/QA-image/sidecar digests, config and synthetic request-byte hashes, observed model/mode and no-double-prefix results for all five case types, HTTP codes, test/build exit codes, marker checks and limits. It contains no input text, memory text, vectors, keys or raw Compose.

Verify: Run the isolated actual-SDK contract test and QA API query/passage, batch, startup and tenant-override probes against the pinned sidecar. Every case must exit 0 and show 2xx finite 1024d vectors with byte-level model/mode/prefix evidence and no double prefix. Variant A passes only if all checks pass; otherwise variant B must pass the same checks. `git status --short -- _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.14-wire-contract.json` shows an added/modified path. If neither variant passes, return BLOCKED with exact failing case; do not attempt 3.12.

## Boundaries

- Must not change: production API/Compose, sidecar POC source, stored vectors, bank content, unrelated embedding providers or LLM/reranker settings.
- write_scope: QA embedding config and receipt for variant A; Hindsight API embedding integration, focused tests and QA image build only if variant B is needed. read_scope: pinned POC contract, Hindsight typed call sites/config, 3.1 marker evidence.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md

## Notes

- Source: Terra read-only inspection of POC `service/app.py`, live `/app/api/hindsight_api/engine/embeddings.py`, typed `encode_query`, and config support for `QUERY_PREFIX`, `PASSAGE_PREFIX`, `OPENAI_EXTRA_BODY`. The original 422/400 concern and variant A are source-based hypotheses; no actual SDK request had been observed at ticket writing.
- Risk: high because a healthy sidecar can still reject every Hindsight request. Additional check: capture both observed request modes at the sidecar boundary, not only API status codes.
