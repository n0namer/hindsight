---
title: 'Prove the Hindsight-to-Qwen wire contract'
type: 'chore'
ticket: '14'
created: '2026-12-28'
status: ready-for-dev
baseline_revision: e830a24440c8f5ca99b26698ee10274e59ac9c46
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

**Approach:** Resume paused Codex Loop run 20261228-181917-f2e5 for one 5–30 minute isolated batch and tenant QA unit. Do not repeat 3.15 query/passage, SDK or liveness on a matched context. Stage a new redacted receipt and seek independent review. This unit can return PASS_BATCH_TENANT only; it cannot select full variant A. Controller must add 3.16 after 3.14 for startup test, backend-down recovery ping and final variant decision, and make 3.12 depend on 3.16.

## Boundaries

**Always:** Use only a disposable synthetic bank, unique pg0 identity and data directory, fresh empty .env, sanitized environment, run-owned API/proxy/pg0 processes and distinct free loopback ports. Match the relevant API source tree/import path, model endpoint/digest and normalized embedding config to 3.15 addendum before reusing its proof. Pin Ollama qwen3-embedding:0.6b digest ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d. 3.15 baseline config hash is fc99e0573afc9034065b6df59e0a906de5e024909802eef475e7b93187fd967b.

**Never:** Use VPS or production, an existing bank, shared helper bank sweep or default port 8888. Do not edit API source, model, prior receipts or raw Compose. Do not run dimensions-unset startup test or backend-down recovery ping in this unit. Do not label tenant full-config hash as the baseline hash. No adapter B work without an observed A failure and a separate scoped decision.

## Requirements and acceptance

1. **Reuse decision.** Read 3.15 PASS_NARROW addendum and its v2 source receipt. Record source tree/import path, model endpoint/digest and embedding config field/hash comparisons before requests. Ticket-only HEAD changes require identical relevant source tree hash. On mismatch, return exact BLOCKED or repeat query/passage in the same bounded setup only if safe and within 30 minutes. The tenant extension requires its own full-config hash plus an unchanged embedding-field subset comparison.
2. **Batch.** Through the real Hindsight API, capture one Ollama /v1/embeddings ingress containing at least two ordered synthetic inputs. Record predeclared expected and independently observed ordered input/body SHA-256, 2xx Hindsight and upstream statuses, actual model, mode_present=false, one finite 1024d vector per input, measured prefix counts and real-LF/no-literal-backslash-n predicates. Separate singleton requests do not pass.
3. **Tenant override.** Use Terra's source-confirmed main.py:374-378 loader HINDSIGHT_API_TENANT_EXTENSION=module:Class. In scratch only, a DefaultTenantExtension subclass returns {'recall_max_tokens': 777} from get_tenant_config. GET /v1/default/banks/<synthetic>/config must show effective 777 versus source default 2048. A synthetic tenant-context recall or equivalent real API embedding must yield independently captured ingress hashes, 2xx finite1024, and unchanged model and query/passage prefix predicates. Do not override embedding fields.
4. **Ownership and artifact.** Before first data-bearing request save API/proxy/pg0 PID-to-command/listener/port mapping and pg0 data directory. After stop prove the same PIDs absent and ports closed, with commands and exit codes. Stage new ../receipts/3.14-batch-tenant.json containing source/model/baseline and tenant config hashes, case hashes/statuses/dimensions/prefix predicates, override/default/effective values, cleanup, exact PASS_BATCH_TENANT/FAIL/BLOCKED and limits. No raw text, bodies, vectors, credentials or Compose. Preserve historical BLOCKED receipts.

## Completion criteria

Narrow PASS_BATCH_TENANT requires both cases, ownership/cleanup, staged redacted receipt and independent review. Otherwise return exact failure/blocker. This result is neither final variant A selection nor 3.12 cutover permission. 3.1 image lineage and 3.13 stored-vector compatibility are separate. Stop at 30 minutes.

</intent-contract>

