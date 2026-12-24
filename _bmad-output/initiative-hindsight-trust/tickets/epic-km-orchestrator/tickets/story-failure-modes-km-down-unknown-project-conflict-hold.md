---
id: 10
type: story
title: "Failure modes: KM down, unknown project, conflict hold"
parent: epic-km-orchestrator
covers: [R9]
after: [3, 4, 5]
hitl: false
risk: high
---

# Failure modes: KM down, unknown project, conflict hold

## Description

Fails closed: with KM down the caller gets a retry-safe receipt or a refusal and never a fallback to hermes; an unknown project never goes global; conflicting signals (content/tag vs identity/registry or multi-project) are resolved by identity+registry and held for owner review instead of auto-routed; an unknown caller is 401/403.

## Requirements

Verify: With KM stopped no write reaches hermes and the caller gets a retry-safe receipt or refusal; a multi-project/conflicting write is held for review, not routed; an unknown caller gets 401/403.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
