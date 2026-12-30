---
tracker_id: ""
id: 4
type: epic
title: "End-to-end acceptance with fault injection"
parent: initiative-hindsight-trust
covers: [R6]
sources: []
companions: []
after: []
refined: true
hitl: false
risk: medium
---

# End-to-end acceptance with fault injection

## Description

One documented E2E scenario (health -> retain -> terminal operation -> readback -> recall, plus injected embeddings and provider faults) runs against the production-equivalent QA stand and records IDs, SHAs and verdicts; the isolation E2E script is part of it.

## Outcome

For the Hermes memory owner: one repeatable E2E run proves the whole memory path, faults included, with recorded evidence.

## Done when

- [ ] One documented scenario runs health -> retain -> terminal operation -> readback -> recall on the production-equivalent QA stand, plus injected embeddings and provider faults.
- [ ] The run records operation IDs, input SHAs and a per-step verdict.
- [ ] The isolation E2E script (positive+negative, both directions) is part of the scenario.

## Boundaries

- This epic proves, it does not repair: fixes belong to the sibling epics. Production config changes belong to epic-manager-scope and epic-ops-observability.
- Must not change: the QA stand's bank content beyond the scenario's own records.

## References

- parent — _bmad-output/initiative-hindsight-trust/initiative-hindsight-trust.md, Requirements R6
- plan — .opencode/teamwork/20261217-135145-f28f/artifacts/k10-e2e-acceptance-matrix.md; artifacts/isolation-e2e-plan.md
- script — .opencode/teamwork/20261217-135145-f28f/artifacts/isolation-e2e/hkm-isolation-e2e.ps1
- evidence — .opencode/teamwork/20261217-135145-f28f/verify/report-qa-e2e-rerun.json


## Requirements

- R1 (parent R6): one documented scenario runs health -> retain -> terminal operation -> readback -> recall on a production-equivalent QA stand, and it also injects embeddings and provider faults and records the system's behavior.
- R2 (parent R6): the run records operation IDs, input SHAs and a per-step verdict (PASS/FAIL/SKIP with reason).
- R3 (parent R6): the isolation E2E script (positive+negative, both directions) is part of the scenario and runs green.

## Notes

- Decision 2026-12-24: sliced after the fact of partial delivery (production E2E core + isolation script exist). Tracer = story 1 (one runnable script that produces the receipt). Fault legs stay blocked on a production-equivalent stand and on the identity gate for the negative-control leg. DRAFT, awaiting approval.

- Decision 2026-12-30 (owner-directed parallel delivery): separate independent local/read-only work from production and shared-fixture acceptance. Keep original identifiers, all acceptance criteria, owner gates and active workers. Every lane uses its own worktree and fixture; final integration remains a barrier. 4.1 core local receipt is independent; 4.2 requires strict Manager and caller identity. Fault legs retain the actual QA stand and owner gates.
