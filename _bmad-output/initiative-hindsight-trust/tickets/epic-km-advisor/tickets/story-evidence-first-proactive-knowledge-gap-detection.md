---
id: 7
type: story
title: "Evidence-first proactive knowledge gap detection"
parent: epic-km-advisor
covers: [R1, R4, R5, R13]
after: []
refined: true
hitl: false
risk: medium
---

# Evidence-first proactive knowledge gap detection

## Description

Use knowledge_assist to retrieve scoped evidence, identify material knowledge gaps and contradictions, and ask one focused question to improve reusable knowledge.

## Requirements

Verify: Missing-knowledge case returns one targeted question and real evidence IDs; complete evidence returns grounded next step; no repeated known facts, fabricated evidence, or writes.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-advisor/epic-km-advisor.md

## Local acceptance and ownership

Work only in HKM branch `codex/hkm-advisor-local-7` at `C:/Users/USER/Documents/DEV/hindsight-knowledge-manager-worktrees/codex-advisor-7-local`, based on `02a98dd`. Preserve the existing teamwork checkout and the working 3.23 manager. Reuse historical commits `4fde216`, `9a95955`, `057e0eb`, `d40edb2` from the authorized HKM repository after checking their compatibility with current code. Use only synthetic local data, the existing isolated Hindsight 3.23 API (new uniquely named test banks if required), a separate candidate HKM loopback listener, and exact server-side approval for writes. No global, VPS, push or merge changes. Production identity gate remains open. Commit only scoped source changes in the owned branch and a redacted receipt in this initiative; test actual live MCP behavior.
