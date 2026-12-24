---
id: 6
type: story
title: "Guest trust-domain bank creation"
parent: epic-km-orchestrator
covers: [R5]
after: [5]
hitl: false
risk: high
---

# Guest trust-domain bank creation

## Description

An owner-confirmed registry entry for a guest trust domain creates guest-<domain-slug> (lowercase, server-assigned, immutable, no caller input) on the first approved write; an ordinary new project creates only a project tag.

## Requirements

Verify: The first approved write for a registered guest domain creates exactly guest-<slug> and the guest reads it back; a new ordinary project creates no bank and only a project:<slug> tag.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
