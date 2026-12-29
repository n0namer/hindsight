---
id: 9
type: story
title: "E2E proactive dialogue to approved ingest, readback and replay"
parent: epic-km-advisor
covers: [R4, R5, R13, R14, R15]
after: [8]
refined: true
hitl: false
risk: high
---

# E2E proactive dialogue to approved ingest, readback and replay

## Description

Prove synthetic dialogue followed by existing preview, exact approval, canonical ingest, operation status, readback and strict project search.

## Requirements

Verify: Confirmed answer becomes approved reusable fact/reference retrieved by expected ID with provenance; unapproved answer cannot write; exact replay creates no duplicates; conflicting content held for review; fresh disposable bank and cleanup evidence.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-advisor/epic-km-advisor.md

## Local acceptance and ownership

Work only in HKM branch `codex/hkm-advisor-local-7` at `C:/Users/USER/Documents/DEV/hindsight-knowledge-manager-worktrees/codex-advisor-7-local`, based on `02a98dd`. Preserve the existing teamwork checkout and the working 3.23 manager. Reuse historical commits `4fde216`, `9a95955`, `057e0eb`, `d40edb2` from the authorized HKM repository after checking their compatibility with current code. Use only synthetic local data, the existing isolated Hindsight 3.23 API (new uniquely named test banks if required), a separate candidate HKM loopback listener, and exact server-side approval for writes. No global, VPS, push or merge changes. Production identity gate remains open. Commit only scoped source changes in the owned branch and a redacted receipt in this initiative; test actual live MCP behavior.
