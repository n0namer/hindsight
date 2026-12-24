---
title: 'Alert thresholds from reconciled queue metrics'
type: 'feature'
ticket: 6
created: '2026-12-24'
status: done
baseline_revision: '57ac40747b5abb6e8e1ab6ab7731bdc7bdd4f6bd'
route: 'full'
route_source: 'auto'
risk: 'medium'
review: 'quick'
review_source: 'pinned'
lenses_ran: ['quick']
review_loop_iteration: 0
followup_review_recommended: false
context: []
warnings: ['oversized']
deferred: []
---

<intent-contract>

## Intent

**Problem:** The deployment has queue metrics but no defined alert thresholds: nothing says when queue depth, failed operations or readiness should page the operator. Metric-conflict #1065 (consolidation-backlog-recon) showed pending_operations, pending_consolidation and eligible source memories are distinct predicates that previous gates mixed; alerts must not repeat that.

**Approach:** Define three alerts — queue depth, failed operations, readiness — each naming exactly ONE reconciled metric, its threshold, and its source query, in a Prometheus rule file plus a reconciliation-aware spec document. Prove with unit tests that a simulated breach fires each alert and healthy values stay silent, and mechanically assert no alert combines two predicates.

## Boundaries & Constraints

**Always:**
- Each alert names exactly one metric family; its expr must not reference a second metric.
- Thresholds are grounded in recorded evidence: recon card gate (failed=0, pending<500), 30s backlog refresh (`BACKLOG_METRICS_REFRESH_SECONDS`), durability R2 readiness semantics.
- The failed-operations alert reads operation rows (`hindsight.async_operations{status="failed"}`), never failed consolidation memory rows (`hindsight.consolidation.failed`) — the #1065/C1-vs-C2 distinction.
- Document the prerequisites: backlog gauges require `HINDSIGHT_API_METRICS_BACKLOG_ENABLED=true` (default false); readiness is probe-based because health endpoints are excluded from HTTP instrumentation.

**Never:**
- No API behavior change, no new metric families, no compose/production/deploy changes (the production readback window is a separate ticket).
- No alert for pending_consolidation / eligible source memories here — those gates belong to the durability epic; do not fold them into these alerts.
- No Prometheus/alertmanager installation or wiring; the rule file is the operator-facing definition only.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Queue breach | pending sums to 520 across series for 30m | HindsightQueueDepthHigh fires with observed value | No error expected |
| Queue healthy | pending sums to 100 for hours | No firing | No error expected |
| Queue dip mid-window | breach broken by a healthy sample before 30m elapse | Alert does not fire (continuous-for semantics) | No error expected |
| Failed ops breach | one failed operation row for 10m | HindsightFailedOperations fires | No error expected |
| Failed ops healthy | zero failed rows | No firing | No error expected |
| Readiness breach | probe value 0 (503) for 5m across 2 probe instances | HindsightReadinessFiring fires (min aggregation) | No error expected |
| Readiness healthy | probes 200 | No firing | No error expected |
| Unsorted/gapped samples | samples arrive out of order or with a sampling gap | Evaluator sorts and restarts the breach interval on gaps | No error expected |

</intent-contract>

## Code Map

