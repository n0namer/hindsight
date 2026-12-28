---
title: 'Prove baseline batch without TenantExtension'
type: 'chore'
ticket: '17'
created: '2026-12-28'
status: done
baseline_revision: b419337aece625e90155fd8cd632726de54ebd4f
route: 'oneshot'
risk: 'high'
review: 'thorough'
context: []
warnings: []
deferred: []
blocked_at: "2026-12-28"
blocked_reason: "Architecture preflight invalid: health check fails on inaccessible pytest cache; safe model refresh writes outside ticket scope."
---

<intent-contract>

## Intent

**Problem:** `3.14-batch-tenant-v2-verifier-addendum.json` accepts only `PASS_BATCH_TENANT_NARROW`; scratch TenantExtension was active during its batch and tenant cases. No accepted no-extension baseline batch receipt exists. A downstream no-extension config needs its own real Hindsight API batch observation.

**Approach:** After checking the exact 3.14 addendum and current source/model identity, run one disposable current-checkout WSL API with `HINDSIGHT_API_TENANT_EXTENSION` unset, no scratch/custom subclass, and the normal built-in `DefaultTenantExtension`, plus unique pg0, transparent independent Ollama ingress proxy and unique synthetic bank. One synchronous retain sends two distinct chunks with one document id. Predeclare ordered input and expected SDK body hashes, then independently compare ingress bytes and verify one upstream batch with `input_count >= 2`, 2xx finite1024 responses. Write only a redacted versioned local receipt. This work is independent of 3.16 and does not close production gates.

## Boundaries

**Always:** Use explicit run-owned WSL venv and import path, scratch empty `.env`, sanitized environment, three distinct loopback ports, unique pg0 directory/identity and synthetic bank. Record 3.14 addendum file SHA-256, source tree, model endpoint/digest and baseline embedding fields; compute the actual run's full effective config hash including `dimensions=1024`, unset extension variable, built-in `DefaultTenantExtension` selection, effective `recall_max_tokens=2048` and no custom override. Confirm embedding model/prefix unchanged. Record PIDs, commands and listeners before requests, one request capture window and cleanup commands/exits. Bound the total run to 5–20 minutes.

**Never:** Use shared pg0/API/bank or default API port; edit source, 3.14/3.16 artifacts, Ollama service, VPS, Coolify or production; infer a batch from two singleton calls or direct SDK only. If real retain does not produce one captured batch with `input_count >= 2`, report BLOCKED/FAIL and do not invent PASS.

## Requirements and acceptance

1. Exact 3.14 v2 addendum is `PASS_BATCH_TENANT_NARROW`; record its hash and scratch extension-active limitation. Source tree/import path, Ollama qwen3-embedding:0.6b endpoint/digest, embedding model/prefix and full effective default-tenant config SHA-256 are checked. `HINDSIGHT_API_TENANT_EXTENSION` is unset, no scratch/custom subclass is configured, and the built-in `DefaultTenantExtension` is selected; importing the base `TenantExtension` class is allowed. Confirm `recall_max_tokens=2048` and no custom override. The default tenant override method returns `{}`, so it does not change embedding fields; verify that effective behavior in the run.
2. One real synchronous Hindsight retain has two distinct synthetic chunks under one document id. One independently captured API-issued `/v1/embeddings` request has ordered `input_count >= 2`, expected model, `dimensions=1024`, predeclared ordered UTF-8 input SHA-256 and exact raw SDK body SHA-256 matching observed ingress bytes. Record the request-to-retain correlation; two singleton calls do not pass.
3. Proxy forwards successful request/response unchanged. Upstream and API are 2xx, vector count equals captured input count, each vector is finite 1024d. Stop only owned API/proxy/pg0 and record PID exit, listener closure, pg0 cleanup and command exit codes.
4. Stage only `../receipts/3.17-baseline-batch.json` as a redacted result with `PASS_BASELINE_BATCH_NARROW` or exact BLOCKED/FAIL reason, source/addendum/model/config hashes, unset custom extension variable, built-in default selection, effective recall token limit, case/input/body hashes, HTTP/vector evidence and cleanup. Independent reviewer checks it before 3.12. Preserve 3.1, 3.13, 3.16 and production 3.12 gates.

</intent-contract>

## Tasks & Acceptance

