---
id: 15
type: story
title: "Archive is a KM registry state, not a Hindsight bank state"
parent: epic-km-orchestrator
covers: [R8]
after: [9]
hitl: false
risk: medium
---

# Archive is a KM registry state, not a Hindsight bank state

## Description

Extends story 9: archive is recorded only in the KM registry (inactive, read-only, writes refused, data retained); KM never calls a Hindsight archive switch because Hindsight banks have no archived state (active|deleted only) and delete is physical. The registry readback is the source of truth for archived banks: owner reads still work, every write is refused, and unarchive restores writes without touching Hindsight.

## Requirements

Verify: Archiving a bank changes only the KM registry record (the Hindsight bank list still shows it active) and a write is refused with the registry state in the receipt; unarchive restores writes with no Hindsight change.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
