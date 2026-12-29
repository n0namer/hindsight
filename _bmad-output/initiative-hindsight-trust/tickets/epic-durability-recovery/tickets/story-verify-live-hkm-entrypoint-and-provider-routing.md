---
id: 21
type: story
title: "Verify the normal Codex HKM entrypoint and current Hindsight providers"
parent: epic-durability-recovery
covers: [R1, R2]
after: [20]
refined: true
hitl: false
risk: high
---

# Verify the normal Codex HKM entrypoint and current Hindsight providers

## Outcome

Restore the ordinary read-only `knowledge_search` path if a reversible local transport defect is proved. The 3.20 isolated test passes all four positive controls and six strict isolation cases. The actual Codex tool still reported an error while direct Hindsight found the existing synthetic canary at rank 2. Establish the exact failing boundary and current effective provider configuration without adding memory or redeploying anything.

## Inputs

- Accepted 3.20 receipt `../receipts/3.20-local-hkm-strict-search.json`, local HKM source HEAD and freshly built dist manifest; 3.1 current receipt `../receipts/3.1-api-markers.json`: VPS liveness/readiness 200, image lineage FAIL, no production changes.
- The actual local Codex MCP server is `C:/Users/USER/.codex/local-state/hkm-mcp/server.mjs`, loaded from `C:/Users/USER/.codex/config.toml`. Its runtime calls `C:/Users/USER/.agents/scripts/hkm_cli.js` with `sshTarget: vps190`. `callManager` invokes the existing remote manager helper via SSH; its local MCP catches the error and exposes only a generic failure. Inspect actual code and exact invocation, not the isolated dist entrypoint.
- Canary: existing hermes memory id `0cba2136-3cfe-4b20-827b-d40f79cd7459`, query `BRM-20261221-B1`, strict project `hindsight-engine-qa`. Direct Hindsight recall succeeded at rank 2 with 2000 tokens on 2026-12-29; normal local MCP `knowledge_search` returned generic error. The direct get-memory metadata has no embedding provenance. Do not fetch memory through HKM for research; HKM calls here are product QA only.

## Requirements

1. Trace the normal entrypoint: read local launcher and `callManager`; check SSH aliases and strict host identity (`srv1904412`) using bounded commands; identify exact running Manager and API containers by authorized inventory, and inspect health and the existing remote transport helper without exposing credentials. Test one normal read-only inventory and one scoped search via the actual installed CLI/shim with a predeclared 45–120 s bound. Record HTTP/SSH exit, duration, and precise redacted failure class, including the underlying CLI exception before the MCP wrapper hides it. Reconcile any timeout before one bounded read-only retry. No blind churn.
2. Compare with one direct in-container Manager /mcp request through its existing environment-held credential (never copy keys) and direct Hindsight control if needed. If Manager itself responds, prove the exact discrepant local transport boundary; if remote Manager fails, identify its direct HTTP status, failure type, and service/source identity. Preserve private text and any returned IDs through hashes only. If available, check that the deployed Manager sends strict project filters using its own current build/source; the isolated 3.20 receipt is not deployed proof.
3. Read back the live Hindsight effective configuration by allowlisting only provider, model, base URL host (strip query/userinfo), dimensions and prefix presence/hash for memory and KB embeddings, Gonka DeepSeek primary and GLM 5.3 fallback, and reranker. Never print environment dumps, tokens, credentials or other settings. Distinguish current observation from prior vector provenance. Check known source and runtime identity; no inference from health provider name `openai` alone. If a separate fallback/router cannot be verified, record exact missing observable.
4. If a minimal reversible local launcher/CLI transport defect is established, back up only the affected installed local file outside the repo, use the canonical owner source if available, make the smallest local fix and add/reuse a focused regression check. Verify the normal MCP/CLI route returns the known canary using strict project scope, with zero write/retain/ingest. Capture rollback pointer and before/after hashes. If no local fix can resolve the actual remote defect, leave the original local configuration intact and record the precise remote fix and authorization scope. Do not change Hindsight/Manager/Coolify on VPS in this ticket.

## Check

Produce redacted `../receipts/3.21-normal-hkm-provider-routing.json` with target identities, timestamp, auth/transport outcome and canary ID hash, exact baseline and final search results, provider readback provenance, and local backup/rollback if a fix was made. `PASS` requires actual normal entrypoint search known ID and scoped filtering proof plus exact provider observation; record partial/FAIL accurately if any boundary remains unverified. Read-only evidence must not be interpreted as a full production vector or cutover PASS. Target 5–20 minute focused execution, no subgroup or separate agent; finish evidence on terminal outcome without waiting for an unrelated transport job. Keep existing source and baseline receipts intact.

## Boundaries

- Write scope: redacted receipt and plan; only a proven minimal local transport repair in the actual launcher/CLI with verified backup/rollback. No shared service/API/DB/Compose/config edits, no deployment, no restart, no production data writes, no memory ingestion, no new bank or memory, no push/merge. Normal CLI may use its existing ephemeral helper as designed, no new remote deployment. No subagents.
- Read scope: existing Hindsight/Manager source and deployed metadata, normal installed local entrypoint, synthetic canary only, current allowlisted provider settings. Use documented authenticated SSH/Coolify routes. No secret values in output or artifacts.
