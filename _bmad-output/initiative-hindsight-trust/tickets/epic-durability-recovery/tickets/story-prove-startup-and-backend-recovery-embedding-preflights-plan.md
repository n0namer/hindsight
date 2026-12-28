---
title: 'Prove startup and backend recovery embedding preflights'
type: 'chore'
ticket: '16'
created: '2026-12-28'
status: done
baseline_revision: 21406a5399968881d8f95f76b4ca142cdc258647
route: 'oneshot'
risk: 'high'
review: 'thorough'
context: []
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Problem:** 3.14's original `3.14-batch-tenant.json` is BLOCKED. The exact v2 verifier addendum separately accepts `PASS_BATCH_TENANT_NARROW`: batch and tenant-context query with a scratch TenantExtension active in both cases and embedding fields equal to baseline. It excludes a no-extension baseline batch, startup `['test']`, backend-down recovery `['ping']` and final variant selection. The prior `3.16-embedding-preflights.json` is a BLOCKED no-run receipt and stays unchanged. Production cutover 3.12 still has separate 3.1 and 3.13 gates.

**Approach:** First verify the accepted `../receipts/3.14-batch-tenant-v2-verifier-addendum.json` (`PASS_BATCH_TENANT_NARROW`), file SHA-256 `9febbf2dc1af25c48f91b5073ebd2ed0ace62a2725b5b1d4d508ed7a5bab8ad7`, source receipt SHA-256 `db224ee892cf387dcb98e539b5321e316a6e87f18917f663f1686681a5b42a23`, source tree `2c6196a9e3e639a4e315e05c4fbd67f213f5d338`, model digest `ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d`, baseline config SHA-256 `fc99e0573afc9034065b6df59e0a906de5e024909802eef475e7b93187fd967b` and tenant config SHA-256 `bb4ad4c1e32eda91acbe4cf46f5d96a3b0d32c0205b5be45e03910ff5216b6a1`. Match 3.15 `PASS_NARROW` only on source/model/embedding fields. One isolated WSL API/proxy/pg0 run then captures startup, proxy-only transient failure and same-process recovery. A final config-only verdict can be `PASS_A_SCOPED_LOCAL` only for tested local configurations; no-extension batch remains NOT_TESTED. On observed A failure return a scoped typed-adapter-B decision without implementing it. Preserve all old receipts and stage only a new versioned result.

## Boundaries

**Always:** Require the exact 3.14 v2 verifier addendum and its narrow verdict; check source receipt hash, source tree, model and baseline/tenant config hashes before any launch. Reuse 3.15 query/passage only on matching API source tree/import path, model endpoint/digest and embedding fields. Use the explicit existing WSL QA venv, current-checkout API import path, scratch empty `.env`, sanitized environment, three distinct free loopback ports, unique pg0 identity/data directory and synthetic bank. Confirm the unknown model and dimensions unset for the startup variant. Keep separate baseline, 3.14 tenant and dimensions-unset full-config hashes; explain intended differences and check embedding fields. Save pre-request API/proxy/pg0 PIDs, commands and listeners. Capture proxy ingress without changing forwarded successful requests. Bound the total run to 5–30 minutes with a finite failure window.

**Never:** Stop or reconfigure shared Ollama; use a shared pg0/database/bank or default API port; edit source, 3.14/3.15 artifacts, production, VPS or Coolify; infer `['test']` or `['ping']` from liveness, source reading or direct SDK only. Do not select A without all accepted matched cases or implement B without the controller's scoped decision. If proxy-only failure cannot be safely injected, stop before the fault and report BLOCKED.

## Requirements and acceptance

1. Prerequisite and configuration: exact accepted 3.14 v2 addendum `PASS_BATCH_TENANT_NARROW` with the pinned file/source-receipt SHA-256, source tree, model digest and separate baseline/tenant config hashes above, plus 3.15 `PASS_NARROW` on matching source/model/embedding fields. The scratch TenantExtension was active for both 3.14 cases; its equality of embedding fields does not create an unobserved baseline batch. An absent or mismatched prerequisite is BLOCKED.
2. Startup: with unknown `qwen3-embedding:0.6b` and dimensions unset, independently capture the actual API-issued `['test']`, predeclared and observed ordered UTF-8 input/body hashes, model/mode, upstream 2xx and finite 1024d response.
3. Failure and recovery: inject only through the owned proxy into a real synthetic API embedding request; record retry count, transient down-state, readiness reason and liveness. Restore forwarding; the next operation in the same API process must produce independently captured `['ping']` before its work and end in 2xx finite 1024d with recovered readiness. No observed down-state or ping means no PASS.
4. Final decision and receipt: `PASS_A_SCOPED_LOCAL` requires matching accepted 3.15/3.14 evidence plus startup/recovery, limited to tested configurations. If 3.12 proposes a no-extension config, require a minimal no-extension batch with two captured inputs and finite 1024d outputs before generalizing A; do not infer it from equal fields. On observed A failure return the case and scoped B decision, no B code. Preserve original `../receipts/3.16-embedding-preflights.json` BLOCKED and stage only new `../receipts/3.16-embedding-preflights-v2.json` with linked evidence, distinct config hashes, source/import/model digests, capture hashes, response/command exits, PID/listener evidence and cleanup. Keep raw text/bodies/vectors/credentials out of Git. Independent reviewer checks the new result before 3.12 can consume its scoped verdict.

