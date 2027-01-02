---
title: "Instance-qualified Hindsight client routing"
ticket: 49
status: ready-for-dev
---

## Scoped execution replan — 2027-01-02

Read only src/hindsight-client.ts and src/types.ts. Export an instance-qualified resolver wrapping HindsightClient with explicitly configured instance IDs and per-kind bank allowlists. Reject unknown or denied IDs; never fall back to another endpoint. Support explicit legacy default configuration. Test two local HTTP stubs with identical bank IDs and different responses, denied IDs and outage isolation.

Owned files: `src/instance-routing.ts` and `test/instance-routing.test.ts` in the assigned HKM worktree. Run npm test and npm run build. Earlier stopped attempt made no tracked changes; do not repeat broad discovery or external lookups. Shared server integration belongs to 9.52.
