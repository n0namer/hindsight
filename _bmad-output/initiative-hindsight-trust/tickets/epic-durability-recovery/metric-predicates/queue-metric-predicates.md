# Queue metric predicates — one named metric per gate (R4 / ticket 3.6)

Relationship: epic-durability-recovery R4 · ticket `3.6` "Reconcile queue metric
predicates: one named metric per gate" · metric-conflict #1065
(`consolidation-backlog-recon.md`). This document is the **single authoritative
definition** of the three distinct queue metrics. Every gate names exactly one of
them; no gate combines two.

Sources read to produce this (all paths under `hindsight-api-slim/`):

- `hindsight_api/metrics.py` — `_refresh_backlog` (`_setup_backlog_metrics`,
  lines ~1204-1383): the async-operation queue gauge, the consolidation backlog
  gauge and the consolidation-failed gauge; `BACKLOG_METRICS_REFRESH_SECONDS = 30`
  (line 139).
- `hindsight_api/alert_thresholds.py` — the evaluated queue alerts that already
  name one metric each; `monitoring/alerts/alerts.yml` and
  `monitoring/alerts/alert-thresholds.md` (sibling deliverable) render them.
- `hindsight_api/engine/memories/pg/admin.py` — `count_consolidation_backlog`
  (lines 21-47) and `count_consolidation_failed` (lines 50-64): the
  pending/failed consolidation predicates.
- `hindsight_api/engine/memories/pg/counts.py` — `consolidation_freshness`
  (lines 29-69): the same pending predicate per bank (and `failed`).
- `hindsight_api/engine/memories/pg/reads.py` — `find_unconsolidated` /
  `count_unconsolidated` (lines 389-482): the eligible-source-memories predicate
  with the `tags @> scope` containment and the floor.
- `hindsight_api/engine/consolidation/consolidator.py` —
  `_count_unconsolidated_rows` / `total_count == 0 -> no_new_memories`
  (lines 2016-2050, `_COUNT_LIMIT = 100_000` line 1833): the "is there work?"
  gate and its progress denominator.
- `hindsight_api/engine/maintenance.py` — `_store_banks_needing_consolidation`
  (lines 607-639): reconciliation schedules a bank when
  `count_consolidation_backlog(bank) > 0`.

## The three metrics

| Metric | Predicate (exact) | Source query | Cache age | Scope | Gate(s) that read it |
|--------|-------------------|--------------|-----------|-------|----------------------|
| `pending_operations` | `async_operations.status = 'pending'` on `"{schema}".async_operations` | `SELECT operation_type, status, COUNT(*) FROM "schema".async_operations WHERE status IN ('pending','processing','failed') GROUP BY operation_type, status` (per provisioned schema; the pending subset is the backlog) | 30 s gauge cache (`BACKLOG_METRICS_REFRESH_SECONDS = 30`) | All tenants/schemas, all operation types (retain, consolidation, refresh_mental_model, ...); per-bank labels off by default → deployment-wide sum | `HindsightQueueDepthHigh` alert = `sum(hindsight_async_operations{status="pending"}) >= 500` for 30 m; memory-health card gate healthy bound `pending < 500` |
| `pending_consolidation` | `memory_units.consolidated_at IS NULL AND memory_units.consolidation_failed_at IS NULL AND fact_type IN ('experience','world')` | `SELECT COUNT(*) FROM "schema".memory_units WHERE consolidated_at IS NULL AND consolidation_failed_at IS NULL AND fact_type IN ('experience','world')` (optionally `GROUP BY bank_id`) | 30 s gauge cache for `hindsight_consolidation_backlog`; point-in-time per bank on the stats/freshness path | Per bank (schema-wide summed for the gauge); experience+world fact types only; failed memories counted under `consolidation_failed_at IS NOT NULL`, never here | `hindsight_consolidation_backlog` gauge; consolidation reconcile scheduling (`_store_banks_needing_consolidation`: schedule when per-bank count > 0); `BankStatsResponse.pending_consolidation` / `consolidation_freshness().pending` |
| `eligible_source_memories` | Same base as `pending_consolidation` **plus** observation-scope containment `tags @> scope::varchar[]` (scopes OR'd), **plus** the count floor `_COUNT_LIMIT = 100_000` via the inner `LIMIT` | `SELECT COUNT(*) FROM (SELECT 1 FROM "schema".memory_units WHERE bank_id=$1 AND consolidated_at IS NULL AND consolidation_failed_at IS NULL AND fact_type = ANY($2) AND (tags @> $3::varchar[] …) ORDER BY created_at LIMIT $n) sub` | None (computed per consolidation job start / progress re-count; not cached) | Per bank, per observation-scope set (the consolidator's candidate set for one job) | Consolidator "is there work?" gate (`total_count == 0 → no_new_memories`, consolidator.py:2019-2021); `_progress_total(processed)` denominator (2044-2050) |

