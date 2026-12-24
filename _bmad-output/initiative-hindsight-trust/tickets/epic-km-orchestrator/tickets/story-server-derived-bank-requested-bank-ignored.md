---
id: 3
type: story
title: "Server-derived bank; requested bank ignored"
parent: epic-km-orchestrator
covers: [R1]
after: [1]
hitl: false
risk: high
---

# Server-derived bank; requested bank ignored

## Description

Removes caller bank choice: any requested bank name is ignored or rejected and the destination comes from caller identity plus the registry; a call naming a foreign or nonexistent bank changes nothing and creates nothing.

## Requirements

Verify: Calls naming a foreign bank and a nonexistent bank are routed to the caller's registered bank or refused; the bank list is unchanged afterwards (no bank created) and the receipt shows the server-derived bank. Regression in the same run: the 10 deployed feature markers still grep > 0, and legitimate bank-named paths still work - shared-mem recall returns its records, operator probe identity reads without error, guest per-bank MCP endpoint resolves its own bank.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
