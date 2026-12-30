---
title: Local Hermes KM provider skeleton and MCP client contract
ticket: 13
status: in-progress
baseline_revision: 1fefaedf4ff3b81815595c1dd6f4d394ed59441b
route: oneshot
review: none
---

## Intent

8.1 was correctly parked by native HITL. Implement only its independently executable local plugin configuration and read-only MCP client boundary; preserve actual plugin discovery/owner-approved isolated profile setup in 8.1. No production installer or credential use. This is a new bounded contribution to original 8.1, not a bypass of its acceptance gate.

## Tasks & Acceptance Criteria

- Inspect exact installed Hermes plugin provider API/version from local source and hermes-agent skill. Implement minimal provider named km with explicit endpoint and token-from-env, one read-only knowledge_search call and redacted receipt. Keep the candidate code under parallel-delivery/13, no edits to default or production Hermes.
- Deterministic isolated fixtures: valid config, missing token/endpoint fails closed without network or fallback, valid mock read-only response, no knowledge_ingest/write surface, no raw auth logged, invalid response rejects with structured error. Record actual test commands/result and exact source/version. Do not claim real Hermes provider discovery; 8.1 consumes this candidate and performs actual owner-approved profile discovery/search.
- Scope 15 min local unit, no shared DB/banks/7.9/VPS/new credentials, no subagents/push/merge. Commit only scoped candidate and evidence, report built after actual tests; if installed API unavailable report precise version/access blocker.

## Implementation Notes

No implementation yet. Original 8.1 native run 20261231-002455-2055 paused on HITL and remains parked with its owner; no concurrent worker for that ticket.

## Plan Change Log

- 2026-12-31: PO decomposed owner-independent local skeleton/client from owner-gated actual integration.

## Review Triage Log

- Independent QA pending.

- Existing isolated FCM owner: ticket-8-1, run 20261231-003016-bdfa, 8.13-dev-1 session-start verified. Do not start a duplicate from the root tree. Original 8.1 HITL remains parked.
