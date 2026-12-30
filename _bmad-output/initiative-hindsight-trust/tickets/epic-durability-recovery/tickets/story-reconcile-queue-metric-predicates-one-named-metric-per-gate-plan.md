---
title: "Reconcile queue metric predicates: one named metric per gate"
ticket: 6
status: done
---

## Independent acceptance

Existing committed metric contract `624777d028`, in `../metric-predicates/`, defines three distinct queries, cache ages and snapshot scopes. Independent positive check reproduced 2706 pending operations, 2685 pending consolidation and 1416 eligible source memories from the timestamped sample. Negative checks rejected both a gate combining metrics and a mismatched recorded count (exit 1 for each). Receipt `.bmad-loop/runs/20261230-114216-5cff/3.6-independent-readback.json`. This acceptance covers the offline metric contract and sample, as requested by 3.6.
