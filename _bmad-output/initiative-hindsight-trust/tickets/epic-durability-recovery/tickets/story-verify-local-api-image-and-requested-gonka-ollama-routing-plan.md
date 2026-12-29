---
title: "Prepare a pinned local API image and verify Ollama and Gonka routing"
ticket: 22
status: done
route: oneshot
review: none
review_source: pinned
lenses_ran: []
followup_review_recommended: false
baseline_revision: eb14223ccd95f580b5b9d94cafd691d856988ebf
---

Execute the scoped ticket against the cached pinned base and exact accepted PR6 package; set baseline_revision to actual dispatch HEAD before changes. Reuse earlier local QA receipts and keep production gates unchanged.

## Implementation Notes

### Run (build-auto 2026-12-29, oneshot, no subagents)

**Req 1 - pinned local API image (PASS).**
- Base verified present locally: `images.hindsight.ai/hindsight:1.3.1`, image ID/digest `sha256:b664c5365079f9c782f89d1bbe765709534c973bf02bd60c8f1fdcca9625aba3` exactly matches the ticket's cached pin; revision label `931ace5e...`; package lives at `/app/api/hindsight_api`; USER=hindsight, WD=/app, CMD=/app/start-all.sh.
- Exact PR6 package source `6d9814a4cd507971e9c82b24d0181f75391b97e3`, subtree `hindsight-api-slim/hindsight_api` = **403 files, 9,208,503 bytes** (matches "about 9 MB").
- **Critical byte-exactness fix:** `git archive` produced CRLF (core.autocrlf=true on this host): api/http.py came out 513,262 bytes vs 502,422 in the blob (exactly one byte per its 10,840 lines). `git show <pr6>:<path>` returns the exact LF blob. Rebuilt the context from `git show` per-file, byte-exact, verified 0 mismatches before `docker build`.
- Build: `docker build --network none --pull=false --no-cache`; base layer **CACHED** (no download/rebuild); `COPY --chown=1000:1000 hindsight_api/ /app/api/hindsight_api/`; labels `org.opencontainers.image.revision=6d9814a4...` + `io.hindsightqa.base.digest=sha256:b664c536...`.
- Candidate image: **`sha256:f7edd67a897a666e2e56670bf156984d101ee12e93525183f496ec333fff0b97`** (`t322-pr6-overlay:local`). Manifest: **403/403 byte-identical** to Git blobs at PR6; `__pycache__` (2 files) created by import, nothing else differs. Runtime import origin `/app/api/hindsight_api/__init__.py`.
- All **five 3.1 PR6 markers MATCH** (api/http.py, engine/embeddings.py, engine/memory_engine.py, engine/retain/embedding_utils.py, engine/task_backend.py).

**Req 2 - candidate runtime, Ollama + vector wire (PASS).**
- Fresh run-owned container `t322-7308-primary` on loopback **127.0.0.1:43377**, disposable embedded pg0 (`pg0://...`), sanitized env, memory embeddings set to OpenAI-compatible Ollama-only (qwen3-embedding:0.6b, **1024d**, query prefix `Instruct: Retrieve relevant passages for the given query.\nQuery: `, passage prefix `""`), retain extraction `chunks` (vector-only path), reranker `rrf`.
- Ollama reachable **from the container** at `172.29.96.1:11434`; pinned model digest `ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d` (matches 3.11/3.15/3.18 accepted evidence).
- `/health/live` 200; `/health/ready` 200 `{"status":"healthy","database":"connected","embeddings":{"status":"healthy","provider":"openai"}}`.
- One finite vector wire: retain (async false) 200 → list 200 → recall 200 with **known-ID match** (memory `400f9c3e-...` returned). All embeddings traces show only `qwen3-embedding:0.6b` (embedding_query/embedding_document) - **zero external embedding traffic**.

