---
title: 'Verify pinned embedder compatibility with existing stored vectors'
type: 'chore'
ticket: '13'
created: '2026-12-28'
status: blocked
baseline_revision: '0e25b26f50be3a25bed34ef4c2d3a4706e0f78ea'
route: 'oneshot'
route_source: 'auto'
risk: 'high'
review: 'thorough'
review_source: 'pinned'
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context: []
warnings: []
deferred: []
blocked_at: "2026-12-28"
blocked_reason: "Stored canary model revision, mode, preprocessing, creation snapshot and independent pre-comparison tolerance are unverified; read-only production evidence not obtained."
---

<intent-contract>

## Intent

**Problem:** Technical parity of the pinned embedder does not prove compatibility with the existing production canary vector.

**Approach:** Establish the canary's recorded model revision, mode, preprocessing and creation snapshot using a bounded read-only route, and predeclare an independently justified tolerance before any comparison. Only then compare the pinned sidecar passage embedding and perform the marker query. Record a redacted PASS, FAIL or BLOCKED receipt with exact evidence and limits. Never retain, re-embed or change production settings, data, or images. Do not copy text, vectors or secrets into the repository. Missing provenance or an independent tolerance prevents comparison and requires a precise BLOCKED result; 3.11's technical threshold is not automatically a production baseline. The result covers only this canary and does not authorize cutover.
</intent-contract>

## Implementation Notes

Oneshot: one bounded evidence receipt and this workflow plan; no code change is planned. The 3.11 receipt identifies source revision `01bd3d71ec52f09bb96f05d7f34b7722e78356fa` and candidate image digest `sha256:fa8f2f9bee42226f786524d8160d8fd4d1280889848828787f04530a8b14587f`, but explicitly excludes production vector compatibility.

## Plan Change Log

## Review Triage Log

## Verification

Compare the redacted staged receipt with the protected read-only QA log: canary hashes, source/image identity, pre-comparison threshold and timestamp, dimensions, finite checks, command exits and verdict must agree. Parse the JSON and check the staged path. Record absent checks explicitly rather than infer them. Independently review the evidence and limitations.

## Auto Run Result

status: blocked

Stored-vector model revision, embedding mode, prefix/preprocessing, creation snapshot, finite 1024d status, and a defensible independent pre-comparison threshold remain unverified. The bounded evidence search did not establish these fields; it does not prove they do not exist. No candidate comparison or marker query was run. The staged [receipt](../receipts/3.13-stored-vector-compat.json) records the missing observations and agrees with a local redacted evidence projection. The 3.11 technical threshold is not a production baseline. The controller must locate or establish the historical provenance and predeclare a justified threshold before resuming. No production changes were made. Thorough review did not run because implementation verification could not satisfy the gate.

## Subsequent Direct Hindsight Observation

On 2026-12-28 at approximately 18:57 UTC, a read-only direct Hindsight MCP `get_bank` and `get_memory` succeeded for the existing `hermes` canary. The memory was valid and contained marker `BRM-20261221-B1`. A direct `recall` with `tags=["project:hindsight-engine-qa"]`, `tags_match="all_strict"`, query marker and `max_tokens=2000` returned 28 results, including the known memory ID in position 2. A prior call with `max_tokens=300` succeeded but did not include that ID. This is a live functional retrieval observation under the then-current provider, not a pinned-sidecar vector comparison or proof of historical model/prefix provenance. The 3.13 compatibility gate remains BLOCKED; the original Loop receipt and run result are unchanged.
