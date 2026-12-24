---
id: 17
type: story
title: "Disable and audit client local-cache fallback on KM outage"
parent: epic-km-orchestrator
covers: [R9]
after: [10]
hitl: false
risk: medium
---

# Disable and audit client local-cache fallback on KM outage

## Description

Extends story 10: when KM is down (readiness 503) clients must not silently fall back to a local bank cache, which contradicts fail-closed. The call returns a retry-safe refusal instead, and any attempted cache read is audited with cache age and source; only an explicit owner override may read a cache, and the receipt marks the data stale.

## Requirements

Verify: With KM stopped and a warm local cache present, a call returns the retry-safe refusal plus a cache-fallback audit record and no cached fact is returned as fresh.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
