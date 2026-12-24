---
id: 8
type: story
title: "Autopilot override with audit receipt"
parent: epic-km-orchestrator
covers: [R7]
after: [3, 4]
hitl: false
risk: high
---

# Autopilot override with audit receipt

## Description

Default behavior is autopilot: KM takes the optimal action using best practices without asking, bounded by the registry/policy. An explicit owner instruction overrides autopilot for that request only and is audited; every autopilot action is reversible or audited and reported in a receipt; destructive actions stay owner-gated.

## Requirements

Verify: An owner override is recorded in the audit trail with its request scope and does not change later requests; an autopilot attempt to create an unregistered bank or delete a bank is refused pending owner approval; each autopilot action has a receipt.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
