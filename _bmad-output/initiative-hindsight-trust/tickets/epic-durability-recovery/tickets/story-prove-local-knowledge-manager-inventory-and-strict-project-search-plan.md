---
title: 'Prove local Knowledge Manager startup, auth and inventory'
type: 'chore'
ticket: '19'
created: '2026-12-28'
status: blocked
baseline_revision: e1d286c86ff8acbb622f308504fd8feaa368183a
route: 'oneshot'
risk: 'medium'
review: 'thorough'
context: []
warnings: []
deferred: []
blocked_at: "2026-12-28"
blocked_reason: "Automatic approval review rejected removal of the owned Windows scratch build; cleanup cannot be verified."
---

<intent-contract>

## Intent

**Problem:** Accepted 3.18 proves local Hindsight API search, while 3.19 still needs one HKM boot/Bearer auth/inventory receipt. The WSL QA venv exists but WSL-native Node is absent. Windows `node.exe` v26.13.1 and `npm.ps1` v11.20.0 are installed. A separate disposable transport probe proved Windows Node GET to WSL `127.0.0.1:36649` returned 200 with the exact nonce; owned listener PID exited and the port closed. This proves loopback transport only, not HKM runtime.

**Approach:** Build pinned HKM source `02a98dd4f068a48deaebdce469f5cca4a1646da8` in a run-owned **Windows** scratch copy with Windows `npm run build`, then `npm start` bound to Windows `127.0.0.1:<hkm-port>`. Start the current-checkout Hindsight API/pg0/Ollama proxy in **WSL** on separate owned `127.0.0.1` ports. Set Windows HKM `HINDSIGHT_API_URL=http://127.0.0.1:<wsl-api-port>`; recheck that exact URL from Windows before bank writes. Use only synthetic keys, unique empty banks and a rejecting Windows loopback curator sink. Verify `/mcp` auth and inventory and stage `../receipts/3.19-local-hkm-startup-inventory.json`. 3.20 owns document ingestion and strict search.

## Boundaries

**Always:** Verify exact accepted `../receipts/3.18-local-search-e2e-verifier-addendum.json` (`PASS_LOCAL_SEARCH_E2E`) and hash, HKM Git/source/built-entry hash, API Git/source-tree/import identity, Ollama model endpoint/digest and normalized embedding config. Copy HKM source/package/tsconfig into owned Windows scratch and use the existing dependency tree read-only; build output stays in scratch. Launch WSL API with `/home/user/hindsight-api-slim-qa-20261211/.venv/bin/python -m hindsight_api.main --host 127.0.0.1 --port <api-port>`, empty scratch `.env`, sanitized environment, unique `HINDSIGHT_API_DATABASE_URL=pg0://<nonce>:<db-port>`, `HINDSIGHT_API_ENABLE_KB=true`, local OpenAI/Ollama embedding base URL through owned proxy, model `qwen3-embedding:0.6b`, dimensions 1024, `HINDSIGHT_API_LLM_PROVIDER=none`, extraction mode `chunks`, reranker `rrf` and unset custom tenant extension. Record PID-to-listener ownership on Windows and WSL.

**Windows HKM env:** `HOST=127.0.0.1`, free `PORT=<hkm-port>`, `ALLOWED_HOSTS=127.0.0.1,localhost`, `HINDSIGHT_API_URL=http://127.0.0.1:<wsl-api-port>`, nonce `MEMORY_BANK_ID` and `KNOWLEDGE_BANK_ID`, independently generated run-only `MANAGER_AUTH_TOKEN`, `HINDSIGHT_API_TENANT_API_KEY` and `CURATOR_LLM_API_KEY`. Set `CURATOR_LLM_BASE_URL=http://127.0.0.1:<owned-rejecting-sink-port>/v1`; sink call count must be zero. Receipt stores token hashes only.

**Never:** Use `hkm.cmd` (SSH to VPS), Windows npm inside WSL, shared banks/services, production credentials or provider URL, source edits, VPS/Coolify or central Manager. Do not call `task_complete` until receipt and cleanup: it ends the worker turn; Loop grace is 600 seconds. A prior worker turn ending without a test is not evidence of controller failure.

