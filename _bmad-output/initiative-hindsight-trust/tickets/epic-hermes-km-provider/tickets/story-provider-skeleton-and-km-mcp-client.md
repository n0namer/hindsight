---
id: 1
type: story
title: "Provider skeleton and KM MCP client"
parent: epic-hermes-km-provider
covers: [R1]
after: []
hitl: true
risk: high
---

# Provider skeleton and KM MCP client

## Description

Registers a third-party Hermes memory provider named km (memory.provider=km), loads its config (KM endpoint + token from env), opens the KM MCP session and performs one knowledge_search; logs a redacted receipt. Proves the plugin is discoverable and the MCP client works from inside Hermes.

## Requirements

Verify: In a Hermes session with memory.provider=km, one knowledge_search returns bank facts and the log shows the provider name and no token.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-hermes-km-provider/epic-hermes-km-provider.md
