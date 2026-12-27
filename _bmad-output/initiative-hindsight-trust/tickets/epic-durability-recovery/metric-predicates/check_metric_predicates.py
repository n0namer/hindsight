#!/usr/bin/env python3
"""Check queue metric predicates against a timestamped snapshot.

Ticket 3.6 (epic-durability-recovery, R4): pending_operations,
pending_consolidation and eligible_source_memories are DISTINCT predicates
(#1065). This script is the executable mirror of the authoritative definition
document ``queue-metric-predicates.md``: it applies each predicate to a
timestamped snapshot (JSON, same shape the source queries produce) and asserts
the computed values equal the recorded numbers, plus that no gate combines two
metrics.

Usage::

    python check_metric_predicates.py <snapshot.json> [--require-distinct]

Exit code 0 = all predicates reproduced + single-metric-per-gate; 1 = mismatch.

Pure stdlib (json only). Snapshot examples in ``samples/sample_snapshot.json``.

Predicates (verbatim from hindsight-api-slim source; see the definition doc):

- pending_operations:       async_operations.status == 'pending'
                            (metrics.py ``_refresh_backlog``)
- pending_consolidation:    memory_units.consolidated_at IS NULL AND
                            consolidation_failed_at IS NULL AND
                            fact_type IN ('experience','world')
                            (pg/admin.py ``count_consolidation_backlog``,
                             pg/counts.py ``consolidation_freshness.pending``)
- eligible_source_memories: the pending_consolidation base PLUS scoped
                            containment tags @> scope (OR over the bank's
                            observation scopes) PLUS the _COUNT_LIMIT floor;
                            per bank (pg/reads.py ``count_unconsolidated``,
                             consolidator.py ``_count_unconsolidated_rows``)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# The floor the consolidator uses for the eligible count (consolidator.py:1833).
_COUNT_LIMIT = 100_000

# Fact types the consolidation predicates count (never 'observation', ...).
_CONSOLIDATABLE_FACT_TYPES = {"experience", "world"}


def _empty_or_null(value: Any) -> bool:
    """True when a timestamp field is absent/null (JSON null) — 'not stamped'."""
    return value is None


def count_pending_operations(async_operations: list[dict[str, Any]]) -> int:
    """async_operations.status == 'pending' (worker queue backlog subset)."""
    total = 0
    for row in async_operations:
        repeat = int(row.get("_repeat", 1))
        if row.get("status") == "pending":
            total += repeat
    return total


def count_pending_consolidation(memory_units: list[dict[str, Any]]) -> int:
    """Unconsolidated, not-failed, experience/world memories (all banks)."""
    total = 0
    for row in memory_units:
        repeat = int(row.get("_repeat", 1))
        if (
            _empty_or_null(row.get("consolidated_at"))
            and _empty_or_null(row.get("consolidation_failed_at"))
            and row.get("fact_type") in _CONSOLIDATABLE_FACT_TYPES
        ):
            total += repeat
    return total


def _row_matches_scope(tags: list[str] | None, scope: list[str] | None) -> bool:
    """``tags @> scope`` containment: every tag of the scope is on the row.

    An unscoped (None/empty) scope matches every row, mirroring
    ``count_unconsolidated`` (``unscoped = any(scope is None)`` collapses the OR
    filter away).
    """
    if not scope:
        return True
    row_tags = set(tags or [])
    return set(scope).issubset(row_tags)


def count_eligible_source_memories(
    memory_units: list[dict[str, Any]], observation_scopes: dict[str, list[list[str] | None]]
) -> int:
    """Pending-consolidation base AND scoped containment, OR over scopes, floored at _COUNT_LIMIT.

    Mirrors ``count_unconsolidated``: per bank, rows matching ANY of the bank's
    observation scopes count once (id is the PK), the inner LIMIT floors each
    bank's contribution at _COUNT_LIMIT exactly as the SQL does.
    """
    # Memory rows are keyed already by the sequence; group per bank for the floor.
    per_bank_rows: dict[str, list[dict[str, Any]]] = {}
    for row in memory_units:
        per_bank_rows.setdefault(row.get("bank_id") or "default", []).append(row)

    total = 0
    for bank_id, rows in per_bank_rows.items():
        scopes: list[list[str] | None] = observation_scopes.get(bank_id) or [None]
        bank_count = 0
        for row in rows:
            repeat = int(row.get("_repeat", 1))
            if not (
                _empty_or_null(row.get("consolidated_at"))
                and _empty_or_null(row.get("consolidation_failed_at"))
                and row.get("fact_type") in _CONSOLIDATABLE_FACT_TYPES
            ):
                continue
            if any(_row_matches_scope(row.get("tags"), scope) for scope in scopes):
                bank_count += repeat
        # The inner LIMIT floors the count at _COUNT_LIMIT per bank (reads.py).
        total += min(bank_count, _COUNT_LIMIT)
    return total


#: Gate-name -> the single metric family it reads: exactly one entry, never two.
GATE_METRIC_INDEX = {
    "pending_operations": "pending_operations",
    "pending_consolidation": "pending_consolidation",
    "eligible_source_memories": "eligible_source_memories",
    "failed_operations": "failed_operations",  # 4th unit: async_operations.status='failed'
    "probe_success": "probe_success",  # R2 readiness, not one of the three
}
_ALLOWED_GATE_METRICS = set(GATE_METRIC_INDEX.values())


def check_gates_single_metric(gates: list[dict[str, Any]]) -> list[str]:
    """No gate combines two metrics: each gate names exactly one family."""
    errors: list[str] = []
    for gate in gates:
        name = gate.get("name", "<unnamed>")
        metric = gate.get("metric")
        if isinstance(metric, list) and len(metric) > 1:
            errors.append(f"gate '{name}' combines {len(metric)} metrics: {metric}")
            continue
        if not isinstance(metric, str) or metric not in _ALLOWED_GATE_METRICS:
            errors.append(f"gate '{name}' does not name exactly one metric family: {metric!r}")
    return errors


def check_snapshot(snapshot: dict[str, Any], require_distinct: bool) -> tuple[dict[str, int], list[str]]:
    """Run the three predicates and the gate check; return (metrics, errors)."""
    errors: list[str] = []
    observed = {
        "pending_operations": count_pending_operations(snapshot.get("async_operations", [])),
        "pending_consolidation": count_pending_consolidation(snapshot.get("memory_units", [])),
        "eligible_source_memories": count_eligible_source_memories(
            snapshot.get("memory_units", []), snapshot.get("observation_scopes", {})
        ),
    }

    expected = snapshot.get("expected")
    if isinstance(expected, dict):
        for metric, recorded in expected.items():
            if metric not in observed:
                errors.append(f"expected block names unknown metric: {metric}")
                continue
            if observed[metric] != recorded:
                errors.append(f"{metric}: observed {observed[metric]} != recorded {recorded}")

    if require_distinct:
        vals = list(observed.values())
        if len(set(vals)) != len(vals):
            errors.append(
                "the three metrics are NOT pairwise distinct: "
                + ", ".join(f"{name}={value}" for name, value in observed.items())
            )

    gates = snapshot.get("gates", [])
    gate_errors = check_gates_single_metric(gates)
    if gate_errors:
        errors.append("single-metric-per-gate violations: " + " | ".join(gate_errors))

    return observed, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("snapshot", type=Path, help="timestamped snapshot JSON (see samples/sample_snapshot.json)")
    parser.add_argument("--require-distinct", action="store_true", help="fail if the three metrics coincide")
    args = parser.parse_args(argv)

    if not args.snapshot.exists():
        print(f"FAIL: snapshot not found: {args.snapshot}", file=sys.stderr)
        return 1

    try:
        data = json.loads(args.snapshot.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"FAIL: invalid JSON in {args.snapshot}: {e}", file=sys.stderr)
        return 1

    captured_at = data.get("captured_at")
    canonical = bool(data.get("canonical"))
    require_distinct = args.require_distinct or canonical

    observed, errors = check_snapshot(data, require_distinct)

    print(f"snapshot: {args.snapshot}")
    print(f"captured_at: {captured_at}")
    for name, value in observed.items():
        print(f"  {name:<24} = {value}")
    if errors:
        print("RESULT: FAIL")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("RESULT: PASS — all recorded numbers reproduced; every gate names exactly one metric")
    return 0


if __name__ == "__main__":
    sys.exit(main())
