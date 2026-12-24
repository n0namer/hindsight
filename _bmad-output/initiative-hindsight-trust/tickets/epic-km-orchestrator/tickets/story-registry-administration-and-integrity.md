---
id: 2
type: story
title: "Registry administration and integrity"
parent: epic-km-orchestrator
covers: [R4]
after: [1]
hitl: false
risk: medium
---

# Registry administration and integrity

## Description

Owner-only administration of registry records: duplicate bank names and slugs are rejected, a rename requires owner approval and writes a migration record, and a deleted bank leaves a tombstone; every change is read back from the registry.

## Requirements

Verify: A duplicate record is refused; an approved rename produces one migration record and a tombstone for the old name; a rename without approval is refused; registry readback matches each change.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
