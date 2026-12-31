---
title: 'Verify pinned embedder compatibility with existing stored vectors'
type: 'chore'
ticket: '13'
created: '2026-12-28'
status: blocked
baseline_revision: '92caf0ffb73c90b6c8cea74bb6653e483272e7e2'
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
operator_actions:
  - "Review the staged receipt _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.13-stored-vector-compat.json (gate stays BLOCKED) and decide the narrowed, reversible retrieval canary: approve predeclared marker BRM-20261221-B1 under strict project hindsight-engine-qa, budget top-5, expected known ID 0cba2136-3cfe-4b20-827b-d40f79cd7459 in top 5, no forbidden/untagged IDs; run it through the actual HKM route."
  - "If you instead want to clear the compatibility gate itself, locate or establish the historical provenance (exact model revision, embedding mode, preprocessing/prefix, creation snapshot for the 2026-12-21 canary write) and predeclare an independent comparison threshold before any sidecar comparison; the DB currently records none (col_description NULL, no embedding env/prefix history on the bank)."
  - "Before any future production switch, enforce the protected backup/read-back/rollback gate and require immediate rollback if the canary or provider/routing checks fail."
blocked_at: "2026-12-29"
blocked_reason: "awaiting operator: Review the staged receipt _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.13-stored-vector-compat.json (gate stays BLOCKED) and decide the narrowed, reversible retrieval canary: approve predeclared marker BRM-20261221-B1 under strict project hindsight-engine-qa, budget top-5, expected known ID 0cba2136-3cfe-4b20-827b-d40f79cd7459 in top 5, no forbidden/untagged IDs; run it through the actual HKM route.; If you instead want to clear the compatibility gate itself, locate or establish the historical provenance (exact model revision, embedding mode, preprocessing/prefix, creation snapshot for the 2026-12-21 canary write) and predeclare an independent comparison threshold before any sidecar comparison; the DB currently records none (col_description NULL, no embedding env/prefix history on the bank).; Before any future production switch, enforce the protected backup/read-back/rollback gate and require immediate rollback if the canary or provider/routing checks fail."
---

<intent-contract>

## Intent

**Problem:** Technical parity of the pinned embedder does not prove compatibility with the existing production canary vector.

**Approach:** Establish the canary's recorded model revision, mode, preprocessing and creation snapshot using a bounded read-only route, and predeclare an independently justified tolerance before any comparison. Only then compare the pinned sidecar passage embedding and perform the marker query. Record a redacted PASS, FAIL or BLOCKED receipt with exact evidence and limits. Never retain, re-embed or change production settings, data, or images. Do not copy text, vectors or secrets into the repository. Missing provenance or an independent tolerance prevents comparison and requires a precise BLOCKED result; 3.11's technical threshold is not automatically a production baseline. The result covers only this canary and does not authorize cutover.
</intent-contract>

## Implementation Notes

Oneshot: one bounded evidence receipt and this workflow plan; no code change is planned. The 3.11 receipt identifies source revision `01bd3d71ec52f09bb96f05d7f34b7722e78356fa` and candidate image digest `sha256:fa8f2f9bee42226f786524d8160d8fd4d1280889848828787f04530a8b14587f`, but explicitly excludes production vector compatibility.

Focused second pass executed on 2026-12-29 (dispatch HEAD `92caf0ffb73c90b6c8cea74bb6653e483272e7e2`). Bounded read-only evidence gathered and recorded in the updated receipt (`3.13-stored-vector-compat.json`), preserving prior Git history:
- DB column metadata via the authorized VPS read-only route (`ssh vps190` -> strict host `srv1904412` -> `docker exec db-iimetojv5mvhtoffvtuqirrr psql`) inside `transaction_read_only=on` with `statement_timeout=20000` and `ROLLBACK`: `public.memory_units` embedding column is `vector(1024)` with NO `col_description` (no reembed migration model record) and no `embedding_next` column.
- Canary row `0cba2136-3cfe-4b20-827b-d40f79cd7459` (bank `hermes`): embedding non-null, 1024 dims, finite (no NaN/Inf), L2 norm 1.0, created 2026-12-21T13:29:10Z, fact_type world, 14 tags, text md5 `b4a95cafca17aea1e7ca6da3d727f76b`, has document_id and chunk_id. Bank config has no embedding-model/prefix/dimension keys.
- Live read-only HKM CLI search returned the known memory id at rank 2 under strict project scope (functional baseline only; marker text appears verbatim so lexical participation cannot be excluded).
- Verdict: stored-vector provenance (model revision, embedding mode, preprocessing/prefix, creation snapshot) is **not established** and no independent pre-comparison threshold exists -> the original gate stays **BLOCKED**; a concrete narrowed retrieval-canary decision is delivered to the operator under `operator_actions:`. No production change, no retain/re-embed, nothing written to the DB.

## Plan Change Log

