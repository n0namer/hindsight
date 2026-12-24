---
id: 33
type: story
title: "Owner-config project->bank resolution with audit"
parent: epic-km-orchestrator
covers: [R2, R4]
after: [4]
hitl: false
risk: medium
---

# Owner-config project->bank resolution with audit

## Description

Adds an owner-only, audited registry/config field mapping a project slug to a preferred bank (project P -> bank X). Routing consults the mapping so an owner write for project P lands in bank X, and every change emits an audit line with actor, project, old bank and new bank. No caller other than the owner can set or alter the mapping, and the mapping is declarative - never inferred from content. This is the identity-free slice of project->bank resolution; per-caller and guest mappings stay owner-gated on epic-identity-binding.

## Requirements

Verify: config maps project P to bank X, a write routes there, audit line emitted, a guest cannot set it; registry readback matches the config

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
