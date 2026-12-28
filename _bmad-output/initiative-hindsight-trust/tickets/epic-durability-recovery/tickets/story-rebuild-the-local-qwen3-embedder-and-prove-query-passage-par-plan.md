---
title: 'Rebuild the local Qwen3 embedder and prove query/passage parity in QA'
type: 'feature'
ticket: '11'
created: '2026-12-28'
status: 'built'
baseline_revision: 'a04b2e2e6e6eec07798ae23def97ce082c6ec0e8'
route: 'full'
route_source: 'auto'
risk: 'high'
review: 'thorough'
review_source: 'pinned'
lenses_ran: [blind-hunter, edge-case-hunter, verification-gap, intent-alignment]
review_loop_iteration: 0
followup_review_recommended: true
context: []
warnings: []
deferred:
  - summary: >-
      Pre-run fingerprints for production Compose and stored bank/vector content were unavailable, so unchanged content cannot be proven from before-and-after hashes.
    evidence: |-
      The API container ID and image match the pre-run readback, its provider remains OpenAI at PlusVibe, and the isolated QA commands made no database or deployment calls. No pre-run Compose-file or database content hash was captured; a content comparison would need that earlier evidence.
    location: >-
      /opt/data/hindsight-embedder-poc/service/qa-artifacts/verification.json
    severity: 'high (unverified)'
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
- `/opt/data/hindsight-embedder-poc/models--Qdrant--Qwen3-Embedding-0.6B-onnx/snapshots/af95f2c416ffe9379369ad64f9113e865db6112c/` — cached model; ONNX SHA-256 `b39d0623bfc7d2dfc2dcc0d32152c5c5b8d61e9e74679e8222dcce5cf32486b9`, tokenizer SHA-256 `def76fb086971c7867b829c23a26261e38d9d74e02139253b38aeb9df8b4b50a` (verified cache digest; corrected an earlier transcription in this plan).
- `hindsight-api-slim/hindsight_api/engine/embeddings.py` — live OpenAI provider request contract; preserve untouched. Query/passage distinction needs an explicit QA sidecar mode.
- Hermes `main/t_c95b2ea8`, `main/t_ee6684ac` — record missing historical baseline and passage-only POC; no prior digest or lock recovered.

## Tasks & Acceptance

**Execution:**
- [x] `/opt/data/hindsight-embedder-poc/service` — version the original files, pin the base image, dependency graph, model revision/checksums, and offline model staging; make the clean checkout build repeatable.
- [x] `/opt/data/hindsight-embedder-poc/service/app.py` — expose explicit query/passage QA modes with validation; retain the OpenAI-shaped response contract.
- [x] `/opt/data/hindsight-embedder-poc/service/qa/` — generate an independent pinned reference before candidate execution, record exact input text/hashes, preprocessing, model provenance and vectors, and compare each mode with the predeclared tolerance. Cover matrix error paths.
- [x] `/opt/data/hindsight-embedder-poc/service/qa-artifacts/` — save redacted machine-readable results, two-run evidence, commands, exit codes and image digest; commit source and lockfiles, not large model blobs or sensitive data.

**Acceptance Criteria:**
- Given a clean checkout and the recorded model cache, when the documented locked build runs, then it emits an immutable image digest and starts without an unpinned dependency or model download.
- Given a pinned independent reference and fixed inputs, when the rebuilt image embeds explicit query and passage cases, then each mode passes its own predeclared tolerance and all vectors are finite and 1024-dimensional.
- Given missing reference evidence or a failed comparison, when QA runs, then its machine-readable result is BLOCKED or FAIL and never PASS.
- Given the isolated build and QA run, when production state is read back, then Compose, API embedding configuration, stored vectors, bank content and live traffic routing remain unchanged.

## Implementation Notes