</intent-contract>

## Tasks & Acceptance

- [ ] Check the exact 3.14 v2 addendum `PASS_BATCH_TENANT_NARROW` with pinned hashes/status and the 3.15 `PASS_NARROW` matching input; record the no-extension batch limit, venv path, unique ports, pg0 directory and synthetic bank. Predeclare separate config hashes and capture windows.
- [ ] Capture startup `['test']` through the real API and proxy; verify actual model, absent unsupported mode, upstream 2xx and finite 1024d dimension inference.
- [ ] Use the owned proxy for one finite transient failure window, observe the API down-state and health, then restore forwarding and capture same-PID `['ping']` and the resumed operation.
- [ ] Stop only owned API/proxy/pg0; record exact commands/exits proving those PIDs absent and ports closed. Keep prior 3.16 blocker receipt unchanged; stage new versioned redacted result with scoped local A PASS or observed failure/scoped B decision and request independent review.

## Verification

- `python -m json.tool _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.16-embedding-preflights-v2.json` parses; only the new v2 result is staged, and `git diff --cached --check` passes after redaction review. Original `3.16-embedding-preflights.json` stays BLOCKED and unchanged.
- Independent reviewer verifies exact 3.14 v2 addendum status/hash/source/model/config, 3.15 matching scope, separate config hashes, startup/failure/recovery captures, 2xx finite1024, same API PID, scoped A/B decision, no-extension batch limit and cleanup exits. Missing one requirement is not PASS.

## References

- 3.14 prerequisite — `story-prove-the-hindsight-to-qwen-query-and-passage-wire-contract.md`; `../receipts/3.14-batch-tenant-v2-verifier-addendum.json` says `PASS_BATCH_TENANT_NARROW`. Original `../receipts/3.14-batch-tenant.json` stays BLOCKED.
- 3.15 matching input — `story-capture-isolated-wsl-api-query-and-passage-through-ollama.md`; `../receipts/3.15-local-api-wire-v2-verifier-addendum.json` proves query/passage only for matching source/model/config.
- Downstream — 3.12 still requires separate 3.1 API image lineage and 3.13 stored-vector compatibility; this local preflight cannot close either gate.
- Prior 3.16 attempt — `../receipts/3.16-embedding-preflights.json` is BLOCKED; new attempt writes `../receipts/3.16-embedding-preflights-v2.json`.

## Plan Change Log

- 2026-12-28: 3.14 v2 verifier addendum accepted only `PASS_BATCH_TENANT_NARROW`. Replanned the paused 3.16 attempt against that exact input and a new versioned result; original BLOCKED receipts remain unchanged.

## Controller acceptance — 2026-12-28

- `3.16-embedding-preflights-v2-verifier-addendum.json` records independent PO QA and controller rechecks for startup `['test']` 200/finite1024, five proxy-only 503 responses, API live 200 while ready 503, recovery `['ping']` and normal query 200/finite1024, ready restored to 200 with the same API PID, and run-owned PID/port cleanup. Its source receipt retains `PENDING_INDEPENDENT_REVIEW`; the older `3.16-embedding-preflights.json` remains BLOCKED.
- The Codex Loop run `20261228-204330-a8b1` stopped after its worker did not execute the experiment. A separate bounded Terra executor produced the v2 receipt under this ticket, and independent PO QA verified it. This manual `done` status accepts only `PASS_A_SCOPED_LOCAL`; it does not claim that the Loop completed or that production Hindsight is working.
- No-extension baseline batch remains 3.17. Image lineage 3.1, stored-vector compatibility 3.13, protected cutover 3.12 and full HKM acceptance remain open.