- 2026-12-29: focused second pass executed; receipt updated with DB column metadata + canary row evidence + live retrieval baseline; gate remains BLOCKED; plan finalized `awaiting-operator` with `operator_actions:` (controller decision for the narrowed retrieval canary is a human action).

## Review Triage Log

## Verification

Compare the redacted staged receipt with the protected read-only QA log: canary hashes, source/image identity, pre-comparison threshold and timestamp, dimensions, finite checks, command exits and verdict must agree. Parse the JSON and check the staged path. Record absent checks explicitly rather than infer them. Independently review the evidence and limitations.

Executed (2026-12-29): receipt JSON parses (`python -m json.tool`); the staged path `3.13-stored-vector-compat.json` changed (git status shows added/modified); canary memory-id hash and case-marker hash preserved from prior receipt; DB evidence (vector(1024), finite, L2 norm 1.0, col_description NULL, created 2026-12-21) and live HKM rank-2 baseline recorded; no threshold source/timestamp exists (recorded as absent, not inferred); read-only command exit codes 0; verdict BLOCKED. Acceptance now requires the operator decision under `operator_actions:`.

## Auto Run Result

Status: awaiting-operator

Stored-vector compatibility stays BLOCKED in the receipt because the historical provenance (model revision, embedding mode, preprocessing/prefix and creation snapshot) is not recorded anywhere the bounded read-only route can reach (embedding column `col_description` is NULL, no `embedding_next` column, bank config has no embedding keys) and no independent pre-comparison threshold exists. The evidence gap is the missing provenance/threshold decision, not a code defect: this ticket is finished as far as an agent can take it. The narrowed, reversible retrieval canary decision (marker BRM-20261221-B1, strict project scope, top-5 budget, expected ID in top 5, no forbidden/untagged IDs) plus the protected backup/read-back/rollback gate before any future switch are owed by the operator and enumerated under `operator_actions:`. This does not prove stored-vector parity and does not authorize a production switch. The orchestrator marks the ticket done after its own verification.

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

### Controller verification and historical configuration evidence

- Independent bounded PostgreSQL READ ONLY transactions returned exactly the selected row, vector dimension 1024, finite/non-null/positive norm, unchanged creation/update timestamp and a stored-vector SHA-256. The embedding column comment and row model metadata are absent. No raw text or vector left the SQL query.
- Three archived Compose files bracketing the 2026-12-21 13:29 UTC creation share SHA-256 `85e63a0278ac90343812e2e6a51cbebcdfafdc2a3daa1e6c90c1d17b85a16080` and name external PlusVibe Qwen3 with no explicit memory embedding dimensions or prefixes. The historical image tag is unavailable for inspection; the archives establish configured provider/model string, not exact serving revision or row-level preprocessing.
- 3.13 remains BLOCKED. The receipt includes a specific optional ordinal vector-neighbor canary proposal (fixed known ID top 5, strict tags, candidate finite 1024d, direct and normal HKM route observations, same stored fingerprint, backup/read-back/rollback). That proposal needs acceptance as a narrowed gate and cannot establish historic vector parity. No production configuration or database data was changed.

## Controller decision inputs refreshed 2026-12-31

Local 3.26 technical acceptance now proves actual explicitly-empty core memory prefixes, pinned WDA Qwen digest ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d, exact default-tenant two-input batch, finite 1024d wire, startup and same-process provider recovery, strict local own/HKM search and foreign scope exclusion (accepted lane d3425fe15a; actual `t326-final-search.json`). Known recall HTTP500 vs typed 503 during outage isolated to exception propagation; 3.27 scoped repair open. Independent KB fixed title/text and task/query template verified and disclosed; no historical KB vector compatibility claim. Local rollback 5.4 actual current -> previous -> current PASS, RTO rollback 28.048s, roll-forward 6.914s, unchanged committed QA readback (root 1bfbccdc2d); protected backup 5.3 separately accepted. Historical stored-vector provenance still unknown and marker top-five gate remains failed; no replacement claim. The prospective three-question frozen semantic canary decision in `.bmad-loop/runs/20261230-114216-5cff/3.13-prospective-compatibility-owner-decision.md` remains a proposed explicit owner decision, never automatic cutover. Qwen stays WDA; VPS FCM and currently deployed embedding route unchanged. 3.1 production lineage FAIL remains separate. Obtain 3.27 local typed-error QA and owner-approved protected route/compatibility before any VPS cutover.

Local recovery evidence refreshed: 3.27 typed recall 503 with Retry-After and same-process 200 recovery (7dbf3068a2), 3.3 warm startup recovery (35cc0fb26d), 3.24 durable retain recovery (e76fbefe78), 3.25 actual LLM 503 scheduled child retry and recovery (1b4cea04d6). Strict current HKM canary PASS in final-current-local-hkm-canary.json; historical vector provenance and production compatibility gate remain unresolved. The prospective restricted canary decision is documented in 3.13-prospective-compatibility-owner-decision.md and requires approval before production cutover.