## Requirements and acceptance

1. Preflight: Windows `Get-Command node,npm` shows the installed executables; Windows scratch build succeeds from pinned source without repository writes. WSL API import path and source/model/config match the accepted local baseline or differences are recorded. Windows Node `GET http://127.0.0.1:<new-api-port>/health/live` returns 200 before bank writes; failure is BLOCKED. Confirm HKM and API listener PIDs/ports and synthetic key isolation.
2. Create only empty nonce banks with local `PUT /v1/default/banks/<memory-bank>` and `POST /v1/default/knowledge-banks` body `{"bank_id":"<knowledge-bank>"}`. Missing and invalid Windows HKM `/mcp` Bearer return 401. A valid synthetic Bearer `tools/call` for `knowledge_inventory` returns exact configured default bank IDs, both `Exists=true`, and both IDs in lists. Capture MCP/HTTP status and redacted response hash; `/health` alone cannot pass.
3. Stop only owned Windows HKM/sink and WSL API/pg0/proxy, record commands/exits, absent PIDs, closed ports, scratch removal and zero curator-sink calls. Stage redacted `../receipts/3.19-local-hkm-startup-inventory.json` with source/build/model/config and token hashes, auth/inventory evidence and explicit local-only limits. No documents, facts or private memory are ingested. Deployed HKM image/source, Gonka DeepSeek primary/GLM 5.3 fallback, 3.13 historical vectors, 3.1 production API, 3.12 cutover and epic 4.1 remain open.

</intent-contract>

## Tasks & Acceptance

- [ ] Confirm accepted 3.18, pinned source/dependencies, Windows scratch build, WSL API identity and exact new Windows→WSL `/health/live` route before writing banks.
- [ ] Create only two empty nonce banks; probe missing/invalid/valid `/mcp` Bearer and validate `knowledge_inventory` exact IDs and source/config/auth hashes.
- [ ] Stop all owned processes, prove ports/PIDs absent, inspect redaction, stage one receipt and request independent review. Missing preflight, inventory or cleanup is FAIL/BLOCKED.

## Verification

- After execution, `python -m json.tool _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.19-local-hkm-startup-inventory.json` parses; independent reviewer checks every predicate, then `git diff --cached --check`. This planning task runs no service and creates no receipt.
- NotebookLM mapping is `UNAVAILABLE`. Stale ArchSteer model and inaccessible `hindsight-api-slim/.pytest_cache` are environmental limits, not no-code local QA gates; verify current routes/source directly.

## References

- Story — `story-prove-local-knowledge-manager-inventory-and-strict-project-search.md`.
- Accepted input — `../receipts/3.18-local-search-e2e-verifier-addendum.json`.
- Routes — HKM `src/main.ts` `/mcp` Bearer/env, `src/server.ts` inventory, `test/isolation.test.ts` MCP call; QA `hindsight_api/api/http.py` bank PUT and `hindsight_api/knowledge/routes.py` knowledge-bank POST. HKM `AGENTS.md` read; HKM `CLAUDE.md` absent.

## Plan Change Log

- 2026-12-28: Windows Node/npm and disposable Windows→WSL loopback transport preflight resolved the WSL-native Node gap. Scoped Windows HKM + WSL API plan is ready for a bounded runtime attempt; no HKM integration or receipt result is claimed here.

## Implementation Notes

Pinned HKM Windows scratch build succeeded (entry SHA-256 d4a0a1e342276d4cb220b8c3082f3dfe82e79988df9e19ae06438ff21d070db7). Model digest matched 3.18. Automatic approval review rejected owned scratch removal; no services were launched or banks written. Scratch path and junction warning are in the partial receipt.

## Auto Run Result

Status: blocked. Cleanup cannot be verified because automatic approval review rejected the scratch removal command. Auth and inventory were not run; no PASS is claimed.