**Never combine two of these in one gate.** The three are pairwise distinct
predicates over different rows or different filters (recon #1065, 2026-12-12:
`2706` pending operations / `2685` pending consolidation / `1416` eligible
source memories at one point in time). A gate that mentions two of them is a
bug; each of the gates below references exactly one.

## Which existing gate names which single metric

- `HindsightQueueDepthHigh` (warning, alert_thresholds.py + alerts.yml):
  reads **`pending_operations`** only — `sum(hindsight_async_operations{status="pending"}) >= 500`, for 30 m.
- `HindsightFailedOperations` (critical): reads a **different, fourth unit** that is
  *not* one of the three: failed operation rows `async_operations.status = 'failed'`
  (recon category C2). It is deliberately NOT the failed-consolidation memory count
  (`memory_units.consolidation_failed_at` rows, `hindsight_consolidation_failed`).
  One metric per gate still holds.
- `HindsightReadinessFiring` (critical): reads **`probe_success`** only (R2
  readiness; not one of the three queue metrics).
- Consolidation reconcile (`maintenance._store_banks_needing_consolidation`):
  reads **`pending_consolidation`** only (per-bank `count_consolidation_backlog > 0`).
- Consolidator job gate + progress (`consolidator.py`): reads
  **`eligible_source_memories`** only (`_count_unconsolidated_rows`, scoped and
  floored at `_COUNT_LIMIT`).
- `consolidation_freshness().pending` (per-bank, reflect/staleness path): reads
  **`pending_consolidation`** only.
- Memory-health card gate (`failed=0, pending<500, oldest source<4h` — recon §RECON):
  `failed=0` → failed entities (operation rows C2 + separate failed-consolidation
  memories each named on their own); `pending<500` → **`pending_operations`**;
  `oldest source<4h` → a freshness bound on `pending_consolidation`. Each bound
  names one metric; the card gate is a conjunction of separate one-metric checks,
  not a single combined value.

## Cache age and snapshot scope (why the numbers drift)

Counters are point-in-time. The gauge-backed predicates read a cache refreshed
every 30 s (on `HINDSIGHT_API_METRICS_BACKLOG_ENABLED=true`); the stats/freshness
and consolidator paths query on demand. The recon documents the queue moving
between snapshots (pending 132 → 54 → 0; 2706 / 2685 / 1416 at 2026-12-12), so a
number is meaningful only with its timestamp. Every observation must be recorded
with its timestamp and never merged across snapshots.

## Non-goals

- No change to `hindsight_api/metrics.py`, `alert_thresholds.py`, `alerts.yml`
  or `alert-thresholds.md` here (epic-ops-observability owns the gauges; this
  ticket defines the predicates and gate names only).
- No change to pending/backlog/queue semantics, config flags, or API behavior.
- No production readback, no /metrics changes, no new metric families.
- The dispos/retry of the 37 failed memories is R5, parked under owner approval.

## Recorded numbers to reproduce (fixture `samples/sample_snapshot.json`)

The check script (`check_metric_predicates.py`) runs the three predicates above
against a timestamped snapshot of the same shape and asserts:

- `pending_operations == 2706`
- `pending_consolidation == 2685`
- `eligible_source_memories == 1416`
- the three values are pairwise distinct
- every gate in the snapshot's `gates` table names exactly one metric
