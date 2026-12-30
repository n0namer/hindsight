---
tracker_id: ""
id: 5
type: epic
title: "Operations, observability and backup"
parent: initiative-hindsight-trust
covers: [R7]
sources: []
companions: []
after: []
refined: true
hitl: false
risk: high
---

# Operations, observability and backup

## Description

Queues are visible in /metrics, memory usage is capped with a documented rollback, backups and rollback are rehearsed, and the runbook holds the exact commands for deploy, rollback and incident recovery.

## Outcome

For the Hermes memory owner: the service can be watched, backed up, rolled back and recovered by a runbook, not by memory.

## Requirements

- R1 (parent R7): queue depth is visible in /metrics - one gauge per queue, read back from the deployed service, never only from a code review. Evidence: queue-observability-readback.md (8/8 recorded).
- R2 (parent R7): memory usage is capped in the running containers with a documented rollback - the cap is applied and read back from the container config (the dossier recorded HostConfig.Memory=0, so a plan alone does not close this). Evidence: memory-cap-plan.md.
- R3 (parent R7): compose backups exist for every service this project touches and a rollback is rehearsed to a recorded result, not just planned. Evidence: rollback-drill-plan.md (plan 5/5).
- R4 (parent R7): the runbook holds the exact commands for deploy, rollback and incident recovery, each one verified at least once by running it.

## Done when

- [ ] Queues are visible in /metrics (queue gauge deployed and read back, 8/8).
- [ ] Memory usage is capped, with a documented rollback.
- [ ] Compose backups exist and a rollback is rehearsed (plan 5/5).
- [ ] The runbook holds exact commands for deploy, rollback and incident recovery.

## Boundaries

- Compose pin content and Manager strictness belong to epic-manager-scope; the E2E proof belongs to epic-e2e-acceptance.
- Must not change: service configuration without a captured backup and a rollback path.

## References

- parent — _bmad-output/initiative-hindsight-trust/initiative-hindsight-trust.md, Requirements R7
- evidence — .opencode/teamwork/20261217-135145-f28f/artifacts/queue-observability-readback.md; artifacts/rollback-drill-plan.md; artifacts/memory-cap-plan.md

## Notes

- Decision 2026-12-24: tracer bullet is entry 1 (queue gauges read back from the deployed service), because the /metrics readback is the cheapest proof that the observability path works end to end; the memory cap follows independently. Refined and sliced by the Sentinel on the owner's go; stories drafted, awaiting approval.

- Decision 2026-12-30 (owner-directed parallel delivery): separate independent local/read-only work from production and shared-fixture acceptance. Keep original identifiers, all acceptance criteria, owner gates and active workers. Every lane uses its own worktree and fixture; final integration remains a barrier. 5.3 pre-change backup capture can run while 5.2 is parked; 5.4 actual rollback rehearsal consumes backup and owner authorization.
