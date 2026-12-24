---
id: 11
type: story
title: "Refactor sweep"
parent: epic-km-orchestrator
after: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
hitl: false
risk: low
---

# Refactor sweep

## Description

Cleanup only: dedupe routing helpers, remove dead config and ad-hoc bank defaults, align naming with the repo conventions. Scope set at start from plans and review findings this epic deferred; no behavior change.

## Requirements

Verify: Build and full suite are green with the same pre-existing failures only; no test assertion changed and the bank-routing scenarios still pass.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
