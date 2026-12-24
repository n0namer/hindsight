---
id: 4
type: story
title: "Project tag routing and unscoped marker"
parent: epic-km-orchestrator
covers: [R2]
after: [3]
hitl: false
risk: high
---

# Project tag routing and unscoped marker

## Description

Owner project writes carry project:<slug> in hermes; a missing or unknown project is written project:unscoped (or the advisor asks/refuses), never silently global, and a new project slug never creates a bank. Project-scoped recall stays strict in both directions.

## Requirements

Verify: A-scoped recall returns only A facts (zero B and untagged) and the reverse holds; a write with no project carries project:unscoped; a new project slug leaves the bank list unchanged.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