**Req 3 - Gonka chain (PASS with live primary + GLM fallback).**
- Requested chain configured via env: unindexed DeepSeek primary `HINDSIGHT_API_LLM_PROVIDER/MODEL/BASE_URL`, indexed member 1 GLM `HINDSIGHT_API_LLM_1_*`, `HINDSIGHT_API_LLM_STRATEGY={"mode":"failover","cooldown_seconds":60}`; **no MiniMax slot, no per-op override** (retain/reflect/consolidation members all 0).
- Runtime `get_config()` inside the candidate confirms: primary `deepseek-ai/DeepSeek-V4-Flash-0731`, members `[(openai, zai-org/GLM-5.3-Flash, api.proxy.gonka.gg/v1)]`, strategy failover/60, retain/reflect/consolidation = 0. Source `_build_llm` (engine/memory_engine.py) wraps base with `MultiLLMProvider([base, *extra], strategy)`.
- GONKA_API_KEY passed into docker by **env name only** (`-e HINDSIGHT_API_LLM_API_KEY`), never in argv/logs/receipt/image. Direct bounded probes from the container: DeepSeek 200 in 4.6s; GLM 200 in 13.3s (cold start).
- **Primary live proof:** one bounded synthetic LLM op (`POST /v1/default/banks/<bank>/memories/dry-run-extract`, `retain_extraction_mode=concise`) → HTTP 200, real fact extraction, tokens 3012/125/3137 (thoughts 248). `GET /llm-requests` trace attributes `retain_extract_facts` to **`deepseek-ai/DeepSeek-V4-Flash-0731` status=success**. Consolidation also used DeepSeek.
- **GLM fallback live proof:** controlled primary-unavailable container `t322-1556-fallback` (port 43378) with `HINDSIGHT_API_LLM_BASE_URL=http://127.0.0.1:59999/v1` (dead port) while GLM stays on real gonka; same dry-run-extract → HTTP 200, tokens 3171/123, fact+entities extracted. `llm-requests` trace shows 4× `deepseek-ai/...` **error** then `zai-org/GLM-5.3-Flash` **success** for the same `retain_extract_facts` scope - real failover through the actual Hindsight chain, not config inference.
- Note: `POST /health/llm` returned `unreachable`/`timeout` because its per-config probe cap (10 s, `_LLM_PROBE_TIMEOUT_SECONDS`) is below cold-start Gonka latency (DeepSeek ~4.6-?s first call, GLM ~13.3s). Reachability was proven independently by the live dry-run tokens + direct bounded probes; the 10 s probe is not treated as a provider failure signal.

**Req 4 - cleanup (owned-only).**
- Both run-owned containers stopped and removed; loopback ports 43377/43378 confirmed closed; build context and PR6 tar removed; **no Docker prune**, no shared services touched, no VPS/Coolify/API/DB config change, no push/merge.
- Candidate image **retained by immutable ID** `sha256:f7edd67a...` with compact recipe (recorded in receipt).
- Working tree: only the plan file modified + the new receipt; no tracked source edits; baseline `b120ffb3...` unchanged.

**Surprises / gaps:**
1. `git archive` CRLF conversion (autocrlf) - solved with per-file `git show` byte-exact extraction.
2. `/health/llm` 10 s probe cap below cold-start Gonka latency - documented, live tokens are the proof.
3. Production reranker (onnx + cohere per 3.21) not exercised locally; RRF used; exact gap recorded for later deployment.

### Resume verification (build-auto 2026-12-29, same BMAD run; no rebuild, no live Gonka calls)

- Receipt `../receipts/3.22-local-api-image-ollama-gonka.json` re-validated on resume: `python -m json.tool` parses cleanly (exit 0); all four requirements (image lineage/manifest, runtime + Ollama embeddings + vector wire, Gonka primary/fallback chain, owned cleanup) recorded; result `PASS_LOCAL_CANDIDATE`; `production_writes: false`.
- Candidate image identity re-verified live against the retained immutable ID: `docker image ls` shows `sha256:f7edd67a897a666e2e56670bf156984d101ee12e93525183f496ec333fff0b97` for `t322-pr6-overlay:local` (created 2026-12-29). `docker inspect` confirms labels `org.opencontainers.image.revision=6d9814a4cd507971e9c82b24d0181f75391b97e3` (exact PR6), `io.hindsightqa.base.digest=sha256:b664c536...`, `io.hindsightqa.overlay=t322-pr6-package`; USER=hindsight, WD=/app, CMD=[/app/start-all.sh]. Base `images.hindsight.ai/hindsight:1.3.1` `sha256:b664c536...` present.
- Baseline updated to actual dispatch HEAD `eb14223c...` (was `b120ffb3...`); no further code/container changes made on resume. Prior plan notes restored; only production gates unchanged.

## Verification

