---
id: 5
type: story
title: "Identity admission and role bank sets"
parent: epic-km-orchestrator
covers: [R3]
after: [1]
hitl: false
risk: high
---

# Identity admission and role bank sets

## Description

Admits only known callers: an unknown or missing key is 401/403 and never hermes; owner, operator and guest resolve server-side to their bank sets (owner all owned banks with unfiltered read, operator read-only probe, guest own guest-* bank via per-bank MCP with no KM admission); the KM upstream Hindsight credential stays owner-only. Consumes the per-caller identity binding from epic-identity-binding.

## Requirements

Verify: Negative matrix passes: no key 401, bogus key 401, guest to a foreign bank 403/404, guest to KM refused; owner and operator each see their allowed bank set and a guest sees only its own bank.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
