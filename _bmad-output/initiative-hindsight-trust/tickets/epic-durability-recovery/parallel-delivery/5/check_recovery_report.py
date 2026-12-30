#!/usr/bin/env python3
"""Check the recovery report buckets against a timestamped snapshot.

Ticket 3.5 (epic-durability-recovery, R3): the recovery report counts
operations by a VERIFIED TERMINAL FACT (``retry_completed`` = number of ops
whose terminal state is observed as ``completed`` in the durable
``async_operations`` record after bounded polling), NEVER by HTTP 200 on the
async retain submit — a 200/202 accept proves the operation was accepted, not
that it completed.

This script is the executable mirror of the authoritative definition document
``recovery-report-contract.md``. It reads a timestamped snapshot (JSON, same
shape the source queries produce), buckets each operation by its verified
terminal fact, and asserts the computed counts AND id lists equal the recorded
``expected`` block, plus the invariants: every listed id exists in the
snapshot, and a 200-with-incomplete operation is never counted as completed.

Usage::

    python check_recovery_report.py <snapshot.json>

Exit code 0 = all buckets reproduced + invariants hold; 1 = mismatch.

Pure stdlib (json only). Snapshot examples in ``samples/``.

Buckets (verbatim from the contract doc):

- retry_completed:       verified == true AND terminal == 'completed'
- retry_failed:          verified == true AND terminal == 'failed'
- http200_not_completed: submit_http is a 2xx AND NOT (verified == true AND
                         terminal == 'completed') — accepted but never
                         fact-verified completed; never counted as completed.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def _is_2xx(http: Any) -> bool:
    """Async-submit accepts are 200/202; anything 2xx means 'accepted', not done."""
    return isinstance(http, int) and 200 <= http < 300


def _op_id(op: dict[str, Any]) -> str | None:
    """The id the report lists: stable operation_id, falling back to the sha256.

    Returns ``None`` when neither is a usable non-empty string. Schema
    validation rejects such rows, so a missing identity can never silently
    degrade to "<missing-id>".
    """
    for key in ("operation_id", "id_sha256"):
        value = op.get(key)
        if isinstance(value, str) and value:
            return value
    return None


def bucket_operations(async_operations: list[dict[str, Any]]) -> dict[str, list[str]]:
    """Bucket each operation by its verified terminal fact (never by submit HTTP).

    Only a literal JSON boolean ``true`` counts as verified: a string like
    ``"false"`` (or any other truthy non-boolean) is never accepted. An
    operation with no usable identity, or a duplicate id, is skipped here and
    reported as a schema error by ``validate_schema`` — it is never bucketed
    under "<missing-id>" and never double-counted.
    """
    buckets: dict[str, list[str]] = {
        "retry_completed": [],
        "retry_failed": [],
        "http200_not_completed": [],
    }
    seen: set[str] = set()
    for op in async_operations:
        oid = _op_id(op)
        if oid is None or oid in seen:
            continue
        seen.add(oid)
        verified = op.get("verified") is True
        terminal = op.get("terminal")
        if verified and terminal == "completed":
            buckets["retry_completed"].append(oid)
        elif verified and terminal == "failed":
            buckets["retry_failed"].append(oid)
        elif _is_2xx(op.get("submit_http")):
            buckets["http200_not_completed"].append(oid)
    return buckets


def check_invariants(
    buckets: dict[str, list[str]], all_ids: list[str]
) -> list[str]:
    """Cross-bucket and existence invariants from the contract doc."""
    errors: list[str] = []
    completed = set(buckets["retry_completed"])
    failed = set(buckets["retry_failed"])
    incomplete = set(buckets["http200_not_completed"])

    # A 200-with-incomplete must never be counted as completed (disjointness).
    overlap = sorted(completed & incomplete)
    if overlap:
        errors.append(
            "overlap: ops counted as both completed and http200-not-completed: " + ", ".join(overlap)
        )

    # Each bucket's ids must actually exist in the snapshot.
    known = set(all_ids)
    for bucket, ids in buckets.items():
        missing = sorted(set(ids) - known)
        if missing:
            errors.append(f"{bucket}: listed ids missing from snapshot: " + ", ".join(missing))

    # Counts must equal listed ids (a count with no listed ids is a bug).
    for bucket in ("retry_completed", "retry_failed", "http200_not_completed"):
        pass  # id-vs-count parity is asserted against expected; nothing to add here.

    _ = failed  # retry_failed is a report ledger, not a gate; presence is reproduced via expected.
    return errors


def _sorted_expect(ids: list[str]) -> list[str]:
    return sorted(ids)


def validate_schema(snapshot: Any) -> list[str]:
    """Strict typed-JSON validation against the contract schema.

    Rejects malformed source data instead of silently coercing it: ``verified``
    must be a literal JSON boolean (a string like ``"false"`` is malformed),
    ``terminal`` must be a string, every operation must carry a usable identity
    (non-empty ``operation_id`` or ``id_sha256``), and duplicate operation ids
    are rejected so an operation is never counted twice. Returns a list of
    human-readable error messages (empty when the snapshot is conformant).
    """
    errors: list[str] = []
    if not isinstance(snapshot, dict):
        return ["snapshot root must be a JSON object"]

    async_operations = snapshot.get("async_operations")
    if not isinstance(async_operations, list):
        return ["'async_operations' must be a list"]

    for index, op in enumerate(async_operations):
        location = f"async_operations[{index}]"
        if not isinstance(op, dict):
            errors.append(f"{location}: operation must be an object")
            continue

        verified = op.get("verified")
        if not isinstance(verified, bool):
            errors.append(
                f"{location}: 'verified' must be a literal JSON boolean "
                f"(true/false), got {json.dumps(verified)}"
            )

        terminal = op.get("terminal")
        if not isinstance(terminal, str):
            errors.append(
                f"{location}: 'terminal' must be a string, got {json.dumps(terminal)}"
            )

        if _op_id(op) is None:
            errors.append(
                f"{location}: operation identity missing — 'operation_id' or "
                f"'id_sha256' must be a non-empty string"
            )

    # Duplicate usable ids would double-count the same operation.
    seen: set[str] = set()
    for op in async_operations:
        if not isinstance(op, dict):
            continue
        oid = _op_id(op)
        if oid is None:
            continue
        if oid in seen:
            errors.append(f"duplicate operation id '{oid}' (would double-count)")
        seen.add(oid)

    return errors


def check_snapshot(snapshot: dict[str, Any]) -> tuple[dict[str, list[str]], list[str]]:
    """Bucket the snapshot and assert counts + id sets match the expected block."""
    errors: list[str] = []
    errors.extend(validate_schema(snapshot))

    async_operations = snapshot.get("async_operations", [])
    all_ids = [oid for oid in (_op_id(op) for op in async_operations) if oid is not None]
    buckets = bucket_operations(async_operations)

    errors.extend(check_invariants(buckets, all_ids))

    expected = snapshot.get("expected")
    if not isinstance(expected, dict):
        errors.append("expected block missing or not an object")
        return buckets, errors

    for bucket, observed_ids in buckets.items():
        spec = expected.get(bucket)
        if not isinstance(spec, dict):
            errors.append(f"expected block missing '{bucket}'")
            continue
        observed_sorted = _sorted_expect(observed_ids)
        recorded_count = spec.get("count")
        recorded_ids = spec.get("ids")
        if isinstance(recorded_count, int) and observed_sorted != sorted(recorded_ids or []):
            errors.append(
                f"{bucket}: ids {observed_sorted} != recorded {sorted(recorded_ids or [])}"
            )
        if isinstance(recorded_count, int) and len(observed_sorted) != recorded_count:
            errors.append(
                f"{bucket}: count {len(observed_sorted)} != recorded count {recorded_count} "
                f"(ids: {observed_sorted} vs recorded {sorted(recorded_ids or [])})"
            )
        elif not isinstance(recorded_count, int):
            errors.append(f"{bucket}: expected block has no integer count")

    # A fabricated 200-with-incomplete must be absent from retry_completed ids:
    # that is the R3 invariant, and it is already guaranteed by the disjointness
    # invariant plus the bucketing rule (verified==false falls to the 2xx bucket).
    return buckets, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("snapshot", type=Path, help="timestamped recovery snapshot JSON (see samples/)")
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

    buckets, errors = check_snapshot(data)

    print(f"snapshot: {args.snapshot}")
    print(f"captured_at: {captured_at}")
    for bucket in ("retry_completed", "retry_failed", "http200_not_completed"):
        counts = len(buckets[bucket])
        ids = ", ".join(_sorted_expect(buckets[bucket])) if counts else "(none)"
        print(f"  {bucket:<21} = {counts}  ids={ids}")

    if canonical:
        # The canonical fixture is the accepted 3.18 receipt: it must exercise
        # all three buckets, not silently reduce to the common case.
        basis = {k: len(v) for k, v in buckets.items()}
        if basis.get("retry_completed", 0) < 1 or basis.get("retry_failed", 0) < 1:
            errors.append(
                "canonical snapshot must exercise both a fact-verified completed op "
                "and a fact-verified failed op: " + str(basis)
            )

    if errors:
        print("RESULT: FAIL")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("RESULT: PASS — counts and ids reproduced; every reported completion is a verified terminal fact")
    return 0


if __name__ == "__main__":
    sys.exit(main())
