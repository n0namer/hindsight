---
title: 'Prove local Knowledge Manager strict project search'
type: 'chore'
ticket: '20'
created: '2026-12-29'
status: done
baseline_revision: 12144543ae6fe6335b0b396eeb28546c1b9dc804
route: 'oneshot'
route_source: 'pinned'
risk: 'high'
review: 'none'
review_source: 'pinned'
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context: []
warnings: [oversized]
deferred: []
---

<intent-contract>

## Intent

**Problem:** 3.19 proved local HKM startup/Bearer auth/inventory but ingested no documents and searched nothing. 3.20 must prove real local `/mcp` `knowledge_search` project isolation over three synthetic knowledge-bank documents (A, B, untagged) in one 5–20 minute run, with fresh nonce banks and an independent HKM→API capture proxy proving `project:<slug>` + `tags_match=all_strict` on both memory recall and knowledge-bank search.

**Approach:** Replay the accepted 3.19 v2 recipe as identity checkpoint and launch template: pinned HKM `02a98dd4f068a48deaebdce469f5cca4a1646da8` after backing up generated `dist` and rebuilding via `npm run build` at pinned HEAD, then using Windows `node.exe C:\Users\USER\Documents\DEV\hindsight-knowledge-manager\dist\main.js` from `C:\Users\USER\AppData\Local\Temp\opencode`, run-owned WSL Hindsight API `127.0.0.1:<port>` on embedded `pg0://<nonce>:<port>`, owned loopback embedding proxy→Ollama upstream `http://172.29.96.1:11434` (model `qwen3-embedding:0.6b`, dim 1024), independent HKM→API capture proxy between HKM and API, rejecting loopback curator sink (zero calls), fresh nonce memory/knowledge banks. Ingest A (`project:<slug-a>`), B (`project:<slug-b>`), untagged (`tags:[]`) via `POST /v1/default/knowledge-banks/<bank>/ingest`; run unfiltered positive controls then scoped A/B and foreign/untagged exclusion searches via `/mcp`; capture `all_strict` evidence; cleanup owned processes + scratch pg0; stage only `../receipts/3.20-local-hkm-strict-search.json`. Local source behavior only; no deployed HKM/production routing claim.

## Boundaries & Constraints

**Always:** Verify exact accepted `../receipts/3.19-local-hkm-startup-inventory-v2.json` exists and hash it as the identity checkpoint; snapshot HKM source head `02a98dd4...`, prior dist entry SHA-256 `d4a0a1e342276d4cb220b8c3082f3dfe82e79988df9e19ae06438ff21d070db7` and fresh all-module build manifest (including `dist/server.js` and `dist/hindsight-client.js`), QA source tree `2c6196a9...`, import path `/mnt/c/Users/USER/Documents/DEV/hindsight-engine-qa/hindsight-api-slim/hindsight_api/__init__.py`, model digest, config SHA, all before launch; the intentional dist rebuild is explicitly allowed and revalidated; unexpected source/model drift = BLOCKED. Launch HKM with sanitized allowlist env (no inherited NODE_OPTIONS/DOTENV_*/production keys; `PLUSVIBE_API_KEY` excluded), non-repository cwd, synthetic tokens (store hashes only). WSL API with `HINDSIGHT_API_ENABLE_KB=true`, `HINDSIGHT_API_LLM_PROVIDER=none`, both memory and KB embeddings openai→owned proxy (dims 1024; `HINDSIGHT_API_KB_EMBEDDINGS_PROVIDER`, `HINDSIGHT_API_KB_EMBEDDINGS_MODEL`, `HINDSIGHT_API_KB_EMBEDDINGS_BASE_URL`, `HINDSIGHT_API_KB_EMBEDDINGS_DIMENSIONS`), extraction chunks, reranker rrf, tenant extension unset, empty scratch `.env`, `HOME=<scratch>`, fresh db port. Unique run nonce bank IDs; full PID/port ownership on Windows and WSL. `knowledge_search` via local `/mcp` Bearer only — never `hkm.cmd`, SSH/VPS, or central Manager. Redact Bearer, bodies, vectors, raw text in capture; record SHA-256 hashes + exact tag/tags_match fields. Cleanup: stop only owned processes, remove scratch pg0, prove absent PIDs + closed ports, HKM tracked source/HEAD unchanged; backup and rebuilt generated artifact manifest recorded, curator sink count 0.

