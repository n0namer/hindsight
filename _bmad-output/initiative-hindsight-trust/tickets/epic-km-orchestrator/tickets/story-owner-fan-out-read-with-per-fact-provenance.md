---
id: 7
type: story
title: "Owner fan-out read with per-fact provenance"
parent: epic-km-orchestrator
covers: [R6]
after: [5]
hitl: false
risk: medium
---

# Owner fan-out read with per-fact provenance

## Description

Owner recall can explicitly span all allowed banks (hermes + shared-mem + owned guest banks when allowed), keeping per-fact source provenance; a guest is single-bank and its fan-out is denied. Uses read-only recall_additional_banks, never a cross-bank reflect.

## Requirements

Verify: Owner recall over two banks returns facts each tagged with their source bank; the same fan-out as guest is denied; no cross-bank reflect call is made.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
