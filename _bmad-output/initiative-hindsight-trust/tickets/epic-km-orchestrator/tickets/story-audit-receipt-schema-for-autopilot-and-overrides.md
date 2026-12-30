---
id: 18
type: story
title: "Audit receipt schema for autopilot and overrides"
parent: epic-km-orchestrator
covers: [R7]
after: [8, 47]
hitl: false
risk: medium
---

# Audit receipt schema for autopilot and overrides

## Description

Extends story 8: every autopilot action or owner override writes one structured receipt with scope (request or project), bank_id, decision (action taken or refusal), otel_trace_id linking to the Hindsight/LLM span, and reversal (how to undo it or why it is irreversible); rejected operations are recorded with decision rejected and never counted as success. The schema is fixed so receipts can be queried and replayed.

## Requirements

Verify: An autopilot action and an owner override each produce a receipt containing scope, bank_id, decision, otel_trace_id and reversal; a rejected operation appears with decision rejected and is not counted as success.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