- The VPS service was not versioned at entry. Original files were committed as `084d682dd93f3dde6163c5af99351f5a27e3d7a8`; the independent reference was committed separately as `2be2b4566fb29c26204c4f1551906b5c23b16262` before candidate work.
- Candidate source commit: `ab7e7be8a262090c8e14d51f30dc55e8f3445f82`; two clean-checkout run artifacts and production readback: `1874dfde19099d18a71a0699c2b2b5e11b664844` under `/opt/data/hindsight-embedder-poc/service/qa-artifacts/`.
- Two clean checkout builds produced image digest `sha256:fa8f2f9bee42226f786524d8160d8fd4d1280889848828787f04530a8b14587f`; each parity report passed four explicit mode cases with 1024 finite values. Negative tests passed. Main-session repeat of `./build.sh && ./qa/run-parity.sh && ./qa/test-negative.sh` exited 0 with the same digest and four PASS cases.
- BuildKit attestation metadata initially made OCI index digests differ despite identical layers. Fixed `SOURCE_DATE_EPOCH` and `--provenance=false` gave matching image digests on the two clean checkouts.
- Production API container ID and image match pre-run readback; provider remains OpenAI at PlusVibe. No pre-run Compose or database fingerprints were captured, so unchanged bank/vector contents cannot be proven from hashes. QA commands did not use database writes or production deployment commands.
- After review fixes, two disposable clean checkouts of source `01bd3d71ec52f09bb96f05d7f34b7722e78356fa` each passed the locked build, parity, and negative commands. Exact clean-checkout receipts and the reconciled final report were committed as `fe2dd055b883034eb344f31e70d8900904a68bd5`; both checkouts were removed after verification.

## Plan Change Log

## Review Triage Log

### 2026-12-28 — Review pass
- verdicts: 18 findings — high 0, medium 9, low 5, false 2, maybe-false 2
- findings:
  - `[medium]` `[patch]` `qa/test-negative.sh` could hide a failed Python check behind `tee` — replaced the pipeline with captured output and propagated the Python exit status; injected exit 7 and negative suite passed.
  - `[medium]` `[patch]` `qa/reference.py` verified only two of five model files — it now verifies all five against `qa/model.sha256`; corrupt config was rejected before vector output.
  - `[medium]` `[patch]` `qa/parity.py` accepted digest-valid reference metadata for a different model — it now binds revision and five file hashes to policy and manifest; mismatch tests report BLOCKED.
  - `[medium]` `[patch]` `qa/run-parity.sh` could attribute an arbitrary `QA_IMAGE` to current source — removed the override and selected the current source-tagged image; absent image fails.
  - `[low]` `[patch]` `build.sh` could stamp edited build inputs with unchanged HEAD — added a dirty-input check before staging; focused dirty build was rejected.
  - `[low]` `[reject]` short fixtures do not test 32768-token truncation — the ticket requires parity on fixed inputs, and adding a maximum-length inference would add substantial QA cost without changing the evidenced four-case result.
  - `[medium]` `[patch]` single-input probes missed the batch query path — added a two-query request with index and vector comparison to reference and single-query results.
  - `[low]` `[patch]` unsupported model and whitespace-only input branches lacked probes — added both to the candidate HTTP rejection checks.
  - `[maybe-false]` `[defer]` unchanged production bank/vector contents cannot be proved from hashes — API ID/image matched preflight and QA had no DB writes, but no pre-run content fingerprints exist to settle this claim; recorded in `deferred`.
  - `[false]` `[reject]` candidate vectors were not archived — the ticket requires reference vectors and candidate per-case measurements, both present; the recorded image digest, source, inputs and reference permit re-execution.
  - `[medium]` `[patch]` malformed candidate HTTP JSON could escape without machine-readable FAIL — added candidate error handling and an HTTP-shaped array test that failed before the fix and passed afterward.
  - `[low]` `[patch]` finite values could overflow cosine arithmetic — arithmetic errors and nonfinite cosine now report FAIL; a finite-overflow negative case passed.
  - `[medium]` `[patch]` duplicate finding on the shell pipeline — the same exit-status repair and injected-exit check settle it.
  - `[medium]` `[patch]` duplicate finding on arbitrary `QA_IMAGE` attribution — current source-tagged image selection settles it.
  - `[low]` `[reject]` unbounded request size could exhaust the isolated sidecar — it is not routed to live traffic in this ticket; adding public validation limits would create a new service contract beyond the QA gate.
  - `[medium]` `[patch]` verification-gap lens found no two-query batch assertion — the added batch probe compares indices and both vectors to the pinned reference and singles.
  - `[false]` `[reject]` held-out retrieval is absent — the story places that check before production cutover; this ticket's acceptance is the isolated build and parity gate for 3.12.
  - `[maybe-false]` `[defer]` intent lens also noted missing before-and-after production content evidence — the same pre-run fingerprint gap leaves bank/vector invariance unprovable; one deferred item records the shared cause.

