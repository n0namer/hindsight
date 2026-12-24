---
id: 16
type: story
title: "KM-level conflict detection without Hindsight invalidation"
parent: epic-km-orchestrator
covers: [R9]
after: [10]
hitl: false
risk: medium
---

# KM-level conflict detection without Hindsight invalidation

## Description

Extends story 10: conflicts are detected and held at KM before routing (content/tag vs identity/registry, multi-project, contradictory facts); KM must not depend on Hindsight memory invalidation because PATCH /memories/{id} is known broken on cloud (#3248). A held conflict creates a review item naming the conflicting signals and routes nothing until the owner decides.

## Requirements

Verify: A conflicting write is held with a review item naming both signals and no fact reaches any bank; the call log shows zero PATCH /memories/{id} invalidate calls.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
