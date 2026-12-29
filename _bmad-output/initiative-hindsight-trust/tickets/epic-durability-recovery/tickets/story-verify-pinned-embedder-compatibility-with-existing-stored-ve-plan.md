---
title: 'Verify pinned embedder compatibility with existing stored vectors'
type: 'chore'
ticket: '13'
created: '2026-12-28'
status: ready-for-dev
baseline_revision: '0e25b26f50be3a25bed34ef4c2d3a4706e0f78ea'
route: 'oneshot'
route_source: 'auto'
risk: 'high'
review: 'none'
review_source: 'pinned'
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context: []
warnings: []
deferred: []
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

## Prior attempt (historical result)

status: blocked

Stored-vector model revision, embedding mode, prefix/preprocessing, creation snapshot, finite 1024d status, and a defensible independent pre-comparison threshold remain unverified. The bounded evidence search did not establish these fields; it does not prove they do not exist. No candidate comparison or marker query was run. The staged [receipt](../receipts/3.13-stored-vector-compat.json) records the missing observations and agrees with a local redacted evidence projection. The 3.11 technical threshold is not a production baseline. The controller must locate or establish the historical provenance and predeclare a justified threshold before resuming. No production changes were made. Thorough review did not run because implementation verification could not satisfy the gate.

## Subsequent Direct Hindsight Observation

On 2026-12-28 at approximately 18:57 UTC, a read-only direct Hindsight MCP `get_bank` and `get_memory` succeeded for the existing `hermes` canary. The memory was valid and contained marker `BRM-20261221-B1`. A direct `recall` with `tags=["project:hindsight-engine-qa"]`, `tags_match="all_strict"`, query marker and `max_tokens=2000` returned 28 results, including the known memory ID in position 2. A prior call with `max_tokens=300` succeeded but did not include that ID. This is a live functional retrieval observation under the then-current provider, not a pinned-sidecar vector comparison or proof of historical model/prefix provenance. The 3.13 compatibility gate remains BLOCKED; the original Loop receipt and run result are unchanged.


## Focused recovery after accepted 3.20/3.21

The prior 3.13 receipt remains the historical BLOCKED observation; it inspected the ticket, technical QA receipt, strict host identity and artifact filenames only. A second bounded investigation is now justified: direct `get_memory` confirmed the canary ID and empty metadata (no model field). Direct Hindsight recall on 2026-12-29 returned this ID at rank 2 under `project:hindsight-engine-qa` with `all_strict` and 2000 tokens; the actual HKM CLI/MCP returned it at rank 2 as well (3.21). Those are functional baseline observations, not proof of vector lineage. The current model readback from 3.21 is qwen3-embedding-0.6b via PlusVibe, with no explicit dimension/prefix override; it does not establish historical creation provenance.

Use the existing authorized VPS read-only route with exact host identity, bounded execution, and the selected synthetic canary only. If available, query the actual vector column metadata and row via the documented QA DB route inside a transaction marked READ ONLY (statement timeout, rollback): determine actual table/schema, `format_type`, `col_description`, actual `vector_dims`, non-null and finite/vector norm checks, and creation timestamp or available audit reference for this ID/bank. Never print raw vector, memory text, credentials, or raw environment. The local API `admin/reembed.py::_column_model` uses `pg_catalog.col_description` on the embedding column to record provider/model/dimension when a reembed migration happened; presence or absence is evidence, not automatically a revision. The direct get-memory metadata has no embedding keys. Check only bounded existing model/POC QA or deployment-history references that can connect the canary creation time to exact model revision/mode/prefix (e.g. allowlisted historical configuration values and artifact hashes). Do not use a raw secret-bearing backup dump, reembed, or write any table/bank setting.

If historical provenance and an independent pre-comparison threshold are established, run the original passage/query check as specified. Otherwise keep the original 3.13 gate BLOCKED and deliver a concrete controller decision for a narrowed, reversible **retrieval canary only**: observed current known-ID baseline rank 2; predeclare fixed marker, strict project scope, budget/top-K, expected ID in top 5 and no forbidden project/untagged IDs; require direct and actual HKM route observations, same stored-vector fingerprints/read-only count, protected backup/read-back/rollback gate before any future switch, and immediate rollback if the canary or provider/routing checks fail. Explicitly state this does not prove stored-vector parity or authorize a production switch and cannot silently turn 3.13 PASS. If retrieval trace is available, separate semantic vector participation from lexical/hybrid recall; do not infer vector compatibility from a successful lexical query. Report exactly which provenance fields remain missing and the minimum decision needed. No new data, no production configuration change, no subagents.


Execute the focused second pass; set baseline_revision to the actual dispatch HEAD before changes. Update the existing redacted 3.13 receipt, preserving its prior Git history and explicit gate distinctions.
