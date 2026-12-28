---
title: 'Prove the Hindsight-to-Qwen wire contract'
type: 'chore'
ticket: '14'
created: '2026-12-28'
status: blocked
blocked_reason: "The dev attempt ended after the direct SDK probe; none of the five isolated QA API cases ran. The run is being rearmed to execute those cases in WSL with the existing Ollama."
baseline_revision: '21581a37fca91efe2bdf201aa184e905257727a6'
route: 'oneshot'
route_source: 'auto'
risk: 'high'
review: ''
review_source: ''
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context: []
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Problem:** The proposed sidecar connection has not been proven through the actual SDK and isolated QA API, and a healthy endpoint alone does not establish wire compatibility.

**Approach:** Exercise config-only variant A with synthetic data against the already installed WDA/WSL Ollama `qwen3-embedding:0.6b` and a real isolated QA API; capture request-byte hashes and vector validity for query, passage, batch, startup/preflight and tenant override. Do not send the pinned sidecar's `mode` field to Ollama. If any case fails, diagnose and test typed adapter variant B within the ticket scope. Record redacted evidence, exact model digest, API source/image and config hashes, and marker carryover. Preserve the 3.1 lineage limitation and separate Ollama-vs-ONNX and archived-vector compatibility limits. Do not touch production, the POC source, stored vectors or unrelated providers.

**Continuation:** Preserve the existing redacted receipt as partial evidence; direct SDK and embedding-backend probes do not establish the QA API contract. Run query, passage, batch, startup/preflight, and tenant-override cases through a real isolated QA API with independent Ollama ingress capture, exact request-byte hashes, 2xx responses, and finite 1024-dimensional vectors. Use a permitted non-embedding tenant override and prove the Qwen model and prefix contract remains unchanged; do not assume embedding fields are tenant-overridable. Use the existing WSL API venv with current checkout source, not its divergent WSL source copy. Create a unique disposable pg0 instance/name and free port plus an empty scratch `.env`; do not run the shared system-test helper with its default bank sweep. Test only a synthetic bank and terminate only owned processes. Do not use occupied port 8888 or transfer a second model into WSL. If the harness needs a missing package, install only into the isolated QA venv after confirming the version from the project lock, or use an equivalent focused real-API probe.

**Next attempt priority:** The real SDK probe is already in the receipt. Start with the isolated QA API setup and the five unrun API cases; do not spend this attempt repeating direct SDK tests. On exit, write a terminal Auto Run Result and matching frontmatter (`done` only with all required evidence; otherwise `blocked` with the exact failed case and preserved partial receipt). Do not leave the plan at `in-progress`, which makes the Loop retry and request manual rollback without a useful decision.

Record exact QA API source SHA; build an image only if feasible in isolation and required by variant B. Verify readiness/retry marker carryover and retain the prior 3.1 FAIL_LINEAGE limitation until resolved by evidence. A source run does not establish image lineage. Use only disposable isolated QA resources. Evaluate variant A first; implement and retest variant B only after an actual variant A failure. Keep the existing production and data boundaries. Report Ollama wire PASS only for the endpoint actually tested; 3.13 stored-vector compatibility and production cutover remain separate gates.

</intent-contract>

## Implementation Notes

2026-12-28: Resumed with existing staged receipt and story changes preserved. WSL reached the existing Windows Ollama endpoint and the actual OpenAI SDK returned finite 1024-dimensional vectors for synthetic query, passage and batch. Added redacted hashes and model digest to the receipt. This is partial direct-SDK evidence only; independent ingress capture, the five isolated QA API cases, marker carryover and verification remain outstanding. ArchSteer health failed on a permission-denied pytest cache warning; the saved graph was not used. NotebookLM project is unmapped.

Oneshot: the expected tracked deliverable for variant A is one receipt; tests and configuration are isolated. Variant B requires reassessment if implementation expands.

## Plan Change Log

## Review Triage Log

## Verification

Verify the actual SDK and QA API against WDA/WSL Ollama for every required case; require successful HTTP responses and finite 1024-dimensional vectors, expected model ID and exact prefix hashes. Record sidecar `mode` as not applicable to Ollama and keep the frozen ONNX reference comparison distinct. Verify marker carryover against 3.1. Parse and stage the redacted receipt, which must distinguish observed evidence from untested cases and retain the image-lineage limitation.



## Auto Run Result

Status: blocked. Direct SDK probes passed; isolated QA API and ingress verification remain outstanding. No variant selected. This terminal result records the actual incomplete attempt so the existing Loop can rearm it for the five QA cases.
