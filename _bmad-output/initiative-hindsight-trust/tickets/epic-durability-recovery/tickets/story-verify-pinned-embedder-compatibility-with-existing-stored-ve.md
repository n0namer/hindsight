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

## Notes

- Source: Terra read-only DB inventory confirmed the named canary id and text marker, but did not establish its vector provenance or a comparison threshold. The 3.11 POC report is `PASS_WITH_PRODUCTION_DATA_LIMIT`.
- Open question: Which recorded model/prefix provenance and independent numeric tolerance govern this stored vector? If absent, return BLOCKED with the exact missing fields to the controller.
- Risk: high because one successful canary does not establish compatibility of every stored memory. Additional check: keep this sampling limit explicit in the receipt and 3.12 gate.
