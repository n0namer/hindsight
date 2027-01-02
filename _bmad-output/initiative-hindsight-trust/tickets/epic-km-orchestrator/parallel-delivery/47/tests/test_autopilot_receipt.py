"""Focused regression: autopilot audit receipt validator (ticket 9.47).

Maps every verify clause and every I/O & Edge-Case Matrix row to a test.
Pure local unit tests: pydantic + pytest only; no DB/network/LLM.
"""

import json
from pathlib import Path

import pytest

from autopilot_receipt import (
    DECISION_VALUES,
    SCOPE_VALUES,
    AutopilotReceipt,
    ReceiptVerdict,
    validate_receipt,
)

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


def load(name: str) -> dict:
    with open(FIXTURES / name, encoding="utf-8") as fh:
        return json.load(fh)


# ---- Matrix: POSITIVE_ACTION ----

def test_positive_action_is_valid_and_success():
    verdict = validate_receipt(load("positive_action.json"))
    assert verdict.valid is True
    assert verdict.success is True
    assert verdict.errors == []


def test_positive_action_changed_post_state():
    rec = load("positive_action.json")
    prior = {"registry_version": 2, "applied_facts": 0, "authority": "before"}
    verdict = validate_receipt(rec, prior_post_state=prior)
    assert verdict.valid is True
    assert verdict.success is True


# ---- Matrix: OWNER_OVERRIDE ----

def test_owner_override_is_valid_and_success():
    verdict = validate_receipt(load("owner_override.json"))
    assert verdict.valid is True
    assert verdict.success is True
    assert verdict.errors == []


# ---- Matrix: REJECTED / HELD_FOR_OWNER / REFUSAL (never success) ----

@pytest.mark.parametrize("name", ["rejected.json", "held_for_owner.json", "refusal.json"])
def test_non_executing_decisions_never_count_as_success(name):
    verdict = validate_receipt(load(name))
    assert verdict.valid is True
    assert verdict.success is False
    assert verdict.errors == []


def test_success_count_ignores_non_executing_decisions():
    receipts = [load(n) for n in ("positive_action.json", "rejected.json", "held_for_owner.json", "refusal.json")]
    success_count = sum(1 for r in receipts if validate_receipt(r).success)
    assert success_count == 1


# ---- Matrix: MISSING_SCOPE / MISSING_TRACE / MISSING_REVERSAL / UNKNOWN_DECISION ----

@pytest.mark.parametrize(
    ("name", "field"),
    [
        ("missing_scope.json", "scope"),
        ("missing_trace.json", "otel_trace_id"),
        ("missing_reversal.json", "reversal"),
    ],
)
def test_missing_required_field_fails_naming_field(name, field):
    verdict = validate_receipt(load(name))
    assert verdict.valid is False
    assert verdict.success is False
    assert field in verdict.missing_fields
    assert any(field in e for e in verdict.errors)


def test_malformed_trace_fails():
    verdict = validate_receipt(load("malformed_trace.json"))
    assert verdict.valid is False
    assert verdict.success is False
    assert any("otel_trace_id" in e for e in verdict.errors)


def test_unknown_decision_fails():
    verdict = validate_receipt(load("unknown_decision.json"))
    assert verdict.valid is False
    assert verdict.success is False
    assert any("decision" in e for e in verdict.errors)


# ---- Matrix: EXECUTED_UNCHANGED (S5 false-success guard) ----

def test_executed_with_unchanged_post_state_fails():
    rec = load("executed_unchanged.json")
    verdict = validate_receipt(rec, prior_post_state=rec["post_state"])
    assert verdict.valid is False
    assert verdict.success is False
    assert any("unchanged" in e or "executed" in e for e in verdict.errors)


def test_action_taken_missing_post_state_fails():
    rec = dict(load("positive_action.json"))
    rec.pop("post_state")
    verdict = validate_receipt(rec)
    assert verdict.valid is False
    assert verdict.success is False
    assert any("post_state" in e for e in verdict.errors)


# ---- Matrix: REQUEST_SCOPE (request is a valid scope) ----

