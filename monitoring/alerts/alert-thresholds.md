# Hindsight alert thresholds (reconciled queue metrics)

Operator-facing spec for the three queue alerts. The single source of truth for
names, expressions, durations and evaluator semantics is
`hindsight-api-slim/hindsight_api/alert_thresholds.py`; `alerts.yml` beside this
document renders those definitions and
`hindsight-api-slim/tests/test_alert_thresholds.py` asserts the two stay in
lockstep.

Metric-conflict #1065 (consolidation-backlog-recon) established that
**pending operation rows, pending consolidation and eligible source memories are
three distinct predicates** — previous gates mixed them (2706 pending ops /
2685 pending consolidation / 1416 eligible memories at one point in time).
Each alert below names exactly ONE metric family, one threshold and one source
query; no rule combines two predicates.

## Prerequisites

- **Backlog gauges are off by default.** `hindsight_async_operations`,
  `hindsight_consolidation_backlog` and `hindsight_consolidation_failed` are only
  exported when `HINDSIGHT_API_METRICS_BACKLOG_ENABLED=true` (default `false`,
  see `hindsight-docs/docs/developer/configuration.mdx`). Without the flag the
  two queue alerts have no data and never fire.
- **Gauge cache age.** The gauges read a cache refreshed every 30 s
  (`BACKLOG_METRICS_REFRESH_SECONDS = 30` in `hindsight_api/metrics.py`), so a
  scrape can be up to 30 s stale.
- **Readiness is probe-based.** `/health` and `/health/ready` (200 healthy /
  503 not ready) are excluded from HTTP instrumentation
  (`excluded_urls = ... or "health,metrics"` in `hindsight_api/api/http.py`), so
  no request-duration metric exists for them. The readiness alert consumes
  `probe_success{job="hindsight-readiness"}` from an HTTP probe of
  `/health/ready`; the probe interval (assumed 30 s) must match the deployment.
- **No Prometheus/alertmanager here.** This spec and `alerts.yml` are the
  operator-facing definition only — installation and wiring are out of scope.

## Alerts

### HindsightQueueDepthHigh (warning)

- **Metric (one family):** `hindsight_async_operations`
- **Reconciled predicate:** sum of pending operation rows
  (`async_operations.status='pending'`) across operation_type/tenant series —
  the worker queue backlog. NOT pending_consolidation
  (`hindsight_consolidation_backlog`, unconsolidated source memories) and NOT
  eligible source memories: those are distinct predicates (#1065) owned by the
  durability epic.
- **Threshold + provenance:** `>= 500` for 30m. `pending<500` is the recorded
  healthy bound of the memory-health card gate (consolidation-backlog recon,
  owner card gate). The 30m window rides out the 30 s gauge-refresh cadence and
  the snapshot drift the recon documents (queue moved 132 → 54 → 0 pending
  between snapshots).
- **Source query:** `sum(hindsight_async_operations{status="pending"})`,
  produced by the backlog-metrics refresh:
  `SELECT operation_type, status, COUNT(*) FROM "<schema>".async_operations WHERE status IN ('pending','processing','failed') GROUP BY operation_type, status`
  (per provisioned schema, cached, re-read every 30 s).
- **Scope:** all tenants/schemas, all operation types; per-bank labels stay off
  by default, so the sum is deployment-wide.
- **Cache age:** gauge cache refreshed every 30 s.

### HindsightFailedOperations (critical)

- **Metric (one family):** `hindsight_async_operations`
- **Reconciled predicate:** count of failed operation rows
  (`async_operations.status='failed'`) — stranded work, the #1065/C1-vs-C2
  distinction's C2. NOT failed consolidation memory rows
  (`memory_units.consolidation_failed_at`, `hindsight_consolidation_failed`):
  a permanently failed memory is a different unit with a different recovery
  path.
- **Threshold + provenance:** `> 0` for 10m. `failed=0` is the recorded healthy
  bound of the memory-health card gate. The 10m window filters one-off retries
  while Dec-11 failed rows persisted for days (queue-live-classified: failures
  are not auto-cleared), so any sustained non-zero count is meaningful.
- **Source query:** `sum(hindsight_async_operations{status="failed"})`, produced
  by the same backlog-metrics refresh SQL as above.
- **Scope:** all tenants/schemas, all operation types; failed rows persist and
  never self-clear.
- **Cache age:** gauge cache refreshed every 30 s.

### HindsightReadinessFiring (critical)

- **Metric (one family):** `probe_success`
- **Reconciled predicate:** min `probe_success` across readiness probes hitting
  `/health/ready` — 1 when the API returns 200 (database reachable), 0 on 503.
  Probe-based because the health endpoints are excluded from HTTP
  instrumentation, so no request metric exists for them.
- **Threshold + provenance:** `< 1` for 5m. R2 readiness semantics:
  `/health/ready` returns 200 only when the database is reachable and a 503
  must gate traffic, not restart the process. The 5m window distinguishes a
  sustained outage from a single missed probe cycle.
- **Source query:** `min(probe_success{job="hindsight-readiness"})`, produced by
  an HTTP probe of `GET /health/ready` (200 → 1, any other status → 0).
- **Scope:** every readiness probe instance for the hindsight API; min means
  any failing probe keeps the breach true.
- **Cache age:** no server-side cache — a probe result is one scrape/probe
  interval old (30 s assumed; must match the deployment's probe interval).

## Non-goals

- **No alert for `pending_consolidation` or eligible source memories here** —
  `hindsight_consolidation_backlog` / `hindsight_consolidation_failed` gates
  belong to the durability epic; do not fold them into these alerts.
- **No alert combines two predicates** — every rule's expression references
  exactly one metric family (asserted by the lockstep test).
- **No Prometheus/alertmanager installation or wiring** — `alerts.yml` is the
  operator-facing definition only.
- **No API behavior change, no new metric families, no compose/production/deploy
  changes** — the production readback window is a separate ticket.