## Design Notes

The reference must be generated outside the candidate image from a separately pinned implementation. Preserve it and its provenance before building or invoking the candidate. A matching model file alone is insufficient without query/passage preprocessing evidence.

## Verification

**Commands:**
- `git -C /opt/data/hindsight-embedder-poc/service rev-parse HEAD` — full source revision recorded.
- `cd /opt/data/hindsight-embedder-poc/service && ./build.sh` — pinned image digest with verified cache and locked dependencies.
- `cd /opt/data/hindsight-embedder-poc/service && ./qa/run-parity.sh` — PASS with per-mode cases, input hashes, tolerance and dimension evidence; repeat with identical input hashes.
- `cd /opt/data/hindsight-embedder-poc/service && ./qa/test-negative.sh` — missing baseline reports BLOCKED; invalid vectors report FAIL.

## Auto Run Result

Status: built

The isolated VPS POC now has a committed, hash-locked build and explicit query and passage QA modes. A direct ONNX Runtime reference was pinned and committed before candidate work. Candidate source revision `01bd3d71ec52f09bb96f05d7f34b7722e78356fa`; final evidence revision `fe2dd055b883034eb344f31e70d8900904a68bd5`. No ticket status was marked done.

Changed files: `Dockerfile`, `requirements.in`, `requirements.lock`, `build.sh`, `.dockerignore`, `.gitignore`, and `README.md` pin and document the offline image; `app.py` provides explicit modes; `qa/reference.py`, `qa/reference.Dockerfile`, `qa/reference.lock`, `qa/model.sha256`, `qa/policy.json`, and `qa/cases.json` freeze the independent reference contract; `qa/parity.py`, `qa/run-parity.sh`, `qa/test-negative.sh`, and `qa/test_negative.py` verify parity and failure paths; `qa-artifacts/` contains the reference, two final reports, commands, exit codes and production readback.

Review: 18 findings were triaged. Six medium and three low root-cause entries were patched and focused-tested. Two false findings were rejected with reasons in the triage log, two low findings were rejected as outside useful QA scope, and two maybe-false observations share one deferred production-fingerprint item. The final HTTP malformed-response repair is in source revision `01bd3d71ec52f09bb96f05d7f34b7722e78356fa`.

Verification: two fresh clean checkouts of final source `01bd3d71ec52f09bb96f05d7f34b7722e78356fa` each ran `./build.sh`, `./qa/run-parity.sh`, and `./qa/test-negative.sh` with exit 0, as recorded in `qa-artifacts/clean-checkout-run-{1,2}.json`. Two independent main-session repeats also exited 0. Both final committed reports in `/opt/data/hindsight-embedder-poc/service/qa-artifacts/verification.json` show four PASS cases, finite 1024-dimensional vectors, identical input hashes, and per-case cosine at least 0.999 against reference SHA-256 `60359b563f2a0a6f4467fe0dae72d4c47a0ef66194dd3d69857c8863c3b58769`. The 10 negative checks passed. Both clean builds produced image digest `sha256:fa8f2f9bee42226f786524d8160d8fd4d1280889848828787f04530a8b14587f`; the QA container ran with no network. The production API container ID and image match pre-run readback, and its embedding provider remains PlusVibe.

Follow-up review recommended: true. Six medium review entries needed patches; the unverified risk is the lack of pre-run Compose and bank/vector content fingerprints. A follow-up reviewer should retain that limitation rather than infer unchanged data from a matching API container.

Residual limits: a before-and-after proof of stored bank/vector and Compose file content is unavailable because no pre-run fingerprint was captured. A held-out known-result retrieval remains the later pre-cutover gate described in the ticket notes. ArchSteer had no model for this worktree, so no fresh architecture conformance verdict was available.
