---
id: 41
type: story
title: "Observation window with baselines and abort thresholds"
parent: epic-km-orchestrator
covers: [R10]
after: [12, 40]
hitl: false
risk: medium
---

# Observation window with baselines and abort thresholds

## Description

Extends story 12: acceptance metrics are read over an explicit observation window (24-72h of real traffic) against recorded baselines, never from a single run - operation.duration p90/p95, operation.total with success=rejected, retain.documents.total with outcome=no_facts, consolidation.batch_failures with failure_class=fail_fast, llm.tokens input/output by scope and the http 5xx rate. The window has pre-declared abort thresholds (5xx above 0.1% or the consolidation token cap exceeded aborts the canary) and the baseline-vs-canary comparison goes into the acceptance receipt. A metric without its window and baseline is not evidence.

## Requirements

Verify: An acceptance report shows each metric with its window, baseline and canary value; a canary crossing the 5xx abort threshold is aborted with the reason recorded; a metric reported without a window or baseline is rejected as evidence.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