**Never:** Reuse any 3.19 process, bank, secret, PID or port. Never duplicate documents into a shared bank; each of the three docs has a unique ID. Never edit tracked HKM/API source. The run is authorized to back up and rebuild the generated local HKM dist and write the new receipt. No `hkm.cmd`, SSH/VPS, deployed Manager, Coolify, production provider settings/secrets, or shared services/banks. No production/deployed/provider-routing claim from this local proof. Do not use `blocked` unless a real blocker (missing 3.19 receipt, unsafe key/host, public curator URL, source drift) stops the run before document writes.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| HAPPY_PATH | three docs searchable; unfiltered `/mcp` knowledge_search on shared phrase | each doc's own ID returned (positive controls) | retry ingest/verify operation status; never duplicate into shared bank |
| STRICT_A | `/mcp` knowledge_search project=<slug-a> on shared phrase + foreign marker | only A's ID; zero B/untagged; capture shows `all_strict` | empty scoped result without its positive control = FAIL |
| STRICT_B | project=<slug-b> on shared phrase + foreign marker | only B's ID; zero A/untagged | empty scoped result without its positive control = FAIL |
| UNTAGGED_EXCL | scoped foreign/untagged marker queries | zero foreign/untagged IDs returned | FAIL |
| INGEST_TIMEOUT | op not terminal within bound | reconcile operation/document status before retry | never duplicate into a shared bank |

</intent-contract>

## Code Map

- `C:\Users\USER\Documents\DEV\hindsight-knowledge-manager\src\server.ts` -- `knowledge_search` (192-239): builds `tags=["project:"+slug(project)]` (201) and passes `tagsMatch:"all_strict"` to `client.recall` (206) and `client.searchKnowledge` (212). `knowledge_inventory` (96).
- `C:\Users\USER\Documents\DEV\hindsight-knowledge-manager\src\hindsight-client.ts` -- `recall` (62-80) and `searchKnowledge` (168-186): POST `/v1/default/banks/<id>/recall` and `/v1/default/knowledge-banks/<id>/search`, send `tags` + `tags_match` only when tags present. `ingestKnowledgeText` (155-160) POST `/ingest`. Base URL from `HINDSIGHT_API_URL`.
- `C:\Users\USER\Documents\DEV\hindsight-knowledge-manager\src\main.ts` -- `/mcp` Bearer auth (MANAGER_AUTH_TOKEN), bank ids from `MEMORY_BANK_ID`/`KNOWLEDGE_BANK_ID`, curator sink via `CURATOR_LLM_BASE_URL`.
- `C:\Users\USER\Documents\DEV\hindsight-knowledge-manager\test\isolation.test.ts` -- JSON-RPC `/mcp` shape: `tools/call` `knowledge_search` args `{query, project}`; asserts `tags=["project:<slug>"]`, `tagsMatch="all_strict"`, no untagged/foreign leak.
- `hindsight-api-slim\hindsight_api\knowledge\routes.py` -- create_bank (586), ingest_texts (779-812, `items:{document_id,text,tags}`, sync default), get_document (888), list_documents (820), search (1077-1110, `tags`/`tags_match`), operations (932-1038).
- `hindsight-api-slim\hindsight_api\pg0.py` + `config.py:1341` -- `pg0://` boots embedded postgres; `HINDSIGHT_API_EMBEDDINGS_OPENAI_*` env.

## Tasks & Acceptance

**Execution:**
- [x] Preflight: verify 3.19 v2 receipt present+hashed; snapshot HKM head/entry/config/model/QA tree + import; back up prior generated dist, npm run build, verify dist/server.js all_strict in all three call sites, hash every generated JS module and run focused isolation tests; check node, temp cwd, WSL venv, Ollama `http://172.29.96.1:11434` (200); pick fresh nonce, ports, scratch, synthetic keys.
- [x] Launch owned stack: WSL API + embedded pg0 (`pg0://<nonce>:<db>`), embedding proxy→Ollama upstream, HKM→API capture proxy, rejecting Windows loopback curator sink, Windows HKM with sanitized env; record PID→listener ownership, `/health/live` 200 from Windows.
- [x] Create fresh nonce memory + knowledge banks; probe `/mcp` missing/invalid/valid Bearer; ungated inventory confirms both banks.
- [x] Ingest 3 docs (A/B/untagged) with unique IDs into the one nonce knowledge bank; verify each reaches searchable terminal; direct document readback confirms ID/content-hash/tags.
- [x] Poll unfiltered `/mcp` knowledge_search positive controls (shared phrase + per-doc markers) with bounded retries until each corresponding ID is returned; do not proceed to negative/strict acceptance until positives pass.
- [x] Scoped `/mcp` knowledge_search project=<slug-a> and project=<slug-b>: own ID present, zero foreign/untagged; scoped foreign/untagged marker queries return zero; capture proxy shows `project:<slug>` + `tags_match=all_strict` on both recall and knowledge search; record MCP/HTTP statuses, ID hashes, per-case PASS/FAIL/SKIP.
- [x] Cleanup: stop only owned Windows HKM/sink and WSL API/pg0/proxy/capture; remove scratch pg0; verify absent PIDs + closed ports + HKM tracked source unchanged and new build manifest retained + zero curator sink calls; stage only `../receipts/3.20-local-hkm-strict-search.json` (redacted, with limits).

