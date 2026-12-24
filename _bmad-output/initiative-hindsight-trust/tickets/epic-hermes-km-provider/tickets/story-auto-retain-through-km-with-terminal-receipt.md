---
id: 4
type: story
title: "Auto-retain through KM with terminal receipt"
parent: epic-hermes-km-provider
covers: [R2]
after: [1]
hitl: false
risk: high
---

# Auto-retain through KM with terminal receipt

## Description

auto_retain sends the turn to knowledge_ingest with a stable source id and project tag, accepts only a terminal receipt plus readback, and never calls native Hindsight retain in parallel (the native path is disabled or suppressed inside the plugin).

## Requirements

Verify: One turn produces exactly one KM operation with terminal status and a readback hit; Hindsight operations count does not increase for that turn.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-hermes-km-provider/epic-hermes-km-provider.md
