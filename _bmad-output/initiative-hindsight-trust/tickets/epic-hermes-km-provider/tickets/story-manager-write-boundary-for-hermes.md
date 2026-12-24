---
id: 6
type: story
title: "Manager write boundary for Hermes"
parent: epic-hermes-km-provider
covers: [R7]
after: [epic-identity-binding]
hitl: false
risk: high
---

# Manager write boundary for Hermes

## Description

Removes the read-only boundary for Hermes in the Manager (ingest + preview allowed under the same policy gates as ChatGPT), with unit tests, a compose backup and an independent verifier.

## Requirements

Verify: Hermes MCP tools/list includes knowledge_ingest and knowledge_preview; a guest key still cannot ingest a foreign bank (negative test).

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-hermes-km-provider/epic-hermes-km-provider.md