**Acceptance Criteria:**
- Given accepted 3.19 v2 receipt as recipe, when the above run completes in 5–20 minutes, then the staged 3.20 receipt captures fresh source/build/model/config/auth hashes, bank/doc/op hashes, readback, positive + scoped search cases, `all_strict` capture evidence, zero curator calls, cleanup and limits.
- Given three searchable docs, when A and B scoped searches run, then each returns its own ID only with zero foreign/untagged IDs, and untagged doc never leaks under project scope.
- Given any run result, when finished, then only the new receipt is written; no ticket/source file, no raw text/credentials/bearers/vectors, no shared services touched.

## Implementation Notes

Oneshot route: single 5–20 min local proof run producing one redacted receipt; no production/deployed claim. Execution drives all service/bank/search/cleanup steps; this planning step writes no service and no receipt.

### Run-4 execution (build-auto 2026-12-29, one successful local proof)

**Identity checkpoint & rebuild.** Accepted 3.19 v2 receipt present, hashed `2ca81d36...` (file unchanged end-to-end; historical `3.19-local-hkm-startup-inventory.json` still `54800afe...`). Pinned HKM head `02a98dd4...` confirmed `git status` unchanged (`?? .archsteer/, ?? _bmad/` only). The prior generated dist was stale (attempt 3 recorded `tags_match=all`); backed it up to `C:/Users/USER/AppData/Local/Temp/opencode/t320/dist-backup-attempt4` (24 files) and ran `npm run build` at pinned HEAD (exit 0). Rebuilt `dist/server.js` now has `all_strict` at lines 150, 156 and 201; full 8-module `.js` manifest captured in the receipt (`server.js 0fa3ddf8...`, `main.js d4a0a1e3...` unchanged entry, `hindsight-client.js cdbf6705...`). `npm test` 64/64 pass, including the three project-scoped isolation tests asserting `tags=["project:<slug>"]` + `tagsMatch="all_strict"`.

**Preflight facts (unchanged vs local baseline).** HKM source unchanged; QA `hindsight-api-slim` tree still `2c6196a9...` (recovery commit `12144543ae` touched only plan+story); model digest `ac6da0df...` for `qwen3-embedding:0.6b`; Ollama `http://172.29.96.1:11434` 200; WSL venv `hindsight-api-slim-qa-20261211/.venv` present; Windows `node.exe` v26.13.1.

**Fresh run-owned stack (nonce `320-20261229-43161`).** WSL API on `127.0.0.1:43161` with embedded pg0 `pg0://wire320-mem-320-20261229-43161:43162`, **KB embeddings set from first launch** alongside memory embeddings (openai→owned proxy `43163`→Ollama, dims 1024, model `qwen3-embedding:0.6b`), `HINDSIGHT_API_ENABLE_KB=true`, LLM provider none, chunks extraction, rrf reranker. Capture proxy `43164` (HKM→API), rejecting curator sink `43165` with **counter zeroed at start**. Windows HKM `43166` launched from non-repository cwd with sanitized allowlist env (no inherited NODE_OPTIONS / DOTENV_* / PLUSVIBE). Synthetic tokens only, hashes in receipt.

