---
id: 13
type: story
title: "Verify pinned embedder compatibility with existing stored vectors"
parent: epic-durability-recovery
covers: [R1]
after: [11]
refined: true
hitl: false
risk: high
---

# Verify pinned embedder compatibility with existing stored vectors

## Description

Read-only compatibility gate for one existing synthetic canary vector in the production Hermes bank. Compare the pinned 3.11 sidecar with that vector and test the known query without retain, re-embed or configuration changes. This proves only the selected canary, not every stored vector.

## Requirements

1. **Stored-vector provenance** (R1)
   **Given** the existing `hermes` bank canary in project `hindsight-engine-qa`, memory id `0cba2136-3cfe-4b20-827b-d40f79cd7459`, and query marker `BRM-20261221-B1`
   **When** Codex reads its source text and stored vector through a bounded read-only route
   **Then** it records the vector's source/model revision, embedding mode and preprocessing/prefix provenance, creation snapshot, 1024 dimensions and finite values, or returns BLOCKED naming the missing provenance. The text and vector remain outside the repo.

2. **Predeclared comparison rule** (R1)
   **Given** provenance and the pinned sidecar digest from 3.11
   **When** Codex locates an archived comparison tolerance or derives a justified numeric error budget independent of the candidate result
   **Then** it records the threshold, metric, source and timestamp before computing candidate similarity. If no defensible threshold exists, it returns BLOCKED and asks the controller for the missing decision; it does not invent a number or treat historical aggregate cosine as the threshold.

3. **Passage and query check** (R1)
   **Given** the fixed rule and exact original canary text
   **When** Codex requests passage and query embeddings from the pinned sidecar and runs a bounded read-only nearest-neighbor query against existing vectors
   **Then** both vectors are finite 1024d, passage similarity meets the predeclared rule, and the known memory id is returned for the marker query. A measured miss is FAIL; missing baseline/provenance is BLOCKED. No retain or re-embed occurs.

4. **Tracked evidence** (R1)
   **Given** any PASS, FAIL or BLOCKED result
   **When** the worker reports to the Loop
   **Then** it creates and stages `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.13-stored-vector-compat.json` outside its plan, with 3.11 receipt/source/image IDs, case and memory-id hashes, provenance and threshold source, metric/result, query outcome, read-only command exit codes and limits. It contains no memory text, vectors, credentials or raw configuration.

Verify: The staged repo receipt and protected read-only QA log agree on the same canary hashes, source/image digest, pre-comparison threshold timestamp, 1024d checks and PASS/FAIL/BLOCKED result. `git status --short -- _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.13-stored-vector-compat.json` shows an added/modified path. PASS requires every check above; a lone successful search or technical QA receipt cannot substitute for stored-vector provenance.

## Boundaries

- Must not change: production API/Compose, database rows/vectors, bank content, sidecar image or provider settings.
- write_scope: redacted repo receipt named above only; read_scope: 3.11 receipt, pinned sidecar, synthetic canary text/vector metadata and read-only retrieval.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md


## Focused recovery after accepted 3.20/3.21

The prior 3.13 receipt remains the historical BLOCKED observation; it inspected the ticket, technical QA receipt, strict host identity and artifact filenames only. A second bounded investigation is now justified: direct `get_memory` confirmed the canary ID and empty metadata (no model field). Direct Hindsight recall on 2026-12-29 returned this ID at rank 2 under `project:hindsight-engine-qa` with `all_strict` and 2000 tokens; the actual HKM CLI/MCP returned it at rank 2 as well (3.21). Those are functional baseline observations, not proof of vector lineage. The current model readback from 3.21 is qwen3-embedding-0.6b via PlusVibe, with no explicit dimension/prefix override; it does not establish historical creation provenance.

Use the existing authorized VPS read-only route with exact host identity, bounded execution, and the selected synthetic canary only. If available, query the actual vector column metadata and row via the documented QA DB route inside a transaction marked READ ONLY (statement timeout, rollback): determine actual table/schema, `format_type`, `col_description`, actual `vector_dims`, non-null and finite/vector norm checks, and creation timestamp or available audit reference for this ID/bank. Never print raw vector, memory text, credentials, or raw environment. The local API `admin/reembed.py::_column_model` uses `pg_catalog.col_description` on the embedding column to record provider/model/dimension when a reembed migration happened; presence or absence is evidence, not automatically a revision. The direct get-memory metadata has no embedding keys. Check only bounded existing model/POC QA or deployment-history references that can connect the canary creation time to exact model revision/mode/prefix (e.g. allowlisted historical configuration values and artifact hashes). Do not use a raw secret-bearing backup dump, reembed, or write any table/bank setting.

If historical provenance and an independent pre-comparison threshold are established, run the original passage/query check as specified. Otherwise keep the original 3.13 gate BLOCKED and deliver a concrete controller decision for a narrowed, reversible **retrieval canary only**: observed current known-ID baseline rank 2; predeclare fixed marker, strict project scope, budget/top-K, expected ID in top 5 and no forbidden project/untagged IDs; require direct and actual HKM route observations, same stored-vector fingerprints/read-only count, protected backup/read-back/rollback gate before any future switch, and immediate rollback if the canary or provider/routing checks fail. Explicitly state this does not prove stored-vector parity or authorize a production switch and cannot silently turn 3.13 PASS. If retrieval trace is available, separate semantic vector participation from lexical/hybrid recall; do not infer vector compatibility from a successful lexical query. Report exactly which provenance fields remain missing and the minimum decision needed. No new data, no production configuration change, no subagents.

## Notes

- Source: Terra read-only DB inventory confirmed the named canary id and text marker, but did not establish its vector provenance or a comparison threshold. The 3.11 POC report is `PASS_WITH_PRODUCTION_DATA_LIMIT`.
- Open question: Which recorded model/prefix provenance and independent numeric tolerance govern this stored vector? If absent, return BLOCKED with the exact missing fields to the controller.
- Risk: high because one successful canary does not establish compatibility of every stored memory. Additional check: keep this sampling limit explicit in the receipt and 3.12 gate.
