---
id: 22
type: story
title: "Prepare a pinned local API image and verify Ollama and Gonka routing"
parent: epic-durability-recovery
covers: [R1, R2]
after: [20, 21]
refined: true
hitl: false
risk: high
---

# Prepare a pinned local API image and verify Ollama and Gonka routing

## Outcome

Produce a locally usable, verified API image whose package source is the accepted PR #6 commit and whose actual runtime uses the existing WDA/WSL Ollama Qwen embedder and the requested Gonka DeepSeek → GLM 5.3 two-member failover chain. This is the pending local candidate for a later deployment; it cannot clear deployed-image 3.1 or stored-vector 3.13 without their separate evidence/decision. No VPS changes, no publication.

## Inputs and constraints

- Exact PR #6 source `6d9814a4cd507971e9c82b24d0181f75391b97e3`; existing local official base `images.hindsight.ai/hindsight@sha256:b664c5365079f9c782f89d1bbe765709534c973bf02bd60c8f1fdcca9625aba3`, image ID matches and revision label `931ace5ed911be6e988ed388f115823eb25109f6`. Controller confirmed `uv.lock`, workspace/API package manifests unchanged between these revisions, exact PR6 package is 403 tracked files totaling about 9 MB. Verify before using. Local disk free is only ~3.4 GB: reuse the pinned cached base, do not download/rebuild its large layers or prune unrelated Docker objects. Check free space and abort safely on real resource exhaustion.
- Accepted 3.14–3.20 local wire/startup/search receipts provide the exact Ollama config, model digest, query/passage prefix and isolated API recipe. Ollama already runs on WDA/WSL and has Qwen3; use the existing endpoint and model, no installation or model pull. Use a unique loopback port and fresh disposable DB/bank. Reuse earlier accepted evidence, not all previous cases.
- 3.21 current effective deployed config was independently verified from live source and `get_config()`: unindexed DeepSeek is member 0, indexed MiniMax member 1, GLM member 2, failover cooldown 60; no per-operation override. The requested direct two-member chain is unindexed `deepseek-ai/DeepSeek-V4-Flash-0731` and indexed member 1 `zai-org/GLM-5.3-Flash`, both on `https://api.proxy.gonka.gg/v1`, strategy failover. `GONKA_API_KEY` is present in the local process environment; use it via existing secret-bearing env only, not a Docker build argument, command-line value, receipt, raw log, or saved image. No external embedding provider in this local run. Preserve production KB text and reranker settings from 3.21 as deployment constraints; RRF is permitted solely in the disposable local QA if needed, explicitly record any dependency gap.
- Architecture governance health script could not run because of inaccessible `.pytest_cache`; model snapshot is stale (708b2cf85b) and includes old worktrees, so do not claim freshness or edit architecture/source. The target pattern was read; no application source change is needed. NotebookLM mapping remains UNAVAILABLE per prior project receipt; rely on exact Git source and live runtime checks.

## Requirements

1. Build a minimal reproducible local overlay from the pinned already-present base: archive the entire `hindsight-api-slim/hindsight_api` package at exact PR #6 into a run-owned temp build context, replace only the corresponding package path in the image build layer, retain base user/entrypoint/dependencies, set accurate OCI revision and base digest labels. Use no pull/network build if the local base and unchanged dependency lock are verified. No tracked code changes. Verify runtime import origin, full file hash manifest against exact Git blobs (not merely the label), five PR #6 file hashes/markers from 3.1, and output immutable local image ID plus build recipe/commands. Never claim a deployed-image PASS from the local candidate.
2. Start the candidate in a fresh run-owned local container with its own disposable embedded DB, explicit loopback port, sanitized runtime environment. Confirm the existing Ollama endpoint reachable from the container and actual pinned Qwen model/digest; set memory embeddings provider OpenAI-compatible to Ollama only, 1024d (accepted query/passage prefix contract). Run actual API live/ready, one finite vector wire/retain→known-ID recall through a synthetic local bank, keeping existing unrelated services untouched. Use exact normal app startup; record effective runtime config, ownership and results. Do not copy production memories or vectors. The previous 3.20 proves HKM protocol/strict isolation, so no need to redo all 10 cases.
3. Set the actual Hindsight global unindexed DeepSeek primary and indexed GLM 5.3 fallback on Gonka, no MiniMax slot, no per-operation override; prove ordered effective chain via runtime config and source `_build_llm`. If feasible with the already-authorized Gonka key, run one bounded synthetic low-budget LLM-dependent operation to confirm primary, and a controlled local primary-unavailable case to demonstrate GLM fallback through the real Hindsight chain (e.g. isolated temporary unreachable primary endpoint while fallback uses Gonka, separate nonce/scratch). Use synthetic-only trace/metadata or redacted model/status evidence; do not infer actual fallback from config alone. Avoid repetitive quota-consuming calls; explicit provider error/timeout is a partial/FAIL and identify it. Keep raw tokens/payloads out of files and output. Verify the base's required reranker dependencies or record exact limitation for later deployment.
4. Cleanup only the run-owned containers/ports/data and temporary source build context after proof; intentionally retain the candidate image by immutable ID and compact reproducibility recipe. No Docker prune, no shared model/service modification, no VPS/API/DB/Coolify configuration change, no push/merge. Do not mark 3.1, 3.13 or 3.12 PASS from this ticket.

## Check

Redacted receipt `../receipts/3.22-local-api-image-ollama-gonka.json` with source/base/image IDs, manifest comparison, runtime import, exact safe commands/versions, config provider/model identities, health and synthetic search, primary/fallback outcome (including explicit limitations), no external embeddings traffic in local test, and owned cleanup. A local candidate PASS requires actual package lineage and API/embeddings/search plus effective requested chain; if no live primary/fallback evidence, record the exact missing proof and do not claim it. If local source is proven but candidate runtime fails, preserve image ID and precise failure to enable a bounded follow-up. Complete a focused unit, reuse existing harnesses, prioritize receipt/final marker over unrelated progress calls. No subagents.

## Recovery handoff (2026-12-29)

Attempt 1 already executed and recorded every live case, including actual primary and fallback calls. The complete redacted receipt and prior plan are committed at `ffc4c7e63f`; the retained image ID is `sha256:f7edd67a897a666e2e56670bf156984d101ee12e93525183f496ec333fff0b97`. Attempt 3 independently read the receipt and verified all 403 package files against raw Git blobs before the OpenCode WDA server was interrupted. The server was restarted with owner approval; the original session `ses_d3f28b3beffe8ygmxzOuf6O4lQ` is preserved. Complete the same BMAD run by validating the existing receipt and image identity, restoring the prior plan notes with the actual current baseline and recording verification. Do not rebuild, repeat live Gonka calls, or retain any new memory. Original acceptance criteria still apply.
