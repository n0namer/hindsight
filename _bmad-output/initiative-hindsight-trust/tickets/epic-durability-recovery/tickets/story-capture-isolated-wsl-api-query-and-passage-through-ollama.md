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

Independently verify the existing staged v2 local API tracer evidence for 3.14. Do not start Hindsight, pg0, a proxy, Ollama or the harness again. Keep the original v1 and v2 receipts marked BLOCKED; write a separate verifier addendum with a narrow verdict for 3.15. This changes acceptance interpretation after a capture defect, not the recorded history.

## Requirements

1. **Immutable inputs and field provenance** (R1, R2)
   **Given** staged `../receipts/3.15-local-api-wire-v2.json`, preserved `../receipts/3.15-local-api-wire.json`, and `/tmp/wire315-harness-v2.py`
   **When** the verifier checks the staged v2 receipt and harness SHA-256 `2e2f705725c4c675569c6846455272b6a249a4a2d53508f29546327224ebcea0`
   **Then** the addendum records their hashes, source SHA `b3f6d41c2ffcb2eb1ff01a68eb1d293e92fe4912`, model digest `ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d`, configuration hash and limits. It confirms from harness code that `list_id_sha256` and `list_document_sha256` come from `items[0]` in the list response and `recall_id_sha256` and `recall_document_sha256` come from `results[i]` in the recall response. The earlier auxiliary `matching_memory` boolean is not the identity proof; separately saved hashes and both equality checks are.

2. **Captured bytes and prefix inference** (R1)
   **Given** the synthetic passage, query and query prefix in the v2 replay fixture
   **When** the verifier recomputes SHA-256 of the exact plain passage and of the real-LF prefix plus query, and compares them with the independently captured decoded input hashes
   **Then** the retain hash matches the plain passage and the recall hash matches the once-prefixed query; expected and observed body/input hashes, model, mode absence and query real-LF predicates agree. The harness wrote `passage_prefix_occurrences=[0]` as a constant, so that field must not be cited as measured evidence. Equality of the complete captured passage input hash to the exact plain fixture is the no-added-prefix proof, subject to SHA-256 collision assumptions.

3. **Run ownership, responses and cleanup** (R1, R2)
   **Given** the v2 receipt and harness source
   **When** the verifier checks the execution order and recorded observations without executing a new request
   **Then** API/proxy/pg0 PID-to-listener records with process commands, addresses, ports and pg0 directory precede `window='retain'`; retain, list and recall are HTTP 200; retain and recall embedding captures are upstream HTTP 200 with one finite 1024d vector each; and the same three run-owned PIDs and listener ports are absent/closed after cleanup. Record exact fields, any fresh read-only PID/port check and exit codes. A boolean listener flag alone is insufficient.

4. **Separate verdict and handoff** (R1, R2)
   **Given** the two original BLOCKED receipts
   **When** the verifier finishes the read-only review
   **Then** it creates and stages only `../receipts/3.15-local-api-wire-v2-verifier-addendum.json`, with each check's source field, recomputation, verdict and limitation. It preserves both original receipts and the harness. `PASS_NARROW` means only the isolated retain/list/recall query/passage tracer is accepted for matching source, model and config; it does not close 3.14 batch/startup/tenant/variant, 3.13 stored-vector compatibility or 3.12 production cutover. Missing evidence is BLOCKED with an exact field, not a third run.

Verify: Review the staged v2 blob and matching harness source, recompute fixture and identity hash relations, inspect pre-request PID ownership, upstream finite1024 records and post-stop checks, and parse the staged addendum. `git status --short -- _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.15-local-api-wire-v2-verifier-addendum.json` must show a new staged path. No API/harness execution or modification of v1/v2 receipts passes this story.

## Boundaries

- write_scope: `../receipts/3.15-local-api-wire-v2-verifier-addendum.json` only; read_scope: staged v1/v2 receipts, saved harness source, 3.14 partial evidence, optional read-only PID/port state.
- Must not change: application source, harness, original receipts/plans, shared venv, API/proxy/pg0, Ollama, VPS, production, banks or vectors.

## References

- parent — `../epic-durability-recovery.md`
- prior evidence — `../receipts/3.15-local-api-wire.json` (v1 BLOCKED); `../receipts/3.15-local-api-wire-v2.json` (v2 original BLOCKED)
- handoff — `story-prove-the-hindsight-to-qwen-query-and-passage-wire-contract.md` and `../receipts/3.14-wire-contract.json`

## Notes

- Decision 2026-12-28: one bounded execution per corrected harness version. v1 and v2 have already run; this step reviews saved evidence and must not run a third test.
- Assumption: complete captured input SHA-256 equality can establish exact synthetic passage bytes despite a constant zero prefix counter; the addendum must state that basis and its limit.
- NotebookLM mapping is unavailable. HKM is not used for this memory lookup.