---
id: 14
type: story
title: "Fan-out allowlist: recall_additional_banks only, additional_banks forbidden"
parent: epic-km-orchestrator
covers: [R6]
after: [7]
hitl: false
risk: medium
---

# Fan-out allowlist: recall_additional_banks only, additional_banks forbidden

## Description

Extends story 7: fan-out is restricted to the read-only recall_additional_banks path; any use of the writable additional_banks field - which every bank accepts from any caller - is rejected at KM for every role, owner and autopilot included, and OQ2 (real token/permission name) stays open until confirmed. A request that sets additional_banks changes nothing in any bank.

## Requirements

Verify: A request setting additional_banks is refused and a before/after bank listing shows no write; the same fan-out through recall_additional_banks still returns the expected facts.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
