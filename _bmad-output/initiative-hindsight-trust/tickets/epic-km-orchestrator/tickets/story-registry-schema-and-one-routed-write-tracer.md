---
id: 1
type: story
title: "Registry schema and one routed write (tracer)"
parent: epic-km-orchestrator
covers: [R1, R4]
after: []
hitl: true
risk: high
---

# Registry schema and one routed write (tracer)

## Description

Defines the registry record (bank name, trust domain, status, allowed identities), loads it at request time, and routes one owner ingest through it end to end: caller identity -> registry lookup -> bank hermes with project:<slug> -> write -> receipt naming bank and tag. Proves the thinnest path through every layer this epic touches; the owner seeds the first registry record and supplies the QA caller key (starter).

## Requirements

Verify: An owner ingest with a project slug lands in hermes tagged project:<slug> and the receipt names the derived bank and tag; a lookup for an identity absent from the registry returns no bank (refused, not hermes).

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