**Commands run:**
- `python -m json.tool _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.22-local-api-image-ollama-gonka.json` - parses cleanly (exit 0).
- `docker image ls --no-trunc --format '{{.ID}} {{.Repository}}:{{.Tag}}' | grep f7edd67a` → `sha256:f7edd67a897a666e2e56670bf156984d101ee12e93525183f496ec333fff0b97 t322-pr6-overlay:local`.
- `docker inspect t322-pr6-overlay:local` (via json+python) → full ID `sha256:f7edd67a...`, labels revision `6d9814a4...` / base digest `b664c536...` / overlay `t322-pr6-package`, user `hindsight`, wd `/app`, cmd `["/app/start-all.sh"]`.
- `git status --short` (root) - only plan file modified; no tracked source edits, no new untracked receipt (receipt already committed at HEAD `eb14223c...`).
- `git diff --cached --check` after staging - no whitespace errors (run below).

**Manual checks:**
- 403/403 manifest byte-exact vs Git blobs at PR6; five 3.1 markers all match (from prior verified run + immutable receipt).
- live 200, ready 200 (embeddings openai); ollama qwen digest from container matches pinned.
- retain→list→recall known-ID match in both primary and fallback containers.
- dry-run-extract tokens non-zero (primary 3012/125; fallback 3171/123) - real Gonka LLM calls.
- llm-requests traces: primary→DeepSeek success; fallback→DeepSeek errors then GLM success.
- Cleanup: containers gone, ports closed, image retained, no production writes.

## Auto Run Result

Status: built.

- **Implemented change:** One-shot local proof (no subagents) that (1) builds a minimal byte-exact local API image `sha256:f7edd67a897a666e2e56670bf156984d101ee12e93525183f496ec333fff0b97` from the pinned cached base `sha256:b664c536...` + exact PR6 package `6d9814a4...` (403 files, byte-identical to Git blobs via `git show`, no network build), with accurate OCI revision/base-digest labels and preserved base user/entrypoint/CMD; (2) runs it in a fresh owned container (disposable pg0, loopback 127.0.0.1:43377) with Ollama-only 1024d embeddings and proves live/ready + a finite retain→known-ID recall; (3) configures the requested global Gonka chain (unindexed DeepSeek-V4-Flash-0731 primary + indexed GLM-5.3-Flash member 1, failover/60, no MiniMax, no per-op override), proves it via runtime get_config + source `_build_llm`, and demonstrates **live primary** and **live GLM fallback** through unavoidable errors → GLM success trace; (4) cleans up only owned containers/ports/data/build-context while retaining the candidate image. Receipt staged as `tickets/epic-durability-recovery/receipts/3.22-local-api-image-ollama-gonka.json`.
- **Files changed (one line each):**
  - `tickets/epic-durability-recovery/tickets/story-verify-local-api-image-and-requested-gonka-ollama-routing-plan.md` — status ready-for-dev→in-progress→built, baseline_revision updated to current dispatch HEAD eb14223c (was b120ffb3), restored prior Implementation Notes + Verification + Auto Run Result + Controller handoff, added resume verification note.
  - `tickets/epic-durability-recovery/receipts/3.22-local-api-image-ollama-gonka.json` — already committed at `ffc4c7e63f`/HEAD `eb14223c...`; new redacted PASS receipt (source/base/image IDs, manifest comparison, runtime import, exact commands/versions, config provider/model identities, health + synthetic search, primary/fallback outcome, no external embedding traffic, owned cleanup, limits). No change needed on resume.
- **Review:** none, no lenses launched (route oneshot, review none). No subagents per project customization.
- **Remaining gates:** This local candidate does NOT clear deployed-image 3.1, stored-vector 3.13, or 3.12; those still need their own separate evidence/decision. Live primary + fallback proven locally only; no production cutover. Production reranker (onnx/cohere) not exercised locally (RRF used); except for that, all Req 1-4 acceptance evidence is captured.

## Controller handoff (same BMAD run)

- Attempt 1 completed the live evidence but lost its context after repeated OpenCode provider transport timeouts during finalization. Retained the staged receipt and image; corrected the plan encoding only.
- Independent controller readback: exact 403/403 package bytes, all 5/5 PR6 markers, image ID, healthy primary and fallback receipts, known synthetic IDs, no owned containers remaining. The local candidate is accepted for verification only; deployed lineage and historical vector provenance remain separate blocked gates.
- Resume this exact story using the existing immutable receipt and candidate. Verify JSON, source/manifest identities, trace attribution, cleanup and scoped diff; finalize the existing work without rebuilding, re-running live provider calls, changing production, or creating records. BMAD must record its own terminal state.