- [ ] Confirm accepted 3.14 v2 addendum/hash and no existing accepted no-extension proof; predeclare run-owned environment, expected two distinct input hashes, SDK body hash calculation, capture window and source/model/config checks.
- [ ] Launch disposable pg0/proxy/API, prove PID-to-listener ownership, unset custom extension variable, built-in default selection, `recall_max_tokens=2048` and unchanged embedding model/prefix; call one synchronous retain with two chunks and one document id.
- [ ] Compare one independent ingress batch request with expected ordered inputs/body and `dimensions=1024`; verify upstream/API 2xx and finite 1024d vectors.
- [ ] Stop owned processes, verify closed ports and cleanup exits; stage redacted `3.17-baseline-batch.json` and request independent review. Mark absent single batch or identity mismatch BLOCKED/FAIL.

## Verification

- `python -m json.tool _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.17-baseline-batch.json` parses; `git diff --cached --check` passes after redaction review. Receipt is staged in the actual Loop run, not by this planning task.
- Independent reviewer verifies exact addendum status/hash and scratch extension-active limit, unset custom extension variable and built-in default effective process config, `recall_max_tokens=2048` with no custom override, matching source/model/prefix, one retain/two distinct chunks/one document id, one independent `input_count >= 2` capture with predeclared hashes, 2xx finite1024 responses, PID/listener cleanup and local-only verdict. Any missing item prevents PASS.

## References

- 3.14 prerequisite — `story-prove-the-hindsight-to-qwen-query-and-passage-wire-contract.md`; `../receipts/3.14-batch-tenant-v2-verifier-addendum.json` is `PASS_BATCH_TENANT_NARROW`, with scratch TenantExtension active in both cases.
- Parallel 3.16 gate — `story-prove-startup-and-backend-recovery-embedding-preflights-plan.md`; startup `['test']` and recovery `['ping']` remain separate.
- Downstream — 3.12 waits for 3.17 plus 3.1 API image lineage, 3.13 stored-vector compatibility, 3.14 and 3.16.

## Plan Change Log

- 2026-12-28: Created a narrow independent no-TenantExtension baseline batch proof after 3.14; no implementation or production work authorized here.
- 2026-12-28: Resolved the paused-run intent gap: no custom tenant extension is configured; the built-in `DefaultTenantExtension` and imported base class are allowed. The historical blocked run below produced no batch or receipt. Ready for a new bounded attempt.

## Implementation Notes

- The API source tree matches the 3.14 addendum (`2c6196a9e3e639a4e315e05c4fbd67f213f5d338`), and the upstream model digest matches. NotebookLM is unavailable because this repository has no mapping; no upload was performed.
- The prior acceptance incorrectly required no imported `TenantExtension` base class. Current `main.py` calls `load_extension("TENANT", TenantExtension)`; with the variable unset it returns `None`, and `memory_engine.py` creates the built-in `DefaultTenantExtension(config={})`. The base `get_tenant_config()` returns `{}`, and `config.py` defaults `recall_max_tokens` to 2048. Verify effective config in the next run. No runtime was launched in the prior blocked attempt.

## Auto Run Result

Status: blocked
Blocking condition: Architecture preflight is invalid; the health check failed because Git could not read the existing pytest cache, and refreshing the model would write outside the ticket scope. No proof runtime was launched. The 3.14 addendum and model digest were checked; the baseline batch remains unobserved. The redacted receipt records this limitation. No independent review or commit was completed.

## Subsequent Bounded Execution and Independent Acceptance

The original Codex BMAD Loop run `20261228-210829-a334` remains paused with its blocked receipt unchanged. A separately delegated, disposable local execution produced `../receipts/3.17-baseline-batch-v2.json` (SHA-256 `c310fcb62e5b54cf44bb73334a0efe927a8c352a2754835b37f79bd6f02b1d88`). One real embeddings ingress held two predeclared inputs in order; API and upstream returned 200 and two finite 1024d vectors. The custom tenant extension variable was absent in the API process, and GET bank config showed effective `recall_max_tokens=2048` without a bank override. Processes and listeners were absent after exit.

Independent PO read-only QA recalculated the hashes, capture and cleanup. `../receipts/3.17-baseline-batch-v2-verifier-addendum.json` records `PASS_BASELINE_BATCH_NARROW`. The built-in `DefaultTenantExtension` selection follows from source and environment, without direct runtime class introspection. This manually accepted local ticket does not claim that the paused Loop run completed, nor does it close production gates 3.1, 3.13 or 3.12.
