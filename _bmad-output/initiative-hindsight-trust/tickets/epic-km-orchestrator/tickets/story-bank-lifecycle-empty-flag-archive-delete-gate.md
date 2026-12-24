---
id: 9
type: story
title: "Bank lifecycle: empty flag, archive, delete gate"
parent: epic-km-orchestrator
covers: [R8]
after: [2]
hitl: false
risk: high
---

# Bank lifecycle: empty flag, archive, delete gate

## Description

A registered bank with zero documents is flagged in inventory for owner review and never auto-deleted; archive marks it inactive (read-only, writes refused, data retained); delete is owner-only with explicit approval, a verified backup/export and a registry tombstone; a guest bank archives when its trust domain ends.

## Requirements

Verify: An empty bank appears flagged in inventory and still exists; an archived bank refuses a new write and keeps its data; a delete without a verified backup is refused; an approved delete leaves a tombstone.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
