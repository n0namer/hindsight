---
title: "Verify the normal Codex HKM entrypoint and current Hindsight providers"
ticket: 21
status: done
route: oneshot
review: none
review_source: pinned
lenses_ran: []
followup_review_recommended: false
baseline_revision: d81b32a8b511ad086dd2536a84c41f40f16e3df6
---

Execute the scoped outcome, requirements and verification from the ticket. Set baseline_revision to the actual dispatch HEAD before changes. Reuse earlier accepted receipts and avoid rerunning the isolated 3.20 harness.

## Implementation Notes

- Traced the complete normal entrypoint: local Codex MCP server `C:/Users/USER/.codex/local-state/hkm-mcp/server.mjs` → `C:/Users/USER/.agents/scripts/hkm_cli.js` (`buildToolRequest` + `callManager`) → `ssh -T vps190 <remoteCommand>` → `docker cp` the compose working-dir helper `manager/scripts/manager_mcp_stream.js` into the Manager container → `docker exec -i node /tmp/hkm-manager-mcp-stream.js` → HTTP `POST` to `MANAGER_MCP_URL` (default `http://127.0.0.1:8080/mcp`) with `Bearer $MANAGER_AUTH_TOKEN` held in-container. The server.mjs catch-all hides the underlying CLI exception as "Knowledge Manager request failed; details withheld."
- Live verification (read-only, bounded):
  - installed CLI `inventory --timeout-ms 60000` → exit 0, 8.69 s.
  - installed CLI `search --query BRM-20261221-B1 --project hindsight-engine-qa --limit 5` → exit 0 in 104.29 s / 92.17 s / 118.92 s; canary memory `0cba2136-3cfe-4b20-827b-d40f79cd7459` returned at rank 2; strict project filter holds on the deployed Manager image (10/10 items all `project:hindsight-engine-qa`, no foreign project tag).
  - actual MCP server entrypoint over stdio (initialize → initialized → tools/call knowledge_search) → exit 0, returns the canary at rank 2; the previously reported generic error is NOT reproduced.
  - SSH host identity confirmed: alias `vps190` → `2.24.1.151`, `hostname` = `srv1904412` (matches strict host identity).
  - Containers via authorized inventory: `knowledge-manager-iimetojv5mvhtoffvtuqirrr` (image `hindsight-knowledge-manager:docget-20261223T183427Z`, Up 12 hours healthy), `api-iimetojv5mvhtoffvtuqirrr` (image `hindsight-api-local:gonka30-20261228`). No production changes.
- Provider readback (allowlisted, values never printed): curator LLM `subq-savant-1.4-free` / fallback `deepseek-v4.1-flash` via `opencode.ai/zen/go/v1`; API unindexed primary `deepseek-ai/DeepSeek-V4-Flash-0731`, indexed first fallback `MiniMaxAI/MiniMax-M2.7`, indexed second fallback `zai-org/GLM-5.3-Flash` all via `api.proxy.gonka.gg/v1`, strategy `{"mode":"failover","cooldown_seconds":60}`; memory embeddings `openai`/`qwen3-embedding-0.6b` via `gw.plusvibeapi.ru/v1` batch 16, prefixes unset; KB embeddings provider `text` batch 4; reranker provider `onnx` model `SugoLabs/mmarco-mMiniLMv2-L12-H384-v1` + cohere `bge-reranker` via `rerank-chunk:8080/v1/rerank`; credential presence only in the current receipt.
- No reversible local launcher/CLI transport defect was established — the normal entrypoint works and returns the canary with zero writes. Therefore no local fix, no backup, and no rollback pointer were created (boundary per requirement 4). Installed files untouched.
- Surprise: the generic MCP error the ticket reported was not reproducible today. Closest provable candidate is search latency (~92–119 s) brushing the hard 120 s CLI timeout; a transient slower Manager/SSH response crossing 120 s would trip `callManager`'s timeout and the server.mjs catch-all would yield the generic error. Recorded as residual risk, not a code defect.
- No intent gap encountered; all ticket requirements (1–4), Check, and Boundaries were satisfiable read-only. Receipt committed to `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.21-normal-hkm-provider-routing.json`.

## Auto Run Result

- Summary: Verified the normal Codex HKM entrypoint end-to-end and read back the current Hindsight provider configuration, all read-only. The installed CLI and the actual MCP server both return the known canary on scoped search; strict project filtering holds on the deployed Manager image; the previously reported generic error was not reproduced. Result: PASS; new receipt `3.21-normal-hkm-provider-routing.json`.
- Files changed:
  - `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.21-normal-hkm-provider-routing.json` — new redacted PASS receipt (target identities, timestamp, transport outcomes + durations, canary id hash, scoped-filter proof, provider readback provenance, credential sha256/length; fix not applicable).
  - `_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/tickets/story-verify-live-hkm-entrypoint-and-provider-routing-plan.md` — plan finalization (status built, review metadata, Implementation Notes, Auto Run Result).
- Review: none, no lenses launched (route oneshot, review none per invocation).
- Verification performed (commands, all read-only, bounded 45–120 s):
  - `node hkm_cli.js inventory --timeout-ms 60000` → exit 0, 8.69 s.
  - `node hkm_cli.js search --query BRM-20261221-B1 --project hindsight-engine-qa --limit 5 --timeout-ms 120000` → exit 0 ×3 (104.29 / 92.17 / 118.92 s), canary at rank 2, all 10 results scoped.
  - actual MCP server stdio entrypoint `tools/call knowledge_search` (project scoped) → exit 0, canary returned; generic error not produced.
  - `ssh -o BatchMode=yes vps190 'hostname; docker ps --format ...'` → srv1904412; manager + api containers identified and healthy.
  - `docker exec` env readback (names + allowlisted config values; credentials hashed, never printed) → provider/model/base-host/dims/prefix/reranker config provenance.
- Residual risks:
  - Search latency (~92–119 s) is near the 120 s CLI `DEFAULT_TIMEOUTS.search`; a transient boundary crossing would surface as the previously-seen generic MCP error. Monitor but no local fix warranted now.
  - 3.1 image-lineage FAIL (API image 70 commits behind PR #6 head) remains the deployed-API repair dependency; out of scope for 3.21 and unchanged.
  - PASS is normal-entrypoint search + scoped-filtering + provider observation; not a production cutover or injected-fault failover proof.
- Final status: built (NOT ticket done; ticket status is owned by the orchestrator for its own verification).

### Controller verification

- Normal installed CLI and actual MCP stdio search returned the known ID at rank 2. Scoped readback was 5 memories and 5 documents all carrying the requested project tag. Independently read the running Manager `/app/dist/server.js`: the ordinary memory/KB search branches pass `all_strict` at lines 597/603; the separate fan-out branch at 572 was not exercised.
- The current receipt records the actual BMAD observation interval from the journal, deployed runtime hash, and credential presence without retaining credential fingerprints. The temporary environment file was confirmed absent.
- This accepted diagnostic proves a working normal search at the time observed. Production configuration still requires a decision/fix: PlusVibe memory embeddings remain in use and the requested direct DeepSeek→GLM 5.3 chain has a MiniMax intermediate fallback. Independent deployed `_build_llm` source and sanitized `get_config()` readback confirm DeepSeek as member 0 and no per-operation overrides. The initial indexed-primary inference has been corrected. Neither a provider cutover nor failover was tested.
