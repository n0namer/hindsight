---
title: 'Prove startup and backend recovery embedding preflights'
type: 'chore'
ticket: '16'
created: '2026-12-28'
status: ready-for-dev
baseline_revision: 'e830a24440c8f5ca99b26698ee10274e59ac9c46'
route: 'oneshot'
risk: 'high'
review: 'thorough'
context: []
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Problem:** 3.14 can prove only baseline batch and tenant override as `PASS_BATCH_TENANT`; it excludes startup `['test']`, backend-down recovery `['ping']` and final variant selection. The reviewed 3.15 query/passage result is a separate input valid only for matching source/model/config. Production cutover 3.12 needs an independently accepted local variant verdict alongside its 3.1 and 3.13 gates.

**Approach:** First require an independently accepted 3.14 `PASS_BATCH_TENANT` receipt and compare its source/model/embedding config with 3.15 `PASS_NARROW` and the proposed run. One isolated WSL API/proxy/pg0 run then captures startup, a proxy-only transient failure and same-process recovery in separate windows. Record distinct baseline, tenant and dimensions-unset full-config hashes and the embedding-field comparisons. Select config-only A only when all matching query/passage, batch/tenant, startup and recovery checks pass; on observed A failure return a separate scoped typed-adapter-B decision without implementing it. Preserve all old receipts and every 3.14 file.

## Boundaries

**Always:** Require accepted 3.14 `PASS_BATCH_TENANT`; reuse 3.15 query/passage only on matching API source tree/import path, model endpoint/digest and relevant config. Use the explicit existing WSL QA venv (verify its path), current-checkout API import path, scratch empty `.env`, sanitized environment, three distinct available loopback ports, unique pg0 identity/data directory and synthetic bank. Confirm the effective unknown model and dimensions unset for the startup variant. Keep separate baseline, 3.14 tenant and dimensions-unset full-config hashes; explain intended differences and verify unchanged embedding-relevant fields where applicable. Save pre-request API/proxy/pg0 PIDs, commands and listeners. Capture proxy ingress without changing forwarded successful requests. Bound the total run to 5–30 minutes, with a finite transient-failure window and bounded output.

**Never:** Stop or reconfigure shared Ollama; use a shared pg0/database/bank or default API port; edit source, 3.14/3.15 artifacts, production, VPS or Coolify; infer `['test']` or `['ping']` from liveness, source reading or direct SDK only. Do not select A without all accepted matched cases or implement B without the controller's scoped decision. If proxy-only failure cannot be safely injected, stop before the fault and report BLOCKED.

## Requirements and acceptance

1. Prerequisite and configuration: accepted 3.14 `PASS_BATCH_TENANT` plus 3.15 `PASS_NARROW` on matching source/model/embedding fields; record the separate baseline, tenant and dimensions-unset config hashes and comparison before requests. An absent or mismatched prerequisite is BLOCKED, never silently reused.
2. Startup: with unknown `qwen3-embedding:0.6b` and dimensions unset, independently capture the actual API-issued `['test']`, predeclared and observed ordered UTF-8 input/body hashes, model/mode, upstream 2xx and finite 1024d response.
3. Failure and recovery: inject only through the owned proxy into a real synthetic API embedding request; record retry count, transient down-state, readiness reason and liveness. Restore forwarding; the next operation in the same API process must produce independently captured `['ping']` before its work and end in 2xx finite 1024d with recovered readiness. No observed down-state or ping means no PASS.
4. Final decision and receipt: select config-only A PASS only on all matching accepted 3.15/3.14 evidence plus startup/recovery; on observed failure return the failed case and scoped variant-B decision, no B code. Stage only `../receipts/3.16-embedding-preflights.json` with linked evidence, distinct config hashes, source/import/model digests, independent window IDs and request hashes, response/command exits, PID/listener evidence before work and exact post-stop checks. Keep raw text/bodies/vectors/credentials out of Git. Independent reviewer checks it before 3.12 may consume PASS.

</intent-contract>

## Tasks & Acceptance

- [ ] Check accepted 3.14 `PASS_BATCH_TENANT`, 3.15 `PASS_NARROW`, current source/model/embedding config matches, venv path, unique ports, pg0 directory and synthetic bank. Predeclare separate config hashes and capture-window boundaries.
- [ ] Capture startup `['test']` through the real API and proxy; verify actual model, absent unsupported mode, upstream 2xx and finite 1024d dimension inference.
- [ ] Use the owned proxy for one finite transient failure window, observe the API down-state and health, then restore forwarding and capture same-PID `['ping']` and the resumed operation.
- [ ] Stop only owned API/proxy/pg0; record exact commands/exits proving those PIDs absent and ports closed. Stage redacted receipt with final local A PASS or observed failure/scoped B decision and request independent review. Return PASS, FAIL or BLOCKED with per-case evidence and limits.

## Verification

- `python -m json.tool _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.16-embedding-preflights.json` parses; its staged path is visible in `git status --short -- <receipt>` and `git diff --cached --check` passes after redaction review.
- Independent reviewer verifies accepted 3.14/3.15 receipts, distinct baseline/tenant/dimensions-unset hashes and relevant-field comparisons, startup/failure/recovery window IDs and expected/observed hashes, model/mode, 2xx/finite1024, down-state/readiness, same API PID, final A/B decision and exact cleanup exits. Missing one requirement is not PASS.

## References

- 3.14 prerequisite — `story-prove-the-hindsight-to-qwen-query-and-passage-wire-contract.md`; accepted `../receipts/3.14-batch-tenant.json` must say `PASS_BATCH_TENANT`.
- 3.15 matching input — `story-capture-isolated-wsl-api-query-and-passage-through-ollama.md`; `../receipts/3.15-local-api-wire-v2-verifier-addendum.json` proves query/passage only for matching source/model/config.
- Downstream — 3.12 still requires separate 3.1 API image lineage and 3.13 stored-vector compatibility; this local preflight cannot close either gate.

## Plan Change Log

- 2026-12-28: created as an unstarted local preflight gate for 3.12. After PO split, 3.14 `PASS_BATCH_TENANT` is its prerequisite and 3.15 remains a matching query/passage input. Existing evidence remains unchanged.
