---
tracker_id: ""
id: 6
type: epic
title: "P0/P1 closure"
parent: initiative-hindsight-trust
covers: [R8]
sources: []
companions: []
after: [epic-manager-scope, epic-identity-binding, epic-durability-recovery, epic-e2e-acceptance, epic-ops-observability]
refined: true
hitl: false
risk: medium
---

# P0/P1 closure

## Description

Every P0/P1 card is either closed by independent acceptance or carries an explicit owner gate with its reason; the P0 DoD checklist shows no open row without evidence.

## Outcome

For the Hermes memory owner: no open P0/P1 is hidden, and each remaining one is named with its owner gate.

## Done when

- [ ] Every P0/P1 card is closed by independent acceptance, or carries an explicit owner gate with its reason.
- [ ] The P0 DoD checklist shows no open row without evidence.

## Boundaries

- Does not implement fixes: implementation stays in the sibling epics. Closure is bookkeeping plus independent acceptance, never self-report.
- Must not change: run history or accepted evidence of completed runs.

## References

- parent — _bmad-output/initiative-hindsight-trust/initiative-hindsight-trust.md, Requirements R8
- checklist — .opencode/teamwork/20261217-135145-f28f/artifacts/p0-dod-checklist.md; artifacts/p0-rollout-plan.md
- evidence — .opencode/teamwork/20261217-135145-f28f/final.md

## Requirements

- R1 (parent R8): every P0/P1 card is closed by independent acceptance or carries an explicit owner gate with its reason and the named unblock condition.
- R2 (parent R8): the P0 DoD checklist shows no open row without evidence (a link to the verify artifact or the owner-gate record).

## Notes

- Decision 2026-12-24: closure is bookkeeping + independent acceptance, never self-report. Tracer = story 1 (build the checklist from Kanban + final-audit). DRAFT, awaiting approval.

