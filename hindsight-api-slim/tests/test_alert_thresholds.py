"""
Tests for the alert thresholds (alert_thresholds.py) and their rendering into
monitoring/alerts/alerts.yml.

Pure-simulation tests, no DB and no engine imports — the evaluator is stdlib
only. Each alert must name exactly ONE metric family (metric conflict #1065:
pending operation rows, pending consolidation and eligible source memories are
distinct predicates and are never combined), and alerts.yml must stay in
lockstep with the code definitions.
"""

import re
from dataclasses import replace
from pathlib import Path

import pytest

from hindsight_api.alert_thresholds import (
    ALL_ALERTS,
    ASYNC_OPERATIONS_METRIC,
    FAILED_OPERATIONS_ALERT,
    PROBE_SUCCESS_METRIC,
    QUEUE_DEPTH_ALERT,
    READINESS_ALERT,
    Sample,
    evaluate,
    rendered_expr,
    rendered_for,
    staleness_bound_seconds,
)

ALERTS_YML = Path(__file__).resolve().parents[2] / "monitoring" / "alerts" / "alerts.yml"

# Scrapes arrive every 30s — the gauge refresh cadence for the queue gauges and
# the assumed probe interval for readiness.
CADENCE = 30.0


def _history(value_by_scrape, series="op_type=retain"):
    """One series scraped every CADENCE seconds from t=0.

    ``value_by_scrape`` maps scrape index -> value, so gaps and dips are
    expressed by simply omitting or overriding an index.
    """
    return [Sample(i * CADENCE, v, series) for i, v in sorted(value_by_scrape.items())]


def _two_series(total_scrapes, v1, v2):
    """Two series of one gauge, scraped together at every timestamp."""
    return [Sample(i * CADENCE, v1, "op_type=retain") for i in range(total_scrapes + 1)] + [
        Sample(i * CADENCE, v2, "op_type=consolidation") for i in range(total_scrapes + 1)
    ]


def _probes(total_scrapes, probe1, probe2):
    """Two readiness probe instances scraped together at every timestamp."""
    return [Sample(i * CADENCE, probe1, 'instance="p1"') for i in range(total_scrapes + 1)] + [
        Sample(i * CADENCE, probe2, 'instance="p2"') for i in range(total_scrapes + 1)
    ]


# --- breaches fire; healthy stays silent -------------------------------------


def test_queue_depth_breach_fires_with_observed_value():
    # 520 pending across two series, held for 30m -> fires with the summed value.
    samples = _two_series(total_scrapes=60, v1=500, v2=20)  # t=0..1800 (30m), sum 520
    firing = evaluate(QUEUE_DEPTH_ALERT, samples)
    assert firing is not None
    assert firing.name == "HindsightQueueDepthHigh"
    assert firing.since == 0.0
    assert firing.observed_value == 520


def test_queue_depth_healthy_stays_silent():
    # 100 pending for a full hour of scrapes -> never fires.
    samples = _two_series(total_scrapes=120, v1=60, v2=40)
    assert evaluate(QUEUE_DEPTH_ALERT, samples) is None


def test_queue_depth_breach_at_threshold_is_inclusive():
    # Exactly 500 (the gate's healthy bound) satisfies >= 500 for the full window.
    samples = _two_series(total_scrapes=60, v1=250, v2=250)
    firing = evaluate(QUEUE_DEPTH_ALERT, samples)
    assert firing is not None and firing.observed_value == 500


def test_queue_depth_dip_mid_window_does_not_fire():
    # Breach broken by one healthy sample before 30m elapse; the post-dip
    # stretch (29.5m) is shorter than the for-duration, so nothing fires.
    samples = _history({i: 520 for i in range(59)})  # t=0..1740
    samples += _history({59: 0, **{i: 520 for i in range(60, 119)}})  # dip at 1770, then to 3570
    assert evaluate(QUEUE_DEPTH_ALERT, samples) is None


def test_failed_operations_breach_fires():
    # One stranded failed operation row, sustained for 10m -> fires.
    samples = _history({i: 1 for i in range(21)})  # t=0..600 (10m)
    firing = evaluate(FAILED_OPERATIONS_ALERT, samples)
    assert firing is not None
    assert firing.name == "HindsightFailedOperations"
    assert firing.since == 0.0
    assert firing.observed_value == 1


def test_failed_operations_healthy_stays_silent():
    samples = _history({i: 0 for i in range(30)})
    assert evaluate(FAILED_OPERATIONS_ALERT, samples) is None


