---
title: "Persistent instance-qualified bank catalog"
ticket: 50
status: ready-for-dev
---

## Scoped execution replan — 2027-01-02

Implement a standalone persistent catalog keyed by instance ID, bank kind and bank ID. Record inventory provenance, project/area/purpose and verified versus inferred metadata. Atomic local persistence, idempotent reconciliation, preserve legacy and manual metadata, mark stale/unavailable inventory without granting access. Test with temporary files and two same-ID instances, reload and repeat.

Owned files: `src/bank-catalog.ts` and `test/bank-catalog.test.ts` in the assigned HKM worktree. Run npm test and npm run build. Earlier stopped attempt made no tracked changes; do not repeat broad discovery or external lookups. Shared server integration belongs to 9.52.
