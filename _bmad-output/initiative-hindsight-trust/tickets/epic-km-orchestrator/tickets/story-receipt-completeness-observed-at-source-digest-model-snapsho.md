---
id: 37
type: story
title: "Receipt completeness: observed_at, source digest, model snapshot, memory state"
parent: epic-km-orchestrator
covers: [R7]
after: [13, 18]
hitl: false
risk: medium
---

# Receipt completeness: observed_at, source digest, model snapshot, memory state

## Description

Extends stories 13 and 18: every write receipt carries the bi-temporal pair (occurred_at from the caller, observed_at/ingested_at server-side with observed_at >= occurred_at), the SHA-256 digest of the source document, the LLM snapshot (provider, model, version, prompt hash) behind any decision, and the resulting memory state (active|superseded|invalidated). A receipt missing any field is schema-invalid, names the missing fields and is never counted as success.

## Requirements

Verify: A routed write produces a receipt with observed_at >= occurred_at, the source SHA-256, the model provider/model/version snapshot and the post-state; a fixture receipt with any one field stripped fails schema validation and is reported incomplete instead of success.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