- `hindsight-api-slim/hindsight_api/metrics.py` -- the reconciled metric sources. `BACKLOG_METRICS_REFRESH_SECONDS = 30` (line 139); `_setup_backlog_metrics` (line 1204) registers `hindsight.async_operations` (by operation_type/status, `pending=queued backlog, processing=in-flight, failed=stranded`), `hindsight.consolidation.backlog` (pending_consolidation), `hindsight.consolidation.failed` (failed memory rows); `_refresh_backlog` (line 1291) holds the exact source SQL (`SELECT operation_type, status, COUNT(*) FROM "<schema>".async_operations WHERE status IN ('pending','processing','failed')`). Gauges gated by `get_config().metrics_backlog_enabled` (line 1116). DO NOT MODIFY.
- `hindsight-api-slim/hindsight_api/config.py` (line 6460) -- `HINDSIGHT_API_METRICS_BACKLOG_ENABLED` env flag, default false. Read-only reference.
- `hindsight-api-slim/hindsight_api/api/http.py` (lines 4991-4992, 5193-5231) -- health endpoints `/health`, `/health/ready` (200 healthy / 503 not) are EXCLUDED from HTTP instrumentation (`excluded_urls = ... or "health,metrics"`), which is why the readiness alert is probe-based. Read-only reference.
- `hindsight-docs/docs/developer/configuration.mdx` (line 3058) -- documents the gauge names as Prometheus names: `hindsight_async_operations`, `hindsight_consolidation_backlog`, `hindsight_consolidation_failed`. Use these snake_case names in rules.
- `monitoring/grafana/dashboards/` -- existing dashboards; no alert rules exist anywhere in the repo yet. `monitoring/alerts/` is new.
- `hindsight-api-slim/tests/test_backlog_metrics.py` -- house style for pure metrics tests (mock collector, no DB). The new test file follows it.
- Evidence (read-only, outside repo): `.opencode/teamwork/20261217-135145-f28f/artifacts/consolidation-backlog-recon.md` (metric conflict #1065; card gate pending<500, failed=0), `queue-live-classified.md` (failed rows persist, never self-clear), `queue-observability-readback.md`.

## Tasks & Acceptance

**Execution:**
- [ ] `hindsight-api-slim/hindsight_api/alert_thresholds.py` -- NEW pure stdlib module: `AlertDefinition` (name, severity, metric, selector, aggregation, comparison, threshold, for_duration_seconds, promql, predicate, scope, cache_seconds, rationale) and three definitions: `QUEUE_DEPTH_ALERT` (hindsight_async_operations{status="pending"}, sum >= 500, for 30m), `FAILED_OPERATIONS_ALERT` (hindsight_async_operations{status="failed"}, sum > 0, for 10m), `READINESS_ALERT` (probe_success{job="hindsight-readiness"}, min < 1, for 5m). `evaluate(alert, samples)` applies the aggregation per scrape, requires the condition to hold continuously for `for_duration` (gap or healthy sample restarts the interval), returns firing evidence (name, since, observed value). Single source of truth for the thresholds.
- [ ] `monitoring/alerts/alerts.yml` -- NEW Prometheus rule file rendering the three definitions: group `hindsight.queue`, one rule per alert; each `expr` references exactly one metric family; annotations carry metric, threshold rationale, source query (PromQL plus the producing SQL/HTTP probe), scope and cache age; comments note the flag and probe prerequisites.
- [ ] `monitoring/alerts/alert-thresholds.md` -- NEW spec document: per alert — metric, reconciled predicate (with the #1065 distinctness statement), threshold + provenance, source query, scope, cache age; prerequisites section; explicit non-goals (no pending_consolidation/eligible-memories alert here).
- [ ] `hindsight-api-slim/tests/test_alert_thresholds.py` -- NEW tests: simulated breach fires each alert; healthy values silent; continuous-for semantics (mid-window dip does not fire); aggregation (sum over per-series values; min across probe instances); every definition names exactly one metric family and no other `hindsight_*` family; `alerts.yml` stays in lockstep with the code definitions (each rule's expr/for lines match the rendered definition).

**Acceptance Criteria:**
- Given the module's definitions, when `evaluate` is called with a breach series (pending 520 for 30m / failed 1 for 10m / probe 0 for 5m), then the corresponding alert fires with its observed value; healthy series produce no firing.
- Given any definition or alerts.yml rule, when inspected, then it references exactly one metric family — no alert combines two predicates.
- Given alerts.yml, when the sync test runs, then every rule matches its code definition's rendered expr and `for` duration.
- Given `uv run pytest tests/test_alert_thresholds.py tests/test_backlog_metrics.py`, when run, then all pass.

## Implementation Notes

- Staleness bound reading (Design Notes said "2x cache_seconds, or the scrape interval for probes"): implemented literally — `staleness_bound_seconds()` returns `2 * cache_seconds` for the cached queue gauges (60s) and `cache_seconds` itself (the 30s probe/scrape interval) for `probe_success`, because a probe result has no server-side cache and one missed probe restarting a pending breach matches Prometheus absent-series semantics. Encoded via `alert.metric == PROBE_SUCCESS_METRIC` since the field list is fixed.
- `evaluate` returns the firing evidence of the alert's *current* (latest) continuous breach, or None if not firing at the end of the history: a breach that fired and later resolved is not reported (documented in the module docstring).
- The lockstep test parses `alerts.yml` with a small stdlib line parser (regex per key, first occurrence wins) instead of adding a PyYAML test dependency; it fails loudly if the rule count or names don't match the three definitions.
- Tests construct zero-duration copies of the definitions (`dataclasses.replace`) to observe aggregated values from a single scrape (sum/min/value folding) without waiting out the real for-durations.
- `progress-relay` CLI is not installed on this machine; commands ran directly.

## Plan Change Log

## Review Triage Log

### 2026-12-24 — Review pass (quick lens)
- verdicts: 0 findings — high 0, medium 0, low 0, false 0, maybe-false 0
- findings: none. The lens verified all four execution tasks delivered as new files, every acceptance criterion covered by a test, one-metric-family per alert in promql/expr/yml, DO-NOT-MODIFY files untouched, evaluator semantics traced through every test scenario, and no flake in the dip-test timing or `Sample.series`.

## Design Notes

Evaluator is pure and stdlib-only (dataclasses, no I/O, no engine imports) so it never touches the API startup path. Aggregation semantics: `sum` folds per-series values (queue gauges emit one series per operation_type/tenant), `min` across probe instances (any failing probe keeps readiness breach true), `value` for single-series. Continuous-for: samples are sorted by timestamp; a satisfying sample continues a breach only if the gap from the previous satisfying sample is within the metric's staleness bound (2x cache_seconds, or the scrape interval for probes); otherwise the interval restarts. This mirrors Prometheus `for:` closely enough for the simulation while staying deterministic.

Threshold provenance: pending<500 and failed=0 are the recorded healthy bounds from the consolidation-backlog recon (owner card gate). 30m/10m/5m windows ride out the 30s refresh cadence and normal snapshot drift the recon documents (queue moves between snapshots; Dec-11 failed rows persist for days, so any sustained non-zero failed count is meaningful).

## Verification

**Commands:**
- `cd hindsight-api-slim && uv run pytest tests/test_alert_thresholds.py tests/test_backlog_metrics.py -v` -- expected: all pass (simulated breaches fire; existing backlog gauge tests unaffected).
- `cd hindsight-api-slim && uv run ruff check hindsight_api/alert_thresholds.py tests/test_alert_thresholds.py` -- expected: clean.
- `cd hindsight-api-slim && uv run ty check hindsight_api/alert_thresholds.py` -- expected: no errors (or no new errors vs baseline).

**Manual checks (if no CLI):**
- `monitoring/alerts/alert-thresholds.md`: each alert section names one metric, one threshold, one source query; prerequisites and non-goals present.

## Auto Run Result

- **Status:** built (quick review, zero findings; ready for orchestrator verification and ticket completion)
- **Summary:** Defined the three alert thresholds — queue depth (`hindsight_async_operations{status="pending"}` sum >= 500 for 30m), failed operations (`hindsight_async_operations{status="failed"}` sum > 0 for 10m) and readiness (`probe_success{job="hindsight-readiness"}` min < 1 for 5m) — each naming exactly ONE reconciled metric, its threshold and its source query, honoring metric-conflict #1065 (pending operation rows, pending consolidation and eligible source memories stay distinct; failed operation rows are never mixed with failed consolidation memory rows). A pure-stdlib evaluator plus unit tests prove a simulated breach produces each alert and healthy values stay silent; a lockstep test keeps `alerts.yml` in sync with the code definitions.
- **Files changed:**
  - `hindsight-api-slim/hindsight_api/alert_thresholds.py` — new pure-stdlib single source of truth: three `AlertDefinition`s + `evaluate()` (continuous-for, gap/staleness restart, sum/min/value aggregation).
  - `monitoring/alerts/alerts.yml` — new Prometheus rule file, group `hindsight.queue`, three rules, one metric family per expr, annotations carrying metric/predicate/rationale/source query/scope/cache age, prerequisites in header comments.
  - `monitoring/alerts/alert-thresholds.md` — new operator spec: per-alert metric/predicate/threshold provenance/source query/scope/cache age, prerequisites, explicit non-goals.
  - `hindsight-api-slim/tests/test_alert_thresholds.py` — new 25-test simulated-breach suite (fires/silent/dip/aggregation/staleness/one-metric/yml lockstep).
  - plan file itself (this document) — new, tracked in the change set.
- **Review findings breakdown:** quick lens, 0 findings — 0 patches applied, 0 deferred, 0 rejected.
- **Follow-up review recommendation:** false — no patched entries this pass (patched by verdict: high 0, medium 0, low 0); no unverified risk named.
- **Verification performed:** `uv run pytest tests/test_alert_thresholds.py tests/test_backlog_metrics.py -v` → 33 passed (25 new + 8 existing backlog-gauge tests), exit 0; `uv run ruff check hindsight_api/alert_thresholds.py tests/test_alert_thresholds.py` → "All checks passed!"; `uv run ty check hindsight_api/alert_thresholds.py` → "All checks passed!". Matrix audit: 8/8 I/O-matrix rows covered by executed passing tests. Diff reviewed in full by the parent (913 insertions, 5 files, no existing file modified).
- **Residual risks:** (1) the readiness alert assumes a 30s probe interval for `probe_success{job="hindsight-readiness"}` — the deployment's actual probe cadence must match (documented in all three artifacts); wiring an actual probe exporter is operator work, out of scope by design. (2) The queue gauges only exist when `HINDSIGHT_API_METRICS_BACKLOG_ENABLED=true` (default false) — until the flag is on and the service redeployed, the two queue alerts have no data (documented prerequisite; production changes belong to other tickets). (3) `evaluate()` reports only the alert's current breach; a breach that fired and later resolved is not reported (documented firing contract).
