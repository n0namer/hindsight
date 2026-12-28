---
title: 'Prove local Knowledge Manager startup, auth and inventory'
type: 'chore'
ticket: '19'
created: '2026-12-28'
status: ready-for-dev
baseline_revision: e1d286c86ff8acbb622f308504fd8feaa368183a
route: 'oneshot'
risk: 'medium'
review: 'thorough'
context: []
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Problem:** Accepted 3.18 proves local Hindsight API search, while 3.19 still needs one HKM boot/Bearer auth/inventory receipt. The first 3.19 attempt is preserved as `../receipts/3.19-local-hkm-startup-inventory.json` (`BLOCKED`): automatic approval review rejected removal of a Windows scratch junction; no services or banks ran. WSL-native Node is absent, but Windows `node.exe` v26.13.1 is present. A separate disposable transport probe proved Windows Node GET to WSL `127.0.0.1:36649` returned 200 with exact nonce and owned cleanup. This proves transport only, not HKM runtime.

**Approach:** Launch pinned HKM source `02a98dd4f068a48deaebdce469f5cca4a1646da8` with `node.exe C:\Users\USER\Documents\DEV\hindsight-knowledge-manager\dist\main.js` directly from an existing controlled cwd outside both repositories and a fresh allowlisted environment. Current entry SHA-256 `d4a0a1e342276d4cb220b8c3082f3dfe82e79988df9e19ae06438ff21d070db7` equals the successful historical scratch build; no junction, npm build or deletion is needed. Start current-checkout Hindsight API/pg0/Ollama proxy in WSL on separate owned `127.0.0.1` ports. Set HKM `HINDSIGHT_API_URL=http://127.0.0.1:<wsl-api-port>` and recheck that exact URL before bank writes. Use synthetic keys, unique empty banks and rejecting Windows loopback curator sink. Verify `/mcp` auth/inventory and stage only `../receipts/3.19-local-hkm-startup-inventory-v2.json`. 3.20 owns documents and search.

## Boundaries

**Always:** Verify exact accepted `../receipts/3.18-local-search-e2e-verifier-addendum.json` (`PASS_LOCAL_SEARCH_E2E`) and hash, HKM Git/source/built-entry and transitive dist hashes, API Git/source-tree/import identity, Ollama model endpoint/digest and normalized embedding config. Snapshot HKM checkout `git status` and entry hash before/after; any repo write is FAIL. The reviewed source/dist contains no `.env` loading, cwd use or file writes. Pass the absolute entry path, no `--env-file`, a verified existing non-repository cwd, and an allowlisted environment that excludes inherited `NODE_OPTIONS`, `DOTENV_*`, production keys/URLs and private home configuration. Launch WSL API with `/home/user/hindsight-api-slim-qa-20261211/.venv/bin/python -m hindsight_api.main --host 127.0.0.1 --port <api-port>`, empty scratch `.env`, sanitized environment, unique `HINDSIGHT_API_DATABASE_URL=pg0://<nonce>:<db-port>`, `HINDSIGHT_API_ENABLE_KB=true`, local OpenAI/Ollama embedding base URL through owned proxy, model `qwen3-embedding:0.6b`, dimensions 1024, `HINDSIGHT_API_LLM_PROVIDER=none`, extraction mode `chunks`, reranker `rrf` and unset custom tenant extension. Record PID-to-listener ownership on Windows and WSL.

**Windows HKM env:** `HOST=127.0.0.1`, free `PORT=<hkm-port>`, `ALLOWED_HOSTS=127.0.0.1,localhost`, `HINDSIGHT_API_URL=http://127.0.0.1:<wsl-api-port>`, nonce `MEMORY_BANK_ID` and `KNOWLEDGE_BANK_ID`, independently generated run-only `MANAGER_AUTH_TOKEN`, `HINDSIGHT_API_TENANT_API_KEY` and `CURATOR_LLM_API_KEY`. Set `CURATOR_LLM_BASE_URL=http://127.0.0.1:<owned-rejecting-sink-port>/v1`; sink call count must be zero. Receipt stores token hashes only.

**Never:** Recreate a Windows scratch junction, run npm/build, remove the forbidden historical scratch or retry its rejected `Remove-Item`; do not bypass approval review. Never use `hkm.cmd` (SSH to VPS), shared banks/services, production credentials/provider URL, source edits, VPS/Coolify or central Manager. Do not call `task_complete` until new v2 receipt and owned process cleanup: it ends the worker turn; Loop grace is 600 seconds. A prior worker turn ending without a test is not evidence of controller failure.

## Requirements and acceptance