def test_failed_operations_single_scrape_blip_does_not_fire():
    # A one-scrape failed row that clears within the 10m window is not sustained.
    samples = _history({i: 0 for i in range(30)})
    samples += _history({12: 1})
    assert evaluate(FAILED_OPERATIONS_ALERT, samples) is None


def test_readiness_breach_fires_across_probe_instances():
    # Any failing probe (min across instances) for 5m -> fires with observed 0.
    samples = _probes(total_scrapes=10, probe1=1, probe2=0)  # t=0..300 (5m)
    firing = evaluate(READINESS_ALERT, samples)
    assert firing is not None
    assert firing.name == "HindsightReadinessFiring"
    assert firing.since == 0.0
    assert firing.observed_value == 0


def test_readiness_single_failing_probe_keeps_breach_true():
    # min aggregation: one failing instance among many keeps the breach true.
    samples = _probes(total_scrapes=10, probe1=1, probe2=0)
    assert evaluate(READINESS_ALERT, samples) is not None


def test_readiness_healthy_stays_silent():
    samples = _probes(total_scrapes=30, probe1=1, probe2=1)
    assert evaluate(READINESS_ALERT, samples) is None


def test_readiness_single_missed_cycle_does_not_fire():
    # One 503 scrape that recovers within the 5m window is not sustained.
    samples = _history({i: 1 for i in range(30)})
    samples += _history({10: 0}, series='instance="p1"')  # one failing scrape at t=300
    assert evaluate(READINESS_ALERT, samples) is None


# --- sample ordering, gaps and staleness -------------------------------------


def test_unsorted_samples_are_sorted_before_evaluation():
    samples = _two_series(total_scrapes=60, v1=500, v2=20)
    shuffled = list(reversed(samples))
    firing = evaluate(QUEUE_DEPTH_ALERT, shuffled)
    assert firing is not None and firing.observed_value == 520 and firing.since == 0.0


def test_gap_within_staleness_bound_continues_the_interval():
    # One missed scrape (60s gap, exactly the 2x-cache bound) does not reset a
    # pending 30m breach.
    samples = _history({i: 520 for i in range(61) if i != 30})  # t=0..1800 minus t=900
    firing = evaluate(QUEUE_DEPTH_ALERT, samples)
    assert firing is not None and firing.since == 0.0


def test_gap_beyond_staleness_bound_restarts_the_interval():
    # A 630s gap is far beyond the 60s staleness bound: the breach interval
    # restarts at t=1500 and the remaining 870s < 30m, so nothing fires.
    samples = _history({i: 520 for i in range(30)})  # t=0..870
    samples += _history({i: 520 for i in range(50, 80)})  # t=1500..2370
    assert evaluate(QUEUE_DEPTH_ALERT, samples) is None


def test_empty_samples_do_not_fire():
    for alert in ALL_ALERTS:
        assert evaluate(alert, []) is None


# --- aggregation semantics ----------------------------------------------------


def test_sum_folds_per_series_values_per_scrape():
    # A zero-duration copy of the alert fires on one scrape, exposing the
    # aggregated value directly: 100 + 200 + 300 across three series.
    alert = replace(QUEUE_DEPTH_ALERT, for_duration_seconds=0.0)
    samples = [Sample(0, 100, "a"), Sample(0, 200, "b"), Sample(0, 300, "c")]
    firing = evaluate(alert, samples)
    assert firing is not None and firing.observed_value == 600


def test_min_aggregation_across_probe_instances():
    # The firing evidence carries the min across instances (0, not 1).
    samples = _probes(total_scrapes=10, probe1=1, probe2=0)
    firing = evaluate(READINESS_ALERT, samples)
    assert firing is not None and firing.observed_value == 0


def test_value_aggregation_takes_the_single_series():
    alert = replace(
        QUEUE_DEPTH_ALERT,
        selector='{status="pending",operation_type="consolidation"}',
        aggregation="value",
        promql='hindsight_async_operations{status="pending",operation_type="consolidation"}',
        threshold=0.0,
        for_duration_seconds=0.0,
    )
    firing = evaluate(alert, [Sample(0, 42.0, "consolidation")])
    assert firing is not None and firing.observed_value == 42


