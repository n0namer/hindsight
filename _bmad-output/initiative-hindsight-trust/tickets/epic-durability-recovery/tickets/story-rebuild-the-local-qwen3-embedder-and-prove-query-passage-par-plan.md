---
title: 'Rebuild the local Qwen3 embedder and prove query/passage parity in QA'
type: 'feature'
ticket: '11'
created: '2026-12-28'
status: 'in-progress'
baseline_revision: 'a04b2e2e6e6eec07798ae23def97ce082c6ec0e8'
route: 'full'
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

**Problem:** The VPS Qwen3 INT8 proof of concept is unversioned, downloads unpinned dependencies, and embeds every request as a passage. The past aggregate cosine result has no saved inputs or vectors and cannot prove query or passage parity.

**Approach:** Pin the isolated service build and exact cached model, create a separately pinned reference run with recorded inputs and vectors before testing the candidate image, and publish repeatable per-mode QA evidence. Keep the live PlusVibe path untouched.

## Boundaries & Constraints

**Always:** Work only under `/opt/data/hindsight-embedder-poc/service` and isolated QA artifacts. Record original source hashes, full source commit, model revision and verified model checksums. Set the comparison tolerance before generating candidate results: cosine similarity at least 0.999 per case, with finite 1024-dimensional vectors. Run the clean-checkout build and parity command twice.

**Never:** Change production Compose, API embedding settings, live traffic, database vectors, bank content, or other providers. Do not treat stored production vectors or the historical 0.99946 aggregate as an independent baseline. Do not infer input mode from text.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Query and passage | Fixed text with explicit mode | Corresponding mode-specific 1024d vector and per-case comparison | Fail on a wrong mode or out-of-tolerance vector |
| Baseline absent | No independently recorded reference | Machine-readable BLOCKED with missing provenance | Never report PASS |
| Invalid output | NaN, infinity, or wrong dimension | Machine-readable FAIL naming the case | Never report PASS |
| Offline start | Built image with pinned model | Health and embedding endpoint start without model download | Fail on missing or altered model |

</intent-contract>

## Code Map

- `/opt/data/hindsight-embedder-poc/service/Dockerfile` — currently unpinned `python:3.12-slim` and unpinned pip install; original SHA-256 `6daac2f0e7764cacd26eea043d8c8c27f36c076f74dd80a23d544f8df975492e`.
- `/opt/data/hindsight-embedder-poc/service/app.py` — current `model.embed()` passage-only endpoint; original SHA-256 `a085b99cdc0036d6ed141288f31d828072b54b53661db674b4583a68c53a593f`.
- `/opt/data/hindsight-embedder-poc/models--Qdrant--Qwen3-Embedding-0.6B-onnx/snapshots/af95f2c416ffe9379369ad64f9113e865db6112c/` — cached model; ONNX SHA-256 `b39d0623bfc7d2dfc2dcc0d32152c5c5b8d61e9e74679e8222dcce5cf32486b9`, tokenizer SHA-256 `def76fb086971c7867b829c23a26261e38d9d74e02139253b38aeb8df8b4b50a` (verified cache digest; story text omits a character).
- `hindsight-api-slim/hindsight_api/engine/embeddings.py` — live OpenAI provider request contract; preserve untouched. Query/passage distinction needs an explicit QA sidecar mode.
- Hermes `main/t_c95b2ea8`, `main/t_ee6684ac` — record missing historical baseline and passage-only POC; no prior digest or lock recovered.

## Tasks & Acceptance

**Execution:**
- [ ] `/opt/data/hindsight-embedder-poc/service` — version the original files, pin the base image, dependency graph, model revision/checksums, and offline model staging; make the clean checkout build repeatable.
- [ ] `/opt/data/hindsight-embedder-poc/service/app.py` — expose explicit query/passage QA modes with validation; retain the OpenAI-shaped response contract.
- [ ] `/opt/data/hindsight-embedder-poc/service/qa/` — generate an independent pinned reference before candidate execution, record exact input text/hashes, preprocessing, model provenance and vectors, and compare each mode with the predeclared tolerance. Cover matrix error paths.
- [ ] `/opt/data/hindsight-embedder-poc/service/qa-artifacts/` — save redacted machine-readable results, two-run evidence, commands, exit codes and image digest; commit source and lockfiles, not large model blobs or sensitive data.

**Acceptance Criteria:**
- Given a clean checkout and the recorded model cache, when the documented locked build runs, then it emits an immutable image digest and starts without an unpinned dependency or model download.
- Given a pinned independent reference and fixed inputs, when the rebuilt image embeds explicit query and passage cases, then each mode passes its own predeclared tolerance and all vectors are finite and 1024-dimensional.
- Given missing reference evidence or a failed comparison, when QA runs, then its machine-readable result is BLOCKED or FAIL and never PASS.
- Given the isolated build and QA run, when production state is read back, then Compose, API embedding configuration, stored vectors, bank content and live traffic routing remain unchanged.

## Implementation Notes

## Plan Change Log

## Review Triage Log

## Design Notes

The reference must be generated outside the candidate image from a separately pinned implementation. Preserve it and its provenance before building or invoking the candidate. A matching model file alone is insufficient without query/passage preprocessing evidence.

## Verification

**Commands:**
- `git -C /opt/data/hindsight-embedder-poc/service rev-parse HEAD` — full source revision recorded.
- `cd /opt/data/hindsight-embedder-poc/service && ./build.sh` — pinned image digest with verified cache and locked dependencies.
- `cd /opt/data/hindsight-embedder-poc/service && ./qa/run-parity.sh` — PASS with per-mode cases, input hashes, tolerance and dimension evidence; repeat with identical input hashes.
- `cd /opt/data/hindsight-embedder-poc/service && ./qa/test-negative.sh` — missing baseline reports BLOCKED; invalid vectors report FAIL.
