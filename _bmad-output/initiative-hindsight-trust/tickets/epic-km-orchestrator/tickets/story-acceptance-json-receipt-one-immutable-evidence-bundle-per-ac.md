---
id: 40
type: story
title: "Acceptance JSON receipt: one immutable evidence bundle per acceptance run"
parent: epic-km-orchestrator
covers: [R10]
after: [12, 18, 37]
hitl: false
risk: medium
---

# Acceptance JSON receipt: one immutable evidence bundle per acceptance run

## Description

Extends stories 12, 18 and 37: every acceptance run writes ONE immutable JSON receipt - receipt_id, otel trace id, environment, per-item readback hashes, temporal context (query_timestamp and the occurred_at window), the metric snapshot from story 41 and the rollback proof from story 42 - together with the exact commands and queries and their SHA-256 so an independent verifier can replay it. A receipt missing any field is schema-invalid, names the missing fields and is never counted as acceptance; a self-reported pass without a receipt is not acceptance.

## Requirements

Verify: A full acceptance run produces one JSON receipt with receipt_id, trace id, env, readback hashes, temporal context, the metric snapshot and the rollback proof; a fixture receipt with any one field stripped fails schema validation and is reported incomplete instead of accepted; replaying the receipt reproduces the same hashes.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
