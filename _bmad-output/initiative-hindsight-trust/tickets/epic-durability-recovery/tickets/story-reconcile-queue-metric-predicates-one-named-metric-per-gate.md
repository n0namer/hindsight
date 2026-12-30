---
id: 6
type: story
title: "Reconcile queue metric predicates: one named metric per gate"
parent: epic-durability-recovery
covers: [R4]
after: []
hitl: false
risk: medium
---

# Reconcile queue metric predicates: one named metric per gate

## Description

pending_operations, pending_consolidation and eligible source memories are different predicates (metric conflict #1065 in the recon). Define each in one place with its query, cache age and scope, and make every gate name the single metric it reads.

## Requirements

Verify: A document lists each metric with its exact predicate and snapshot scope; no gate combines two of them; a check run against a timestamped snapshot reproduces the recorded numbers.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/epic-durability-recovery.md
