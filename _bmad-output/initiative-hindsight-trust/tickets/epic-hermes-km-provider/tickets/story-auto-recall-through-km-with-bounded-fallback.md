---
id: 3
type: story
title: "Auto-recall through KM with bounded fallback"
parent: epic-hermes-km-provider
covers: [R3]
after: [1, epic-identity-binding]
hitl: false
risk: medium
---

# Auto-recall through KM with bounded fallback

## Description

auto_recall resolves project scope from trusted context and calls knowledge_search; on empty/error it performs one bounded Hindsight fallback tagged km-fallback, never blocking the turn longer than the configured timeout.

## Requirements

Verify: Turn trace shows KM search first; with KM stopped the same turn completes with a km-fallback recall and the latency stays under the bound.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-hermes-km-provider/epic-hermes-km-provider.md
