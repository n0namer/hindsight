---
title: 'Preserve Qwen3 query and passage QA evidence'
type: 'chore'
ticket: '11'
created: '2026-12-28'
status: done
baseline_revision: '6d6a673ce93769a3100655edcef32e8f435b01a8'
route: 'oneshot'
route_source: 'auto'
risk: 'high'
review: 'thorough'
review_source: 'pinned'
lenses_ran: [blind-hunter, edge-case-hunter, verification-gap, intent-alignment]
review_loop_iteration: 0
followup_review_recommended: false
context: []
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Problem** The existing isolated VPS QA needs a tracked, redacted receipt for downstream checks. The historic aggregate smoke result cannot establish parity.

**Approach** Match the story's POC HEAD and verification.json hash. Reconcile tested source with evidence commits, check locked inputs, model cache, independent reference, both clean checkout runs and exact commands with exits. Reuse valid evidence. Rebuild only for demonstrated invalidity in the isolated POC. Withhold PASS for missing provenance or failed comparisons. Stage receipts/3.11-qwen-qa.json beside the epic, with hashes only for inputs and no vectors, private text, secrets or raw configuration. Preserve the production-data limit and leave production untouched. Stored-vector and wire checks remain separate.
</intent-contract>

## Implementation Notes

Oneshot because only one compact JSON receipt is needed and the two primary pins match.

Verified both pins and the evidence-only diff from tested source to HEAD. Reused two clean checkouts. Checked cache file hashes, policy, reference, input and report hashes, finite-vector guards, case metrics and command exits before projecting [the receipt](../receipts/3.11-qwen-qa.json). No rebuild or production changes.

## Plan Change Log

## Review Triage Log

### 2026-12-28 — Review pass
- verdicts: 12 findings — high 0, medium 2, low 8, false 2, maybe-false 0
- findings:
  - [medium] [patch] Checkout commands alone lose their outputs. Added observed HEAD and empty porcelain for both runs.
  - [low] [patch] Offline evidence lacked enforcement details. Recorded Docker network mode from the pinned runner.
  - [low] [patch] Negative summary hid individual outcomes. Included all ten rejection checks per run as recorded pass flags.
  - [low] [patch] Cosine cannot establish magnitude. Limited the claim to directional parity.
  - [low] [patch] Projection lacked a reproduction guide. Added report paths and field mapping.
  - [medium] [patch] Edge reviewer independently identified checkout ambiguity. Same checkout output correction as above.
  - [low] [patch] Live verification was hard to trace. Added POC root and verification path alongside the observed pins.
  - [low] [patch] Source equivalence needed a reproducible check. Included the executed Git diff and exit code.
  - [low] [patch] Threshold timing was implicit. Recorded the policy commit verified to precede tested source.
  - [low] [patch] Negative case coverage was unclear. Same per-run checks as above.
  - [false] [reject] Historical production fingerprints are absent, as disclosed. The story requires isolation and the current operation only read POC evidence. No historical content comparison is claimed.
  - [false] [reject] The workflow explicitly requires the separate plan. The receipt is the only project deliverable outside that plan.

## Verification

Check Git ancestry and source diff, SHA-256 files and saved command results on the VPS. Verify finite 1024d outputs and cosine at least 0.999 for each mode and language against the pinned policy. Parse staged JSON, compare with verified projection and inspect git status --short for the added receipt.

## Auto Run Result

status: built

Preserved the verified Qwen3 technical QA in [the redacted receipt](../receipts/3.11-qwen-qa.json). This plan records the route, checks and review. No VPS writes or rebuild were necessary.

Thorough review produced eight distinct patches (0 high, 1 medium, 7 low), no deferrals and two rejections. Historical production fingerprint comparison was outside the isolation claim, and the Loop plan is required workflow metadata. Follow-up review recommended: false.

Read-only VPS checks passed before and after review. Both primary pins matched. The source diff excluding QA artifacts exited 0. Cache and reference checksums matched. Both clean runs used the same image, passed ten negative checks each and returned four finite 1024d cases each with minimum observed cosine 0.9999999999999994 against 0.999. The staged receipt parsed and matched the redacted projection.

PASS_WITH_PRODUCTION_DATA_LIMIT applies only to technical QA. No production examples or historical Compose and bank content fingerprints were available for comparison. Stored-vector and wire compatibility remain separate gates.
