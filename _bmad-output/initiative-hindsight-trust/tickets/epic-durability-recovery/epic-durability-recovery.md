---
tracker_id: ""
id: 3
type: epic
title: "Durable operations and truthful recovery"
parent: initiative-hindsight-trust
covers: [R5]
sources: []
companions: []
after: []
refined: true
hitl: false
risk: high
---

# Durable operations and truthful recovery

## Description

No operation is lost on a provider or embeddings outage; readiness degrades while liveness stays up; recovery reports count completed operations by fact, not by HTTP 200; the 37 stuck consolidation memories are dispositioned under owner approval.

## Outcome

For the Hermes memory owner: an outage delays memory work but never loses it, and recovery reports can be trusted.

## Requirements

- R1 (parent R5): an outage of the LLM provider or of embeddings delays memory work but loses none - operations stay in the durable queue and drain after recovery. Check: every submitted operation ends completed or explicitly failed with its receipt, and the queue returns to empty without manual replay. Evidence: fault-injection-dossier (I1/I2/I4: PARTIAL, PROVEN, CODE-REVIEW-ONLY - a controlled injection is still missing).
- R2 (parent R5): readiness degrades during the fault while liveness stays up. Check: `/health/ready` returns 503 naming the embeddings reason and `/health/live` stays 200 while embeddings are down, on the DEPLOYED image - the dossier records production `/health` as DB-only with the PR #6 markers absent, so the pilot result does not close this. Evidence: embeddings-fault-injection.md (pilot only).
- R3 (parent R5): recovery reports count completed operations by fact, never by HTTP 200 - a counter rises only for an operation whose terminal state is verified (retry_completed). Check: an operation that answered 200 but did not complete is not counted.
- R4 (parent R5): the counts a gate uses are reconciled first - pending_operations, pending_consolidation and eligible source memories are distinct predicates, and each check names the one metric it reads. Evidence: consolidation-backlog-recon (metric conflict #1065).
- R5 (parent R5): the 37 permanently failed consolidation memories are dispositioned (retried or deleted) only under explicit owner approval, and no active consolidation is cancelled while it is processing. Check: each disposition is recorded with the owner's approval and the failed count is 0 or explained. (Parked until owner approval.)

## Done when

- [ ] Fault injection (provider and embeddings outage) shows no lost operation, PROVEN.
- [ ] Readiness degrades during the fault while liveness stays up.
- [ ] Recovery reports count completed operations by fact (retry_completed), not by HTTP 200.
- [ ] The 37 stuck consolidation memories are dispositioned under owner approval.

## Boundaries

- Queue gauges and /metrics belong to epic-ops-observability; the retry or deletion of the 37 memories is parked until owner approval and is not done here.
- Must not change: bank content without owner approval.

## References

- parent — _bmad-output/initiative-hindsight-trust/initiative-hindsight-trust.md, Requirements R5
- evidence — .opencode/teamwork/20261217-135145-f28f/artifacts/fault-injection-dossier.md; artifacts/embeddings-fault-injection.md
- reconcile — .opencode/teamwork/20261217-135145-f28f/artifacts/consolidation-backlog-recon.md
- metric-predicates — tickets/epic-durability-recovery/metric-predicates/queue-metric-predicates.md (ticket 3.6: authoritative predicates + gate map); check_metric_predicates.py + samples/ reproduce the recorded #1065 numbers.

## Notes

- Decision 2026-12-24: tracer bullet is entry 1 (deploy the embeddings-aware readiness and prove its markers in production), because the dossier shows the PR #6 behavior absent from the deployed images - every other check in this epic depends on it. Refined and sliced by the Sentinel on the owner's go; stories drafted, awaiting approval.
- Decision 2026-12-28: insert 3.15 as the narrow local API query/passage prerequisite for paused 3.14 (run `20261228-181917-f2e5`). The partial receipt proves direct SDK vectors and isolated API liveness; it does not prove API embedding traffic. 3.15 and 3.13 can proceed independently after 3.11; 3.14 consumes 3.15 evidence, and 3.12 still joins 3.1/3.11/3.13/3.14. If the tracer is blocked or fails, the controller reassesses 3.14 while unrelated ready work continues. Preserve the existing blocked 3.14 plan and partial receipt for handoff. No change to production acceptance.

- Decision 2026-12-30 (owner-directed parallel delivery): separate independent local/read-only work from production and shared-fixture acceptance. Keep original identifiers, all acceptance criteria, owner gates and active workers. Every lane uses its own worktree and fixture; final integration remains a barrier. Independent lanes 3.3/3.5/3.7/3.24/3.25; 3.2/3.4 still require deployed provenance and owner-approved fault window. 3.9 joins local and production proof.