def test_value_aggregation_rejects_multiple_series():
    alert = replace(QUEUE_DEPTH_ALERT, aggregation="value", promql="hindsight_async_operations", threshold=0.0)
    with pytest.raises(ValueError):
        evaluate(alert, [Sample(0, 1.0, "a"), Sample(0, 2.0, "b")])


# --- one metric family per alert (#1065) --------------------------------------

_KNOWN_FAMILIES = {
    ASYNC_OPERATIONS_METRIC,
    PROBE_SUCCESS_METRIC,
    "hindsight_consolidation_backlog",
    "hindsight_consolidation_failed",
}
_METRIC_TOKEN = re.compile(r"[a-zA-Z_:][a-zA-Z0-9_:]*")


def _families_in(expression: str) -> set[str]:
    """Metric families referenced by a PromQL expression (hindsight_* or probe_success)."""
    return {t for t in _METRIC_TOKEN.findall(expression) if t in _KNOWN_FAMILIES}


def test_every_definition_references_exactly_one_metric_family():
    for alert in ALL_ALERTS:
        families = _families_in(alert.promql)
        assert families == {alert.metric}, f"{alert.name} combines predicates: {families}"
        # The rendered expr adds only comparison/threshold — no second family.
        assert _families_in(rendered_expr(alert)) == {alert.metric}, alert.name


def test_queue_alerts_use_operation_rows_not_memory_gauges():
    # The #1065/C1-vs-C2 distinction: these alerts read operation rows
    # (hindsight_async_operations), never the consolidation memory gauges.
    for alert in (QUEUE_DEPTH_ALERT, FAILED_OPERATIONS_ALERT):
        assert alert.metric == ASYNC_OPERATIONS_METRIC
        assert "hindsight.consolidation.failed" not in alert.predicate
        assert "consolidation_backlog" not in alert.promql and "consolidation_failed" not in alert.promql


def test_readiness_alert_uses_probe_metric():
    assert READINESS_ALERT.metric == PROBE_SUCCESS_METRIC
    assert 'job="hindsight-readiness"' in READINESS_ALERT.promql


# --- rendering and alerts.yml lockstep ----------------------------------------


def test_rendered_expressions_and_durations():
    assert rendered_expr(QUEUE_DEPTH_ALERT) == 'sum(hindsight_async_operations{status="pending"}) >= 500'
    assert rendered_for(QUEUE_DEPTH_ALERT) == "30m"
    assert rendered_expr(FAILED_OPERATIONS_ALERT) == 'sum(hindsight_async_operations{status="failed"}) > 0'
    assert rendered_for(FAILED_OPERATIONS_ALERT) == "10m"
    assert rendered_expr(READINESS_ALERT) == 'min(probe_success{job="hindsight-readiness"}) < 1'
    assert rendered_for(READINESS_ALERT) == "5m"


def test_staleness_bounds():
    # Cached gauges tolerate 2x the refresh window; a probe result is one scrape old.
    assert staleness_bound_seconds(QUEUE_DEPTH_ALERT) == 60.0
    assert staleness_bound_seconds(FAILED_OPERATIONS_ALERT) == 60.0
    assert staleness_bound_seconds(READINESS_ALERT) == 30.0


def _parse_alert_rules(path: Path) -> list[dict[str, str]]:
    """Minimal parser for our own alerts.yml shape (stdlib; no yaml dependency)."""
    rules: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*- alert:\s*(\S+)\s*$", raw)
        if m:
            current = {"alert": m.group(1)}
            rules.append(current)
            continue
        if current is None:
            continue
        for key in ("expr", "for", "severity"):
            m = re.match(rf"\s+{key}:\s*(.+?)\s*$", raw)
            if m and key not in current:
                current[key] = m.group(1)
                break
    return rules


def test_alerts_yml_stays_in_lockstep_with_definitions():
    rules = _parse_alert_rules(ALERTS_YML)
    assert len(rules) == len(ALL_ALERTS), f"expected {len(ALL_ALERTS)} rules, parsed {len(rules)}"
    by_name = {r["alert"]: r for r in rules}
    assert set(by_name) == {a.name for a in ALL_ALERTS}
    for alert in ALL_ALERTS:
        rule = by_name[alert.name]
        assert rule["expr"] == rendered_expr(alert), alert.name
        assert rule["for"] == rendered_for(alert), alert.name
        assert rule["severity"] == alert.severity, alert.name
        # Each rendered rule in the file references exactly one metric family.
        assert _families_in(rule["expr"]) == {alert.metric}, alert.name
