---
id: 13
type: story
title: "Pin the per-fact provenance envelope"
parent: epic-km-orchestrator
covers: [R6]
after: [7]
hitl: false
risk: medium
---

# Pin the per-fact provenance envelope

## Description

Extends story 7: every fanned-out fact carries a fixed provenance envelope - bank_id, document_id (source.ref), occurred_at (occurred_start), fact_type and source_facts/proof_count - passed through KM unchanged so the owner can trace each fact to its physical bank and source document. A fact missing any envelope field is dropped from the fan-out result and reported, never returned bare.

## Requirements

Verify: A fan-out over two banks returns every fact with bank_id, document_id, occurred_at, fact_type and source_facts present; a fixture fact with a stripped envelope field is excluded and reported instead of returned.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
