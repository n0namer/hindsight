---
id: 39
type: story
title: "Exact-query cache key: tags and occurred_at, not TTL alone"
parent: epic-km-orchestrator
covers: [R9]
after: [19]
hitl: false
risk: medium
---

# Exact-query cache key: tags and occurred_at, not TTL alone

## Description

Extends story 19: a cached recall is keyed by the full query identity - normalized query text, bank_id, tags and occurred_at window - so two calls with the same text but different tags or time window never share an entry. TTL is only an expiry bound, never the identity; a prefetch that exceeds the bounded join timeout returns empty memory and is not stored as a hit, and a stale or foreign key is a miss, never a hit.

## Requirements

Verify: Same query text with different tags (and with a different occurred_at) produces two distinct cache entries and the second is a miss; an expired or timing-out prefetch returns empty memory and is not served as a hit.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
