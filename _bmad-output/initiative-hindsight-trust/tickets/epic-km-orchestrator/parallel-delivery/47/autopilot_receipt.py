"""Autopilot audit receipt validator and post-state outcome contract.

Isolated, pure-Python validator for the autopilot/override audit-receipt
contract (stories 9.18/9.26). No DB, no network, no LLM, no registry writes.

Decision tokens: action_taken, refusal, rejected, held_for_owner.
executed/action_taken is valid ONLY when an authoritative post_state is present
and differs from a supplied prior post_state. rejected/held_for_owner never
count as success.
"""

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SCOPE_VALUES: tuple[str, ...] = ("request", "project")
DECISION_VALUES: tuple[str, ...] = ("action_taken", "refusal", "rejected", "held_for_owner")
TRACE_ID_PATTERN = re.compile(r"^[0-9a-f]{32}$")


class AutopilotReceipt(BaseModel):
    """Schema-level receipt model. Extra fields (future 9.37 additions) allowed."""

    model_config = ConfigDict(extra="allow")

    scope: Literal["request", "project"] = Field(..., description="Scope of the autopilot action.")
    bank_id: str = Field(..., min_length=1, description="Target bank identifier.")
    decision: Literal["action_taken", "refusal", "rejected", "held_for_owner"] = Field(
        ..., description="Outcome decision for the action."
    )
    otel_trace_id: str = Field(..., min_length=32, max_length=32, description="32-char lowercase hex trace id.")
    reversal: str = Field(..., min_length=1, description="Reversal/dispense record; non-empty.")
    post_state: dict[str, Any] = Field(default_factory=dict, description="Authoritative post-state snapshot.")
    irreversible: bool = Field(default=False, strict=True, description="Marks the reversal as irreversible.")
    reversal_reason: str | None = Field(default=None, description="Required when irreversible is True.")

    @field_validator("otel_trace_id")
    @classmethod
    def _trace_must_be_hex32(cls, value: str) -> str:
        if not TRACE_ID_PATTERN.fullmatch(value):
            raise ValueError("otel_trace_id must be exactly 32 lowercase hex characters")
        return value

    @field_validator("reversal")
    @classmethod
    def _reversal_non_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("reversal must be a non-empty string")
        return value

    @field_validator("bank_id")
    @classmethod
    def _bank_id_non_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("bank_id must be non-empty")
        return value

    @model_validator(mode="after")
    def _contract_boundary_rules(self) -> AutopilotReceipt:
        if self.decision == "action_taken" and not self.post_state:
            raise ValueError("action_taken requires a non-empty authoritative post_state")
        if self.reversal.strip().lower() == "irreversible" and not (self.reversal_reason or "").strip():
            raise ValueError("irreversible marker requires a non-empty reversal_reason")
        if self.irreversible and not (self.reversal_reason or "").strip():
            raise ValueError("irreversible requires a non-empty reversal_reason")
        return self


class ReceiptVerdict(BaseModel):
    valid: bool
    success: bool
    errors: list[str] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)


def validate_receipt(
    data: dict[str, Any],
    *,
    prior_post_state: dict[str, Any] | None = None,
) -> ReceiptVerdict:
    """Validate an autopilot audit receipt against the post-state outcome contract."""
    missing: list[str] = []
    errors: list[str] = []

    if not isinstance(data, dict):
        return ReceiptVerdict(valid=False, success=False, errors=["receipt must be an object"], missing_fields=[])

    # Required fields per contract.
    required = ("scope", "bank_id", "decision", "otel_trace_id", "reversal")
    for field in required:
        if field not in data or data[field] is None:
            missing.append(field)
        elif isinstance(data[field], str) and not data[field].strip():
            missing.append(field)

    errors.extend(f"missing required field: {field}" for field in missing)

    # Field-level validation on whatever is present.
    if "scope" in data and data["scope"] not in SCOPE_VALUES:
        errors.append(f"invalid scope: {data['scope']!r} (expected one of {SCOPE_VALUES})")
    if "bank_id" in data and (not isinstance(data["bank_id"], str) or not data["bank_id"].strip()):
        errors.append("bank_id must be a non-empty string")
    if "decision" in data and data["decision"] not in DECISION_VALUES:
        errors.append(f"invalid decision: {data['decision']!r} (expected one of {DECISION_VALUES})")
    if "otel_trace_id" in data:
        trace = data["otel_trace_id"]
        if not isinstance(trace, str) or not TRACE_ID_PATTERN.fullmatch(trace):
            errors.append("otel_trace_id must be exactly 32 lowercase hex characters")
    if "reversal" in data:
        if not isinstance(data["reversal"], str):
            errors.append("reversal must be a string")
        elif not data["reversal"].strip():
            errors.append("reversal must be a non-empty string")
        elif data["reversal"].strip().lower() == "irreversible":
            r_reason = data.get("reversal_reason")
            if not isinstance(r_reason, str) or not r_reason.strip():
                errors.append("irreversible marker requires a non-empty reversal_reason")
    if "reversal_reason" in data and data["reversal_reason"] is not None and not isinstance(data["reversal_reason"], str):
        errors.append("reversal_reason must be a string or null")
    if "irreversible" in data:
        if not isinstance(data["irreversible"], bool):
            errors.append("irreversible must be a boolean")
        elif data["irreversible"] is True:
            r_reason = data.get("reversal_reason")
            if not isinstance(r_reason, str) or not r_reason.strip():
                errors.append("irreversible reversal requires a non-empty reversal_reason")

    # Post-state rule for action_taken.
    if "decision" in data and data["decision"] == "action_taken":
        post_state = data.get("post_state")
        if not isinstance(post_state, dict) or not post_state:
            errors.append("action_taken requires an authoritative non-empty post_state")
        elif prior_post_state is not None and post_state == prior_post_state:
            errors.append("executed-with-unchanged-post-state: post_state identical to prior snapshot")

    valid = not missing and not errors
    success = bool(valid and data.get("decision") == "action_taken")

    return ReceiptVerdict(valid=valid, success=success, errors=errors, missing_fields=missing)
