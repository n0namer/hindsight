---
id: 43
type: story
title: "Temporal-window QA checks: relative dates and bi-temporal anchoring"
parent: epic-km-orchestrator
covers: [R2, R10]
after: [37]
hitl: false
risk: medium
---

# Temporal-window QA checks: relative dates and bi-temporal anchoring

## Description

Extends stories 12 and 37: QA checks that retrieval honours time, not only text - a relative date (last week, yesterday) resolves against the request query_timestamp, not the wall clock; a fact outside the requested temporal window is excluded; occurred_at (event time) and observed_at (ingestion time) are never swapped; boundary cases (DST change, year boundary) stay correct; and with out-of-order arrival (an older-dated message after a newer one) current retrieval still returns the newer valid fact while a historical read returns the older one. Each case is recorded PASS/FAIL in the acceptance receipt.

## Requirements

Verify: A fixture set with relative dates, a DST boundary, a year boundary and an out-of-order arrival: window filtering returns only facts inside the window, relative dates resolve against query_timestamp, arrival order never decides which fact is current, and every case is recorded PASS/FAIL.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