**Surprise/root-cause (attempt-3 symptom explained).** Unfiltered `/mcp` `knowledge_search` returned empty even after docs were ready, while identical direct API calls returned the 3 IDs. Root cause: the API gzips responses when the client advertises `Accept-Encoding: gzip` and the capture proxy forwarded the gzip bytes back to HKM **without** `Content-Encoding`, so HKM's JSON parse silently yielded zero documents. Scoped searches passed because their smaller bodies stayed under the gzip threshold. Fixed by having the capture proxy strip `accept-encoding` on forwarded requests (verified: gzip body `1f8b08..` vs plain `7b2272..`); after the fix, unfiltered positives passed on attempt 1 and 10/10 direct probes returned all 3 IDs. The prior stale dist (tags_match=all) is a second, independent cause of the attempt-3 scoped leak; the rebuilt dist fixes it.

**Evidence (verified end-to-end).** Ingest 3 synthetic docs (A `project:alpha-app`, B `project:beta-app`, untagged) → 200; readback confirms each ID, content, tags, `status:"ready"`. `/mcp` Bearer probe: missing/wrong 401, valid inventory 200 with both banks. Unfiltered positive controls 4/4 PASS (shared, marker-a, marker-b, marker-u). Scoped cases 6/6 PASS: project=alpha-app and beta-app each return only their own ID, zero foreign/untagged on shared + foreign-marker + untagged-marker queries. Capture proxy recorded 6 `knowledge_search` + 6 `memory_recall` calls, all with `tags=["project:alpha-app"|"project:beta-app"]` and `tags_match="all_strict"`; `tags_match_values_seen=["all_strict"]`. Curator sink calls 0 (counter initialized 0).

**Cleanup & receipt.** Only owned processes stopped: WSL api/embed/capture/sink PIDs absent, pg0 killed, ports 43161–43165 closed, scratch `/tmp/t320-320-20261229-43161` removed; Windows HKM pid 52148 absent, port 43166 closed. HKM tracked source/HEAD unchanged. Staged single redacted `../receipts/3.20-local-hkm-strict-search.json` (`PASS_LOCAL_STRICT_SEARCH`) with fresh source/build/model/config/auth hashes, bank/doc/op evidence, readback, positive + scoped cases with per-case PASS, `all_strict` capture evidence, zero curator calls, cleanup + limits. No raw text/credentials/bearers/vectors; token hashes only. The plan frontmatter retains `baseline_revision 708b2cf85b...` and route/review pins (`oneshot`, `none`); the run was routed oneshot with no subagents per the pinned project customization.


## Plan Change Log

## Recovery after run 20261229-012134-ca02, attempt 3

Attempt 3 was stopped on its token budget. The redacted controller partial is `.bmad-loop/runs/20261229-012134-ca02/3.20-attempt3-controller-partial.json`. Three documents reached ready; all six scoped cases returned a forbidden ID. The capture records `tags_match=all` and `dist/server.js` disagrees with pinned `src/server.ts` (`all_strict`). Initial unfiltered controls were empty, whereas later direct API tests found the three documents. The cause of the timing difference is not proven. The original run services and HKM listener were stopped. Curator sink count and complete disposable data removal were not established. Do not mark the previous attempt PASS.

Recovery is authorized to back up the generated HKM `dist` outside the repo, run the sibling checkout's existing `npm run build` at pinned HEAD, verify source remains unchanged, and run `npm test` (or its focused isolation test). Check every runtime module hash plus all three strict-filter call sites; explicitly revalidate the changed build against 3.19. Only the generated local build may change. Keep the prior build available for rollback.

Reuse the actual attempt-3 harness at `C:/Users/USER/AppData/Local/Temp/opencode/t320/` (not its old state, secrets, IDs, services or ports). Copy scripts to a fresh run directory and adapt nonce and ports; the corrected `t320_api_restart.sh` has the KB embedding variables that must be set from the first launch, alongside memory embeddings. The previous shell helpers were slow with nested quoting: prefer a script file, direct subprocess arguments, and one orchestrated run with cleanup in finally. Initialize the rejecting sink's counter file at zero when it starts so a zero call count is verifiable. Poll unfiltered controls until each ID is actually returned with bounded retries before scoped checks. The receipt must distinguish actual failure from unverified conditions. Use the existing plan; do not generate another harness from scratch or introduce subagents.


## Review Triage Log

## Verification

**Commands:**
- `python -m json.tool _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.20-local-hkm-strict-search.json` -- expected: parses cleanly.
- `git status --short` (root) -- expected: only the new receipt + this plan file; no tracked source edits; HKM tracked status/HEAD same as preflight, generated dist intentionally rebuilt and backed up.
- `git diff --cached --check` after staging -- expected: no whitespace errors.

