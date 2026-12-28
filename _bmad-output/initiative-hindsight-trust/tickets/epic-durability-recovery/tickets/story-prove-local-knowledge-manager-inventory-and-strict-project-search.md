---
id: 19
type: story
title: "Prove local Knowledge Manager startup, auth and inventory"
parent: epic-durability-recovery
covers: [R1, R2]
after: [18]
refined: true
hitl: false
risk: medium
---

# Prove local Knowledge Manager startup, auth and inventory

## Description

After accepted local API search `../receipts/3.18-local-search-e2e-verifier-addendum.json` (`PASS_LOCAL_SEARCH_E2E`), prove one run-owned **Windows** Knowledge Manager process reaches a run-owned **WSL** Hindsight API on `http://127.0.0.1:<unique-api-port>`, enforces `/mcp` Bearer auth and inventories only its unique local memory and knowledge banks. A disposable transport preflight already showed Windows Node GET to a WSL Python listener on `127.0.0.1:36649` returned HTTP 200 with the exact nonce, and the port closed after owned cleanup; it did not test HKM integration. This 5–20 minute startup proof creates no A/B documents or search-isolation claim; 3.20 owns that separate run. `hkm.cmd` reaches VPS over SSH and is excluded.

## Requirements

1. **Safe local launch** (R1, R2)
   **Given** HKM checkout `C:\Users\USER\Documents\DEV\hindsight-knowledge-manager` at `02a98dd4f068a48deaebdce469f5cca4a1646da8`, its `AGENTS.md` and `package.json` (`npm run build`, `npm start`), plus the current QA API checkout and accepted 3.18 addendum
   **When** Codex builds HKM with Windows `node.exe` v26.13.1 and `npm.ps1` v11.20.0 in a run-owned Windows scratch source copy, and launches one disposable QA API/pg0/Ollama proxy inside WSL and one HKM on Windows, each on distinct free loopback ports
   **Then** it records exact HKM Git/source/built-entry hashes, QA API Git/source-tree/import identity, model endpoint/digest, full normalized embedding config hash, process commands and PID-to-listener ownership on both hosts. Recheck Windows→WSL `127.0.0.1:<api-port>` reachability before bank writes. Set Windows HKM `HOST=127.0.0.1`, unique `PORT`, `ALLOWED_HOSTS=127.0.0.1,localhost`, `HINDSIGHT_API_URL=http://127.0.0.1:<api-port>`, unique `MEMORY_BANK_ID` and `KNOWLEDGE_BANK_ID`, and synthetic run-only `MANAGER_AUTH_TOKEN`, `HINDSIGHT_API_TENANT_API_KEY`, `CURATOR_LLM_API_KEY`. Point `CURATOR_LLM_BASE_URL` to a run-owned rejecting Windows loopback sink and assert zero calls; never use a public curator or production key. Record only token hashes. WSL API `HINDSIGHT_API_TENANT_EXTENSION` stays unset, built-in default allowed. If safe binding, key isolation, build, cross-host reachability or API import fails, stop BLOCKED before any bank write.

2. **Auth and owned inventory** (R1, R2)
   **Given** empty run-owned pg0
   **When** Codex creates one nonce-derived memory bank with `PUT /v1/default/banks/<memory-bank>` and one nonce-derived knowledge bank with `POST /v1/default/knowledge-banks`, then calls the local HKM `/mcp` endpoint
   **Then** missing and invalid Bearer requests return 401, while the synthetic valid Bearer can call `knowledge_inventory`; its `defaultMemoryBankId` and `defaultKnowledgeBankId` equal the nonce IDs, both exist, and its bank lists contain the owned IDs. Record MCP/HTTP statuses, redacted response hash and bank IDs/counts. No documents, facts or private memory are ingested. A 200 `/health` alone is insufficient.

3. **Receipt and cleanup** (R1, R2)
   **Given** PASS, FAIL or BLOCKED
   **When** Codex finishes within 5–20 minutes
   **Then** it stops only owned HKM/API/pg0/proxy/sink, records shutdown exit codes, absent PIDs and closed listeners, removes scratch build/data, and stages redacted `../receipts/3.19-local-hkm-startup-inventory.json` with source/build/model/config and token hashes, auth/inventory evidence, sink call count and limits. Raw credentials, bearer headers, request bodies and private text stay out of Git. A rerun uses fresh IDs and pg0. This local startup proof does not establish deployed HKM image/source, 3.13 historical vectors, 3.1 production API lineage, 3.12 cutover or epic 4.1 QA acceptance. Production provider routing still requires independent readback of approved Gonka DeepSeek primary and GLM 5.3 fallback on the deployed Manager.

Verify: Windows `node.exe`/`npm.ps1` and installed HKM dependencies are present; copy source/tsconfig/package files into owned Windows scratch and use only that copy for `npm run build`/`npm start`, with read-only access to the existing dependency tree. `src/main.ts` binds configured host/port and requires `/mcp` Bearer; `src/server.ts` implements inventory; `src/hindsight-client.ts` lists both bank types. Use the actual local MCP `tools/call` request with Bearer (as in `test/isolation.test.ts`), not `hkm.cmd`. Hindsight `hindsight_api/knowledge/routes.py` enables local knowledge banks; set `HINDSIGHT_API_ENABLE_KB=true`. Reconfirm Windows Node can reach the new WSL API loopback URL and record exact host/port/status before writing banks. Parse and independently review the staged receipt; missing inventory or cleanup is not PASS. A later 3.20 may reuse the documented harness recipe and hashes, but must start new run-owned processes/banks and recheck identity rather than inherit runtime state.

## Boundaries

- write_scope: run-owned Windows scratch HKM build/process and rejecting sink; run-owned WSL API/pg0/Ollama proxy; unique empty local banks; new redacted `../receipts/3.19-local-hkm-startup-inventory.json` only.
- read_scope: QA AGENTS.md/CLAUDE.md, accepted 3.18 addendum, HKM AGENTS.md/source/tests at pinned SHA, current QA API routes and installed local Ollama model identity.
- Must not change: either source repository, shared services/banks, `hkm.cmd`, SSH/VPS, deployed Manager, Coolify, production provider settings or secrets.

## References

- accepted local API — `../receipts/3.18-local-search-e2e-verifier-addendum.json`
- HKM source — `C:\Users\USER\Documents\DEV\hindsight-knowledge-manager\AGENTS.md`, `package.json`, `src/main.ts`, `src/server.ts`, `src/hindsight-client.ts`, `test/isolation.test.ts` at `02a98dd4f068a48deaebdce469f5cca4a1646da8`; HKM `CLAUDE.md` is absent
- next proof — story-prove-local-knowledge-manager-strict-project-search.md (3.20)

## Notes

- NotebookLM mapping is `UNAVAILABLE`; no upload. HKM was not queried for memory in this PO task. The local HKM source and the deployed image/source differ; this receipt is scoped to the local checkout. Windows→WSL transport preflight proved loopback reachability only, not HKM runtime or inventory.
