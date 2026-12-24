---
id: 36
type: story
title: "Correction is a recorded invalidation transition, not a per-fact delete"
parent: epic-km-orchestrator
covers: [R7]
after: [16, 18]
hitl: false
risk: medium
---

# Correction is a recorded invalidation transition, not a per-fact delete

## Description

Extends stories 16 and 18: Hindsight exposes no per-fact delete, so a correction never issues a DELETE /memories call - it supersedes or invalidates the old fact and the receipt records the transition (fact id, from_state active, to_state superseded|invalidated, reason, reversal = re-validate). The authoritative post-state is re-read before the receipt is marked executed, and the old fact stays physically present but is excluded from reads by the KM supersede map.

## Requirements

Verify: Correcting one fact yields a receipt with the old fact id, from_state=active, to_state=superseded (or invalidated) and a reversal; the call log shows zero DELETE /memories calls and the post-state re-read matches the receipt.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
