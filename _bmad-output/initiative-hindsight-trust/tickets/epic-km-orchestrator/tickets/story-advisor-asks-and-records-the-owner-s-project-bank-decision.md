---
id: 34
type: story
title: "Advisor asks and records the owner's project->bank decision"
parent: epic-km-orchestrator
covers: [R2]
after: [33]
hitl: false
risk: low
---

# Advisor asks and records the owner's project->bank decision

## Description

When a write names a project with no project->bank mapping, the advisor asks the owner exactly one question naming the project and the candidate banks, and saves the answer to the owner registry from story 33. The next call for that project uses the saved mapping without asking again. An unanswered or declined question leaves the write on the default hermes bank with project:<slug> (or project:unscoped) - never a silent global write and never a new bank.

## Requirements

Verify: unknown mapping -> exactly one question, the answer is saved to the owner registry, the next call uses it

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