1. Preflight: Windows `node.exe` and absolute HKM `dist/main.js` exist; entry SHA-256 equals `d4a0a1e342276d4cb220b8c3082f3dfe82e79988df9e19ae06438ff21d070db7` from the successful historical scratch build, transitive dist hashes are recorded, and HKM checkout status is snapshotted for an exact before/after comparison. Existing unrelated untracked files are not treated as v2 writes. Launch from a verified existing non-repository cwd with only allowed env variables, no `.env` loader/Node options. WSL API import path and source/model/config match accepted local baseline or differences are recorded. Windows Node `GET http://127.0.0.1:<new-api-port>/health/live` returns 200 before bank writes; failure is BLOCKED. Confirm HKM/API listener PIDs/ports and synthetic key isolation.
2. Create only empty nonce banks with local `PUT /v1/default/banks/<memory-bank>` and `POST /v1/default/knowledge-banks` body `{"bank_id":"<knowledge-bank>"}`. Missing and invalid Windows HKM `/mcp` Bearer return 401. A valid synthetic Bearer `tools/call` for `knowledge_inventory` returns exact configured default bank IDs, both `Exists=true`, and both IDs in lists. Capture MCP/HTTP status and redacted response hash; `/health` alone cannot pass.
3. Stop only owned Windows HKM/sink and WSL API/pg0/proxy processes, record commands/exits, absent PIDs, closed ports, unchanged HKM checkout/entry hashes and zero curator-sink calls. Leave the historical scratch/junction and `BLOCKED` receipt unchanged. Stage new redacted `../receipts/3.19-local-hkm-startup-inventory-v2.json` with source/build/model/config and token hashes, auth/inventory evidence and explicit local-only limits. No documents, facts or private memory are ingested. Deployed HKM image/source, Gonka DeepSeek primary/GLM 5.3 fallback, 3.13 historical vectors, 3.1 production API, 3.12 cutover and epic 4.1 remain open.

</intent-contract>

## Tasks & Acceptance

- [ ] Confirm accepted 3.18, pinned HKM repo entry and transitive dist hashes, sanitized direct-node launch, WSL API identity and exact new Windows→WSL `/health/live` route before writing banks.
- [ ] Create only two empty nonce banks; probe missing/invalid/valid `/mcp` Bearer and validate `knowledge_inventory` exact IDs and source/config/auth hashes.
- [ ] Stop all owned processes, prove ports/PIDs absent and HKM checkout unchanged, inspect redaction, stage only new v2 receipt and request independent review. Missing preflight, inventory or cleanup is FAIL/BLOCKED.

## Verification

- After execution, `python -m json.tool _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.19-local-hkm-startup-inventory-v2.json` parses; independent reviewer checks every predicate and the historical `BLOCKED` receipt remains unchanged, then `git diff --cached --check`. This planning task runs no service and creates no receipt.
- NotebookLM mapping is `UNAVAILABLE`. Stale ArchSteer model and inaccessible `hindsight-api-slim/.pytest_cache` are environmental limits, not no-code local QA gates; verify current routes/source directly.

## References

- Story — `story-prove-local-knowledge-manager-inventory-and-strict-project-search.md`.
- Accepted input — `../receipts/3.18-local-search-e2e-verifier-addendum.json`.
- Routes — HKM `src/main.ts` `/mcp` Bearer/env, `src/server.ts` inventory, `test/isolation.test.ts` MCP call; QA `hindsight_api/api/http.py` bank PUT and `hindsight_api/knowledge/routes.py` knowledge-bank POST. HKM `AGENTS.md` read; HKM `CLAUDE.md` absent.

## Plan Change Log

- 2026-12-28: First scratch-build attempt stopped when automatic approval review rejected `Remove-Item` of a Windows junction. V2 uses the byte-identical built HKM entry from the repo directly, with sanitized env and existing cwd; old scratch and receipt are preserved. No HKM integration or v2 result is claimed here.

## Implementation Notes

Pinned HKM Windows scratch build succeeded (entry SHA-256 d4a0a1e342276d4cb220b8c3082f3dfe82e79988df9e19ae06438ff21d070db7). Model digest matched 3.18. Automatic approval review rejected owned scratch removal; no services were launched or banks written. Scratch path and junction warning are in the partial receipt.

## Auto Run Result

Status: blocked (historical first attempt). Cleanup could not be verified because automatic approval review rejected the scratch removal command. Auth and inventory were not run; no PASS is claimed. This section remains historical; the v2 result has a new receipt path above.

## V2 Resume Observation

The existing Codex BMAD Loop run `20261228-220904-5766` was rearmed for the v2 plan. Its worker returned an unfinished preflight turn without launching HKM/API or writing `3.19-local-hkm-startup-inventory-v2.json`. The Loop recorded `no-artifact`; its heartbeat later showed two stall nudges sent with zero send failures and no new transcript. After that observation and the owner's request to switch the Loop to Gonka DeepSeek, the operator stopped this run. This is no runtime verdict; the ticket remains ready for a verified executor route. The historical first-attempt receipt is unchanged.