## Code Map

- hindsight-api-slim/hindsight_api/main.py, config.py, engine/embeddings.py, tenant-config route: read for current source; no source edit.
- ../receipts/3.15-local-api-wire-v2-verifier-addendum.json and v2 source receipt: read-only accepted narrow query/passage baseline.
- ../receipts/3.14-wire-contract.json and ../receipts/3.14-local-api-remaining.json: historical BLOCKED, read-only.
- ../receipts/3.14-batch-tenant.json: new redacted output only.

## Tasks & Acceptance

- [ ] Reconcile 3.15 source/model/config and record reuse decision; record distinct tenant full-config hash and unchanged embedding fields.
- [ ] Start isolated disposable API/proxy/pg0 with PID listeners recorded before requests; run one batch >=2 and one source-confirmed tenant override test.
- [ ] Record independent ingress hashes, 2xx/finite1024, model/mode/prefix predicates, GET effective 777 versus default 2048, response and cleanup exit codes.
- [ ] Stage 3.14-batch-tenant.json, check redaction, obtain independent review. Leave old receipts and run history unchanged.

## Implementation Notes

- A changed tenant extension alters full config; compare embedding-relevant values instead of claiming identical full hash. 3.15 reuse applies only to its matching baseline source/model/embedding config.
- Startup test requires HINDSIGHT_API_EMBEDDINGS_OPENAI_DIMENSIONS unset; setting dimensions=1024 skips that probe. Recovery ping needs controlled backend-down through the run-owned proxy. Proposed 3.16 owns these distinct cases and final A/B decision.
- If the exact extension import or GET route is unverified in current source, make a short read-only check before requests and return BLOCKED on mismatch. Never guess a production override.

## Plan Change Log

- 2026-12-28: original 3.14 run stopped with direct SDK/backend evidence and no QA API cases; receipt remains BLOCKED.
- 2026-12-28: 3.15 independently reviewed PASS_NARROW addendum accepted for matching query/passage only.
- 2026-12-28: split remaining QA at config/state boundary. 3.14 narrowed to batch+tenant. Proposed 3.16 owns startup test, backend-down recovery ping and final variant decision; controller must add its ticket and 3.12 dependency before dispatch. No new implementation evidence claimed.

## Review Triage Log

- Reviewer checks actual source/model/config reuse decision, separate tenant hash, one batch ingress count, effective tenant override, embedding invariance and PID/port cleanup. Do not infer startup/recovery or production parity.

## Verification

- Verify relevant API source tree/import path, model digest/endpoint and baseline embedding config against 3.15; verify distinct tenant full-config hash and unchanged embedding subset.
- Verify independently observed batch and tenant ingress hashes, per-case HTTP legs 2xx, actual model/mode/prefix predicates and finite 1024d per input. Verify GET effective 777, source default 2048 and no embedding override.
- Verify run-owned pre-request PID listeners and post-stop absence/closed ports with exit codes; inspect redacted staged 3.14-batch-tenant.json and git diff --cached --check. Review exclusions and exact verdict.
## Auto Run Result — historical partial attempt

- Status: blocked. The existing 3.14 partial receipt records direct SDK query/passage/batch finite 1024d evidence and source-marker readback, but QA API cases were not completed in that attempt. It remains unchanged and is not a full wire PASS.
- 3.15 later supplied an independently reviewed narrow query/passage tracer for source/model/config in its addendum. Batch, startup/preflight, tenant override and final variant decision remain open pending the new bounded attempt.
## Auto Run Result

- Status: blocked. Safe non-embedding tenant override invocation and complete isolated run configuration were not verified; no remaining-case execution was started.
- The current and 3.15 API Git tree IDs match; the Ollama model digest and prior v2 receipt hash match. Import path and normalized configuration were not verified, so reuse is not established.
- The redacted remaining-case receipt is staged. Batch, startup/preflight, tenant override, run ownership and independent review remain outstanding. No variant was selected.
