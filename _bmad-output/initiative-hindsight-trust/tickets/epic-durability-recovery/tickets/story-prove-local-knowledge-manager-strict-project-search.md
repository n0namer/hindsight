---
id: 20
type: story
title: "Prove local Knowledge Manager strict project search"
parent: epic-durability-recovery
covers: [R1, R2]
after: [19]
refined: true
hitl: false
risk: high
---

# Prove local Knowledge Manager strict project search

## Description

Use the accepted 3.19 startup/auth/inventory receipt as a **recipe and identity checkpoint**, then start a fresh run-owned local HKM + QA API/pg0/Ollama setup with new nonce bank IDs. In one 5–20 minute run, prove real `/mcp` `knowledge_search` project isolation over three synthetic knowledge-bank documents: A, B and untagged. No 3.19 process, bank or secret is reused. This is local source behavior only; deployed HKM and production Gonka DeepSeek → GLM 5.3 routing remain separate.

## Requirements

1. **Fresh isolated setup** (R1, R2)
   **Given** accepted `../receipts/3.19-local-hkm-startup-inventory-v2.json` and the same reviewed HKM/API source, model and embedding configuration
   **When** Codex replays the safe launch from 3.19 with fresh nonce memory/knowledge banks, run-owned pg0, local API, HKM, Ollama proxy, HKM→API capture proxy and rejecting loopback curator sink
   **Then** it independently records current HKM source/build hash, API source/import hash, model digest, normalized config hash, loopback bind and synthetic token hashes, `/mcp` valid-Bearer inventory of both new banks, PID-to-listener ownership and zero curator-sink calls. Any source/config drift requires explicit revalidation; a missing 3.19 receipt, unsafe key/host or public curator URL is BLOCKED before document writes.

2. **Three searchable controls** (R1, R2)
   **Given** an empty disposable knowledge bank
   **When** Codex calls local `POST /v1/default/knowledge-banks/<bank>/ingest` with three distinct synthetic text documents and unique IDs: one tagged `project:<slug-a>`, one tagged `project:<slug-b>`, one with `tags:[]`
   **Then** each reaches searchable terminal status within a bounded wait, and direct local document readback confirms ID, content hash and exact tags. The texts share a predeclared searchable phrase and distinct markers. If ingest times out, reconcile operation/document status before retry; never duplicate into a shared bank. Unfiltered `/mcp` `knowledge_search` with predeclared queries must visibly return each corresponding ID as a positive control before any negative isolation claim.

3. **Strict A/B and untagged exclusion** (R1, R2)
   **Given** the three unfiltered positive controls
   **When** Codex calls local `/mcp` `knowledge_search` with `project=<A>` and `project=<B>` on the shared phrase and foreign/untagged marker queries
   **Then** A returns its own ID and zero B/untagged IDs; B returns its own ID and zero A/untagged IDs; scoped foreign/untagged marker queries return zero foreign/untagged IDs. The independent HKM→API proxy records both memory recall and knowledge-bank search calls with exact `project:<slug>` tag and `tags_match=all_strict`; redact Bearer and raw content. An empty scoped result without its unfiltered positive control, a mock, or only one direction cannot pass. Record MCP/HTTP statuses, returned ID hashes and per-case PASS/FAIL/SKIP.

4. **Separate receipt and cleanup** (R1, R2)
   **Given** any run result
   **When** Codex finishes within 5–20 minutes
   **Then** it stages only `../receipts/3.20-local-hkm-strict-search.json`, containing 3.19 v2 receipt hash, fresh source/build/model/config/auth hashes, bank/document/operation hashes, readback/positive/scoped search cases, captured `all_strict` evidence, zero curator calls, PID/port/data cleanup and limits. Stop only owned processes and remove scratch pg0; verify absent PIDs and closed ports. Raw text, credentials, bearer headers, bodies, vectors and private memory stay out of Git. This does not prove deployed HKM image/source, production provider routing, 3.13 historical vectors, 3.1 API image, 3.12 cutover or epic 4.1. Before any production claim, separately verify the deployed primary Gonka DeepSeek, fallback GLM 5.3 and approved host by readback.

Verify: Source routes are `src/server.ts` (`knowledge_inventory` and project-filtered `knowledge_search` with `all_strict`), `src/hindsight-client.ts` (memory recall and knowledge-bank search), and QA `hindsight_api/knowledge/routes.py` (create/ingest/search/operation/document). Use local `/mcp` Bearer, never `hkm.cmd` or central Manager. Independently review the redacted staged receipt. If source, safe local auth or the 3.19 startup recipe cannot be reproduced, return a concrete blocker; do not infer continuity from a prior PID, bank or secret.

## Boundaries

- write_scope: run-owned local HKM/API/pg0/proxies/sink with the pinned existing HKM dist entry; unique synthetic local banks/documents; new redacted `../receipts/3.20-local-hkm-strict-search.json` only.
- read_scope: accepted 3.19 receipt, pinned HKM source/rules, current QA API routes, local model identity.
- Must not change: 3.19 receipt, either source repository, shared services/banks, `hkm.cmd`, SSH/VPS, deployed Manager, Coolify, production provider settings or secrets.

## References

- prerequisite — story-prove-local-knowledge-manager-inventory-and-strict-project-search.md; accepted `../receipts/3.19-local-hkm-startup-inventory-v2.json` required
- HKM source — `C:\Users\USER\Documents\DEV\hindsight-knowledge-manager\src\server.ts`, `src/hindsight-client.ts`, `test/isolation.test.ts` at `02a98dd4f068a48deaebdce469f5cca4a1646da8`
- QA source — `hindsight-api-slim/hindsight_api/knowledge/routes.py`

## Notes

- NotebookLM mapping is `UNAVAILABLE`; no upload. HKM was not queried for memory. Local synthetic search cannot establish production provider or deployment identity.
