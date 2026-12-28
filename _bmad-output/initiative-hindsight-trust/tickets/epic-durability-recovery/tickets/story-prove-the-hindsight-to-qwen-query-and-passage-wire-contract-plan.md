---
title: 'Prove the Hindsight-to-Qwen wire contract'
type: 'chore'
ticket: '14'
created: '2026-12-28'
status: ready-for-dev
baseline_revision: 16128daeb1a09db00742f30cb073711a331053cb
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

**Problem:** The earlier 3.14 receipts are BLOCKED. Reviewed 3.15 addendum proves only synthetic query/passage on its pinned context. Terra found that startup needs dimensions unset, and recovery needs controlled backend-down through a proxy. Those are different configuration/state cases from batch and tenant.

**Approach:** Resume paused Codex Loop run 20261228-181917-f2e5 for one 5–30 minute isolated batch and tenant QA unit. Do not repeat 3.15 query/passage, SDK or liveness on a matched context. Stage a versioned v2 redacted receipt and seek independent review. The previous `3.14-batch-tenant.json` remains BLOCKED and unchanged; its old harness used distinct document IDs and an incomplete tenant body oracle. This unit can return PASS_BATCH_TENANT only; it cannot select full variant A. Controller must add 3.16 after 3.14 for startup test, backend-down recovery ping and final variant decision, and make 3.12 depend on 3.16.

## Boundaries

**Always:** Use only a disposable synthetic bank, unique pg0 identity and data directory, fresh empty .env, sanitized environment, run-owned API/proxy/pg0 processes and distinct free loopback ports. Match the relevant API source tree/import path, model endpoint/digest and normalized embedding config to 3.15 addendum before reusing its proof. Pin Ollama qwen3-embedding:0.6b digest ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d. 3.15 baseline config hash is fc99e0573afc9034065b6df59e0a906de5e024909802eef475e7b93187fd967b.

**Never:** Use VPS or production, an existing bank, shared helper bank sweep or default port 8888. Do not edit API source, model, prior receipts or raw Compose. The corrected attempt is one new 5–30 minute run, not a rewrite or retry of the old receipt. Do not run dimensions-unset startup test or backend-down recovery ping in this unit. Do not label tenant full-config hash as the baseline hash. No adapter B work without an observed A failure and a separate scoped decision.

## Requirements and acceptance

1. **Reuse decision.** Read 3.15 PASS_NARROW addendum and its v2 source receipt. Record source tree/import path, model endpoint/digest and embedding config field/hash comparisons before requests. Ticket-only HEAD changes require identical relevant source tree hash. On mismatch, return exact BLOCKED or repeat query/passage in the same bounded setup only if safe and within 30 minutes. The tenant extension requires its own full-config hash plus an unchanged embedding-field subset comparison.
2. **Batch v2.** Old harness `/tmp/wire314-harness.py` SHA-256 `c537484574361b0f955b8beecd3849d5cc7b35f636cfffc554499802d14d4701` used two different document IDs; `memory_engine.py:7563-7590` groups by document ID. Check `orchestrator.py:3039-3046` and `embedding_coalescer.py:134-143,169-216`, then send one real API retain with two distinct synthetic chunks/items under one document ID. Count only one captured upstream /v1/embeddings ingress with >=2 ordered inputs as batch. Predeclare hashes for exact ordered inputs and the exact configured SDK JSON body including `model`, `input`, `dimensions=1024`, `encoding_format=base64` and actual key order. Independently compare observed input/body SHA-256, 2xx Hindsight/upstream statuses, actual model, mode_present=false, measured prefix/LF predicates and finite 1024d vector for each input. Two singleton ingresses are BLOCKED harness nonproof, not variant-A FAIL.

3. **Tenant override v2.** Use source-confirmed `main.py:374-378` loader `HINDSIGHT_API_TENANT_EXTENSION=module:Class`; scratch `DefaultTenantExtension.get_tenant_config` returns `{'recall_max_tokens': 777}`. GET /v1/default/banks/<synthetic>/config must show 777 versus source default 2048. Synthetic tenant-context recall or equivalent real API embedding must show independently captured input/body hashes, both HTTP legs 2xx, finite1024 and unchanged model/prefix and embedding fields. Correct the oracle: configured SDK sends `model`, `input`, `dimensions=1024`, `encoding_format=base64` in its actual key order. Old observed body SHA-256 `331f2e3bbe4b76cac19abba204a38f1e6cd4fbe93ad7a8d6bc09632f1f8dc05b` matched 3.15 SDK form; old expected value omitted dimensions/encoding. Compare actual v2 bytes, not a hard-coded old hash.

4. **Ownership and artifact.** Before first data-bearing request save API/proxy/pg0 PID-to-command/listener/port mapping and pg0 data directory. After stop prove the same PIDs absent and ports closed, with commands and exit codes. Stage new ../receipts/3.14-batch-tenant-v2.json containing source/model/baseline and tenant config hashes, harness version/hash, actual body fields/key order, case hashes/statuses/dimensions/prefix predicates, override/default/effective values, cleanup, exact PASS_BATCH_TENANT/FAIL/BLOCKED and limits. No raw text, bodies, vectors, credentials or Compose. Preserve historical BLOCKED receipts, including 3.14-batch-tenant.json.