def test_request_scope_allowed():
    rec = dict(load("owner_override.json"))
    assert rec["scope"] == "request"
    verdict = validate_receipt(rec)
    assert verdict.valid is True
    assert verdict.success is True


# ---- Future compat: extra 9.37-style fields tolerated ----

def test_future_compat_fields_allowed():
    rec = load("future_compat.json")
    assert autopilot_receipt_schema_accepts(rec)
    verdict = validate_receipt(rec)
    assert verdict.valid is True
    assert verdict.success is True


def autopilot_receipt_schema_accepts(rec: dict) -> bool:
    model = AutopilotReceipt(**rec)
    return model.scope in SCOPE_VALUES and model.decision in DECISION_VALUES


# ---- Contract-level sanity of verdict object shape ----

def test_verdict_shape():
    verdict = validate_receipt({})
    assert isinstance(verdict, ReceiptVerdict)
    assert verdict.valid is False
    assert verdict.success is False
    assert set(verdict.missing_fields) == {"scope", "bank_id", "decision", "otel_trace_id", "reversal"}


def test_non_dict_receipt_fails_gracefully():
    verdict = validate_receipt("not-a-dict")  # type: ignore[arg-type]
    assert verdict.valid is False
    assert verdict.success is False

@pytest.mark.parametrize("patch", [
    {"reversal": 42},
    {"irreversible": "true"},
    {"irreversible": True, "reversal_reason": 42},
])
def test_invalid_reversal_field_types_never_count_as_executed(patch):
    receipt = load("positive_action.json")
    receipt.update(patch)
    verdict = validate_receipt(receipt)
    assert verdict.valid is False
    assert verdict.success is False


def test_schema_and_verdict_reject_string_boolean_with_valid_reason():
    receipt = load("positive_action.json")
    receipt.update({"irreversible": "true", "reversal_reason": "Cannot undo"})
    assert validate_receipt(receipt).valid is False
    with pytest.raises(ValueError):
        AutopilotReceipt.model_validate(receipt)


def test_schema_and_verdict_reject_malformed_optional_reversal_reason():
    receipt = load("positive_action.json")
    receipt["reversal_reason"] = 42
    assert validate_receipt(receipt).valid is False
    with pytest.raises(ValueError):
        AutopilotReceipt.model_validate(receipt)


# ---- Irreversible marker regression (QA rearm, ticket 9.47) ----

def test_irreversible_marker_without_reason_is_rejected():
    """Reversal equal to the literal 'irreversible' marker, with no non-empty
    reversal_reason, is invalid and never counts as executed success."""
    rec = load("positive_action.json")
    rec["reversal"] = "irreversible"
    rec.pop("irreversible", None)
    rec.pop("reversal_reason", None)
    verdict = validate_receipt(rec)
    assert verdict.valid is False
    assert verdict.success is False
    assert any("reversal" in e for e in verdict.errors)


def test_irreversible_marker_with_explicit_reason_passes():
    """An irreversible marker with an explicit, non-empty reason is a valid
    executed receipt (an appropriately explained irreversible action passes)."""
    rec = load("positive_action.json")
    rec["reversal"] = "irreversible"
    rec["reversal_reason"] = "credential rotation: cannot be rolled back"
    verdict = validate_receipt(rec)
    assert verdict.valid is True
    assert verdict.success is True


def test_schema_rejects_irreversible_marker_without_reason():
    """AutopilotReceipt mirrors the same irreversible-marker rule at schema level."""
    rec = load("positive_action.json")
    rec["reversal"] = "irreversible"
    rec.pop("irreversible", None)
    rec.pop("reversal_reason", None)
    with pytest.raises(ValueError):
        AutopilotReceipt.model_validate(rec)


@pytest.mark.parametrize("trace", ["a" * 32 + "\n", "a" * 31 + "\n", "a" * 32 + " "])
def test_trace_schema_and_verdict_reject_non_exact_hex(trace):
    rec = dict(load("positive_action.json"), otel_trace_id=trace)
    assert not validate_receipt(rec).valid
    with pytest.raises(ValueError):
        AutopilotReceipt.model_validate(rec)
