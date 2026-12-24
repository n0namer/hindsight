---
id: 29
type: story
title: "Tag-mode conformance: an empty tag list never means all under any_strict"
parent: epic-km-orchestrator
covers: [R2]
after: [4]
hitl: false
risk: high
---

# Tag-mode conformance: an empty tag list never means all under any_strict

## Description

Pins the strict tag-mode semantics with one conformance table: any_strict/all_strict exclude untagged facts, an empty or null tag list under a strict mode must NOT silently drop the filter and return every fact (fail-open edge), and exact is the documented mode for global-only reads. Untagged/legacy facts stay visible only where the ADR says so (unfiltered or explicitly global), never through an empty strict filter. Extends story 4.

## Requirements

Verify: A fixture bank with A-tagged, B-tagged and untagged facts: tags:[] and tags:null under any_strict return no B fact and never the full bank; exact returns only the global/untagged set; every row of the any_strict/all_strict/exact conformance table is recorded PASS/FAIL.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
