"""Alert thresholds for the reconciled queue metrics — single source of truth.

Three alerts, each naming exactly ONE reconciled metric family (metric
conflict #1065: pending operation rows, pending consolidation and eligible
source memories are distinct predicates and are never combined):

- ``HindsightQueueDepthHigh`` — sum of ``hindsight_async_operations{status="pending"}``
  >= 500 for 30m (worker queue backlog).
- ``HindsightFailedOperations`` — sum of ``hindsight_async_operations{status="failed"}``
  > 0 for 10m (stranded operation rows; failed rows persist, never self-clear).
- ``HindsightReadinessFiring`` — min ``probe_success{job="hindsight-readiness"}``
  < 1 for 5m (probe-based because the /health endpoints are excluded from HTTP
  instrumentation, so no request-metric exists for them).

This module is pure stdlib (dataclasses, no I/O, no engine imports) so importing
it never touches the API startup path. ``monitoring/alerts/alerts.yml`` renders
these definitions and ``tests/test_alert_thresholds.py`` asserts the two stay in
lockstep; the thresholds are provenance-documented in
``monitoring/alerts/alert-thresholds.md``.

Evaluator semantics: samples are sorted by timestamp and folded per scrape with
the alert's aggregation (``sum`` across per-series values, ``min`` across probe
instances, ``value`` for a single series). The condition must then hold
continuously for ``for_duration_seconds``: a healthy sample or a sampling gap
longer than the staleness bound restarts the breach interval. This mirrors
Prometheus ``for:`` closely enough for the simulation while staying
deterministic.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

# The reconciled metric families. OTel gauge names use dots
# (``hindsight.async_operations``); the Prometheus exporter renders them
# snake_case (hindsight-docs configuration.mdx, HINDSIGHT_API_METRICS_BACKLOG_ENABLED).
# Each alert references exactly one of these — never two.
ASYNC_OPERATIONS_METRIC = "hindsight_async_operations"
PROBE_SUCCESS_METRIC = "probe_success"

# Freshness of each source. The queue gauges read a cache refreshed every
# BACKLOG_METRICS_REFRESH_SECONDS = 30 (hindsight_api/metrics.py), so a scrape
# can be that stale; a probe result has no server-side cache — its freshest
# possible observation is one scrape/probe old (must match the deployment's
# probe interval).
BACKLOG_METRICS_REFRESH_SECONDS = 30.0
PROBE_INTERVAL_SECONDS = 30.0

# Reconciled healthy bounds from the consolidation-backlog recon (owner card
# gate: memory-health PASS means failed=0 and pending<500). Windows ride out
# the 30s refresh cadence and normal snapshot drift the recon documents.
QUEUE_DEPTH_THRESHOLD = 500.0
QUEUE_DEPTH_FOR_SECONDS = 30 * 60.0
FAILED_OPERATIONS_THRESHOLD = 0.0
FAILED_OPERATIONS_FOR_SECONDS = 10 * 60.0
READINESS_THRESHOLD = 1.0
READINESS_FOR_SECONDS = 5 * 60.0

# Job label the readiness probes must carry in the rule file's expr.
READINESS_PROBE_JOB = "hindsight-readiness"


@dataclass(frozen=True)
class AlertDefinition:
    """One alert: one metric family, one threshold, one source query."""

    name: str
    severity: str
    metric: str
    selector: str
    aggregation: str
    comparison: str
    threshold: float
    for_duration_seconds: float
    promql: str
    predicate: str
    scope: str
    cache_seconds: float
    rationale: str


@dataclass(frozen=True)
class Sample:
    """One scraped observation.

    A multi-series gauge emits one series per operation_type/tenant, so one
    scrape contributes several samples sharing the same ``timestamp_seconds``;
    ``evaluate`` folds them per scrape with the alert's aggregation.
    """

    timestamp_seconds: float
    value: float
    series: str = ""


@dataclass(frozen=True)
class AlertFiring:
    """Firing evidence: the alert, when its current breach started, the observed value."""

    name: str
    since: float
    observed_value: float


def _promql(aggregation: str, metric: str, selector: str) -> str:
    """Render the source query: ``sum(hindsight_async_operations{status="pending"})``."""
    if aggregation == "value":
        return f"{metric}{selector}"
    return f"{aggregation}({metric}{selector})"


QUEUE_DEPTH_ALERT = AlertDefinition(
    name="HindsightQueueDepthHigh",
    severity="warning",
    metric=ASYNC_OPERATIONS_METRIC,
    selector='{status="pending"}',
    aggregation="sum",
    comparison=">=",
    threshold=QUEUE_DEPTH_THRESHOLD,
    for_duration_seconds=QUEUE_DEPTH_FOR_SECONDS,
    promql=_promql("sum", ASYNC_OPERATIONS_METRIC, '{status="pending"}'),
    predicate=(
        "Sum of pending operation rows (async_operations.status='pending') across "
        "operation_type/tenant series — the worker queue backlog. NOT pending_consolidation "
        "(unconsolidated source memories, hindsight_consolidation_backlog) and NOT eligible "
        "source memories: those are distinct predicates (#1065) owned by the durability epic."
    ),
    scope="All tenants/schemas, all operation types (retain, consolidation, ...); per-bank "
    "labels stay off by default, so the sum is deployment-wide.",
    cache_seconds=BACKLOG_METRICS_REFRESH_SECONDS,
    rationale=(
        "pending<500 is the recorded healthy bound of the memory-health card gate "
        "(consolidation-backlog recon); the 30m window rides out the 30s gauge-refresh "
        "cadence and the snapshot drift the recon documents (queue moves between snapshots)."
    ),
)

FAILED_OPERATIONS_ALERT = AlertDefinition(
    name="HindsightFailedOperations",
    severity="critical",
    metric=ASYNC_OPERATIONS_METRIC,
    selector='{status="failed"}',
    aggregation="sum",
    comparison=">",
    threshold=FAILED_OPERATIONS_THRESHOLD,
    for_duration_seconds=FAILED_OPERATIONS_FOR_SECONDS,
    promql=_promql("sum", ASYNC_OPERATIONS_METRIC, '{status="failed"}'),
    predicate=(
        "Count of failed operation rows (async_operations.status='failed') — stranded work "
        "the #1065/C1-vs-C2 distinction calls C2. NOT failed consolidation memory rows "
        "(memory_units.consolidation_failed_at, hindsight_consolidation_failed): a "
        "permanently failed memory is a different unit with a different recovery path."
    ),
    scope="All tenants/schemas, all operation types; failed rows persist and never "
    "self-clear, so any sustained non-zero count is actionable.",
    cache_seconds=BACKLOG_METRICS_REFRESH_SECONDS,
    rationale=(
        "failed=0 is the recorded healthy bound of the memory-health card gate "
        "(consolidation-backlog recon); the 10m window filters one-off retries while Dec-11 "
        "failed rows persisted for days (queue-live-classified), so sustained non-zero is "
        "always meaningful."
    ),
)

READINESS_ALERT = AlertDefinition(
    name="HindsightReadinessFiring",
    severity="critical",
    metric=PROBE_SUCCESS_METRIC,
    selector=f'{{job="{READINESS_PROBE_JOB}"}}',
    aggregation="min",
    comparison="<",
    threshold=READINESS_THRESHOLD,
    for_duration_seconds=READINESS_FOR_SECONDS,
    promql=_promql("min", PROBE_SUCCESS_METRIC, f'{{job="{READINESS_PROBE_JOB}"}}'),
    predicate=(
        "Min probe_success across readiness probes hitting /health/ready — 1 when the API "
        "returns 200 (database reachable), 0 on 503. Probe-based because the health endpoints "
        "are excluded from HTTP instrumentation (excluded_urls = health,metrics), so no "
        "request-duration metric exists for them."
    ),
    scope="Every readiness probe instance for the hindsight API; min means any failing probe "
    "keeps the breach true.",
    cache_seconds=PROBE_INTERVAL_SECONDS,
    rationale=(
        "R2 readiness semantics: /health/ready returns 200 only when the database is "
        "reachable, and a 503 must gate traffic; 5m distinguishes a sustained outage from a "
        "single missed probe cycle."
    ),
)

ALL_ALERTS = (QUEUE_DEPTH_ALERT, FAILED_OPERATIONS_ALERT, READINESS_ALERT)


def staleness_bound_seconds(alert: AlertDefinition) -> float:
    """Max gap between satisfying samples that keeps a breach interval alive.

    Gauge-backed alerts read a cache refreshed every ``cache_seconds``, so a gap
    up to twice the refresh window still carries the previous count. Probe
    results have no server-side cache — the scrape interval is their freshness —
    so the bound is one scrape: a missed probe restarts the breach, which is
    itself a failure signal.
    """
    if alert.metric == PROBE_SUCCESS_METRIC:
        return alert.cache_seconds
    return 2 * alert.cache_seconds


def rendered_expr(alert: AlertDefinition) -> str:
    """The alerts.yml ``expr``: source query plus comparison and threshold."""
    threshold = int(alert.threshold) if alert.threshold == int(alert.threshold) else alert.threshold
    return f"{alert.promql} {alert.comparison} {threshold}"


def rendered_for(alert: AlertDefinition) -> str:
    """The alerts.yml ``for`` duration (Prometheus duration string)."""
    seconds = alert.for_duration_seconds
    if seconds >= 60 and seconds % 60 == 0:
        return f"{int(seconds // 60)}m"
    return f"{seconds:g}s"


def _aggregate(aggregation: str, values: list[float]) -> float:
    if aggregation == "sum":
        return sum(values)
    if aggregation == "min":
        return min(values)
    if aggregation == "value":
        if len(values) != 1:
            raise ValueError(f"'value' aggregation expects one series per scrape, got {len(values)}")
        return values[0]
    raise ValueError(f"unsupported aggregation: {aggregation!r}")


def _holds(alert: AlertDefinition, observed: float) -> bool:
    if alert.comparison == ">=":
        return observed >= alert.threshold
    if alert.comparison == ">":
        return observed > alert.threshold
    if alert.comparison == "<":
        return observed < alert.threshold
    raise ValueError(f"unsupported comparison: {alert.comparison!r}")


def evaluate(alert: AlertDefinition, samples: Iterable[Sample]) -> AlertFiring | None:
    """Simulate the alert over a sample history.

    Samples are sorted by timestamp and folded per scrape with the alert's
    aggregation; the condition must hold continuously for
    ``for_duration_seconds`` before the alert fires. A healthy sample or a gap
    beyond ``staleness_bound_seconds`` restarts the breach interval.

    Returns the firing evidence of the alert's current (latest) breach — or
    None when the alert is not firing at the end of the history (a breach that
    fired and later resolved is not reported).
    """
    scrapes: dict[float, list[float]] = {}
    for sample in samples:
        scrapes.setdefault(sample.timestamp_seconds, []).append(sample.value)

    breach_start: float | None = None
    last_satisfying: float | None = None
    firing: AlertFiring | None = None
    bound = staleness_bound_seconds(alert)

    for ts in sorted(scrapes):
        observed = _aggregate(alert.aggregation, scrapes[ts])
        if not _holds(alert, observed):
            breach_start = None
            last_satisfying = None
            firing = None
            continue
        if breach_start is not None and last_satisfying is not None and ts - last_satisfying > bound:
            breach_start = ts  # sampling gap: the breach interval restarts
            firing = None
        elif breach_start is None:
            breach_start = ts
        last_satisfying = ts
        if ts - breach_start >= alert.for_duration_seconds:
            firing = AlertFiring(name=alert.name, since=breach_start, observed_value=observed)

    return firing
