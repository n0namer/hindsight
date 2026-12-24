---
id: 22
type: story
title: "Document the registry field contract"
parent: epic-km-orchestrator
covers: [R4]
after: [20, 21]
hitl: false
risk: low
---

# Document the registry field contract

## Description

Document the exact knowledge_registry field contract per role (owner, guest, unknown caller) in the epic/tool doc: every returned field, its type, its source and which roles see it - including bankId, trustDomain, active and the redacted display id from story 21. The contract is the checklist for the implementation: no field ships without a contract line and no contract line describes a field the tool does not return.

## Requirements

Verify: The doc lists every field and its role visibility; the implemented tool response contains no field absent from the doc and the doc contains no field the tool never returns.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