## Completion criteria

Narrow PASS_BATCH_TENANT requires both cases, ownership/cleanup, staged redacted receipt and independent review. Otherwise return exact failure/blocker. This result is neither final variant A selection nor 3.12 cutover permission. 3.1 image lineage and 3.13 stored-vector compatibility are separate. Stop at 30 minutes.

</intent-contract>

## Code Map

- hindsight-api-slim/hindsight_api/main.py, config.py, engine/embeddings.py, tenant-config route: read for current source; no source edit.
- ../receipts/3.15-local-api-wire-v2-verifier-addendum.json and v2 source receipt: read-only accepted narrow query/passage baseline.
- ../receipts/3.14-wire-contract.json, ../receipts/3.14-local-api-remaining.json and ../receipts/3.14-batch-tenant.json: historical BLOCKED, read-only.
- ../receipts/3.14-batch-tenant-v2.json: new redacted output only.

## Tasks & Acceptance

- [ ] Reconcile 3.15 source/model/config and record reuse decision; record distinct tenant full-config hash and unchanged embedding fields.
- [ ] Start isolated disposable API/proxy/pg0 with PID listeners recorded before requests; send two distinct same-document chunks/items through one retain; accept batch only on one real ingress >=2, then run one source-confirmed tenant override test.
- [ ] Record independent ingress hashes, 2xx/finite1024, model/mode/prefix predicates, GET effective 777 versus default 2048, response and cleanup exit codes.
- [ ] Stage 3.14-batch-tenant-v2.json, check redaction, obtain independent review. Leave old receipts and run history unchanged.

## Implementation Notes

- A changed tenant extension alters full config; compare embedding-relevant values instead of claiming identical full hash. 3.15 reuse applies only to its matching baseline source/model/embedding config.
- Startup test requires HINDSIGHT_API_EMBEDDINGS_OPENAI_DIMENSIONS unset; setting dimensions=1024 skips that probe. Recovery ping needs controlled backend-down through the run-owned proxy. Proposed 3.16 owns these distinct cases and final A/B decision.
- If the exact extension import or GET route is unverified in current source, make a short read-only check before requests and return BLOCKED on mismatch. Never guess a production override.

## Plan Change Log

- 2026-12-28: original 3.14 run stopped with direct SDK/backend evidence and no QA API cases; receipt remains BLOCKED.
- 2026-12-28: 3.15 independently reviewed PASS_NARROW addendum accepted for matching query/passage only.
- 2026-12-28: split remaining QA at config/state boundary. 3.14 narrowed to batch+tenant. Proposed 3.16 owns startup test, backend-down recovery ping and final variant decision; controller must add its ticket and 3.12 dependency before dispatch. No new implementation evidence claimed.

- 2026-12-28: staged first batch+tenant receipt remains BLOCKED. Terra traced singleton ingresses to distinct document IDs and tenant body mismatch to omitted dimensions/encoding in the oracle. Authorized one corrected v2 attempt with same-document distinct chunks and exact SDK serialization; neither old observation is variant-A provider failure. Preserve 3.16/3.12 gates.

## Review Triage Log

- Reviewer checks corrected harness document grouping and SDK body oracle, actual source/model/config reuse decision, separate tenant hash, one batch ingress count, effective tenant override, embedding invariance and PID/port cleanup. Do not infer startup/recovery or production parity.

## Verification

- Verify relevant API source tree/import path, model digest/endpoint and baseline embedding config against 3.15; verify distinct tenant full-config hash and unchanged embedding subset.
- Verify predeclared exact SDK body bytes/field order against independent batch and tenant ingress hashes, per-case HTTP legs 2xx, actual model/mode/prefix predicates and finite 1024d per input. Verify GET effective 777, source default 2048 and no embedding override.
- Verify run-owned pre-request PID listeners and post-stop absence/closed ports with exit codes; inspect redacted staged 3.14-batch-tenant-v2.json and git diff --cached --check. Review exclusions and exact verdict.
## Auto Run Result — historical partial attempt

- Status: blocked. The existing 3.14 partial receipt records direct SDK query/passage/batch finite 1024d evidence and source-marker readback, but QA API cases were not completed in that attempt. It remains unchanged and is not a full wire PASS.
- 3.15 later supplied an independently reviewed narrow query/passage tracer for source/model/config in its addendum. Batch, startup/preflight, tenant override and final variant decision remain open pending the new bounded attempt.

## Auto Run Result

- Status: blocked. Implementation verification failed: the one isolated attempt captured two singleton requests rather than a multi-input batch, and the tenant body hash differed from the predeclared hash. No provider contract failure or PASS_BATCH_TENANT is established.
- The tenant configuration endpoint returned 777 versus source default 2048; input hash, HTTP status, prefix and finite 1024-dimensional observations were captured. Both cases used the tenant extension, so baseline batch runtime remains unverified.
- Independent review confirmed the evidence limits, redaction and cleanup. The staged receipt is `../receipts/3.14-batch-tenant.json`. All three run-owned PIDs were absent and ports closed after exit. No second run was attempted.
- The controller must decide next steps and retain the separate 3.16 startup/recovery and 3.12 cutover gates. No variant was selected.