**Manual checks:**
- Receipt predicates: all fresh hashes recorded; per-case PASS/FAIL/SKIP present; curator_sink_call_count 0; cleanup shows absent PIDs + closed ports for every owned process; cur/inventory/positive/scoped evidence present; 3.19 v2 receipt hash recorded and file unchanged; limits list excludes deployed/production claims.
- NotebookLM `UNAVAILABLE` (no upload); HKM not queried for memory; no production identity/routing claim.

## Auto Run Result

Status: built.

- **Implemented change:** One-shot local proof (attempt 4) that real `/mcp` `knowledge_search` enforces strict project isolation over three synthetic knowledge-bank documents (A `project:alpha-app`, B `project:beta-app`, untagged) in a fresh run-owned stack: rebuilt HKM dist at pinned HEAD (`dist/server.js` now `all_strict` at 150/156/201; stale `tags_match=all` build replaced and backed up), WSL API + embedded pg0 + owned embedding proxy→Ollama + HKM→API capture proxy + rejecting curator sink (counter zeroed at start), Windows HKM with sanitized env. Auth/inventory checkpoint reproduced (401/401/200, both banks exist), 3 docs ingested + readback verified, unfiltered positive controls 4/4 PASS, scoped A/B + untagged exclusion 6/6 PASS with capture-proxy proof of `tags=["project:<slug>"]` + `tags_match="all_strict"` on both memory recall and knowledge search, curator sink calls 0, only owned processes stopped and scratch removed, HKM tracked source unchanged.
- **Files changed (one line each):**
  - `tickets/epic-durability-recovery/tickets/story-prove-local-knowledge-manager-strict-project-search-plan.md` — status in-progress→in-review, execution checkboxes checked, Run-4 Implementation Notes appended (root cause of attempt-3 unfiltered-empty/gzip capture-proxy fix).
  - `tickets/epic-durability-recovery/receipts/3.20-local-hkm-strict-search.json` — new redacted receipt, `PASS_LOCAL_STRICT_SEARCH`, staged as the only output artifact.
- **Review:** none, no lenses launched (pinned `review: none`; no subagents per project customization).
- **Verification performed:**
  - `npm test` at pinned HKM HEAD: 64/64 pass (incl. project-scoped all_strict isolation tests).
  - `dist/server.js` contains `tagsMatch:"all_strict"` at lines 150, 156, 201; full 8-module dist `.js` SHA-256 manifest captured.
  - `python -m json.tool …/receipts/3.20-local-hkm-strict-search.json` parses cleanly (exit 0).
  - `git status --short`: only the plan file modified + the new receipt untracked; HKM checkout HEAD/status/entry unchanged; `git diff --cached --check` clean.
  - Manual receipt inspection: per-case positive (4/4) and scoped (6/6) PASS, `tags_match_values_seen=["all_strict"]`, project tags `project:alpha-app`/`project:beta-app`, curator sink 0, cleanup shows absent PIDs + closed ports for every owned process, dist backup path recorded, limits exclude deployed/production claims.
- **Residual risks:** This proves local source behavior only — deployed HKM image/source, production provider routing (Gonka DeepSeek primary / GLM 5.3 fallback), 3.13 historical vectors, 3.1 API image, 3.12 cutover and epic 4.1 remain unproven and are explicitly excluded in the receipt limits. Unfiltered positive controls initially returned empty until the capture proxy stopped forwarding API gzip; the fixed proxy and rebuilt dist are the loopback-harness behavior, not a tracked-source change.

### Controller verification

- BMAD run `20261229-035519-62c9` recorded baseline `12144543ae6fe6335b0b396eeb28546c1b9dc804`; the carried-over plan baseline was corrected to this exact dispatch SHA after the run completed. The worker receipt and runtime evidence remain intact.
- Independently checked the fresh eight-module dist manifest against disk and the unchanged 3.19 v2 receipt hash. Real search results matched all four positive controls and all six scoped cases; capture shows six scoped memory and six scoped knowledge requests with `all_strict`, all HTTP 200. The independent gzip/identity probe proved the discarded Content-Encoding header caused the initial empty unfiltered result.
- A direct inventory read before teardown returned exactly three unique ready document IDs; the repeated ingest response had three unchanged identifiers and zero async operations. Sink count was zero. After teardown ports 43161–43166 were closed and the disposable pg0 data path was absent. No additional write or replay was required.
