---
id: 42
type: story
title: "Memory/data rollback drill with measured RTO/RPO"
parent: epic-km-orchestrator
covers: [R8, R10]
after: [19, 36, 38]
hitl: false
risk: high
---

# Memory/data rollback drill with measured RTO/RPO

## Description

Extends stories 19, 36 and 38: proves a memory/data change is reversible and measures recovery objectives instead of assuming them. The deploy rollback drill is already done (Kanban t_32bfb30d: compose restore, DB dump, image retention, health 200) - this story does not repeat it: it restores from the verified export/snapshot, records measured RTO (time to healthy readback) and the stated RPO with the actual data-loss window, and checks the memory semantics - an invalidated fact is excluded from recall but kept for audit, and a bank or session switch bumps the generation fence so no pre-switch answer is served.

## Requirements

Verify: A drill restores from the snapshot/export and records measured RTO plus the stated RPO and data-loss window; readback matches the pre-drill hashes; an invalidated fact is absent from recall but present in audit; after the switch no pre-switch cached answer is served.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
