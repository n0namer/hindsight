---
title: "Evidence-first proactive knowledge gap detection"
ticket: 7
status: ready-for-dev
route: oneshot
review: none
---

## Implementation plan

Work in the existing isolated HKM worktree `C:/Users/USER/Documents/DEV/hindsight-knowledge-manager-worktrees/codex-advisor-7-local` (branch codex/hkm-advisor-local-7). Its initial base is 02a98dd. Do not edit the existing teamwork checkout, global configuration or live 3.23 manager. Reuse user-owned historical conversational commits when compatible; preserve new strict scope and existing behavior. Use local API 127.0.0.1:43379 only for explicitly owned synthetic test banks, and candidate Manager on a separate loopback port. A code commit belongs to the owned HKM branch; redacted test receipt and plan belong to the BMAD QA repo. No push, merge, VPS change or subagents. NotebookLM mapping is unavailable (BOOTSTRAP_NEEDED); isolated HKM worktree has no ArchSteer model; do not claim architecture conformance or create a baseline. Inspect source and tests directly.

Restore/register real read-only knowledge_assist tool; inspect historical src/assistant.ts and tests at d40edb2 and earlier 4fde216/057e0eb/9a95955. Reuse current HindsightClient and Curator interfaces; preserve strict all_strict evidence and existing six tools. Unknown project must ask rather than search globally; evidence IDs must be present in actual retrieved scoped results, no fabricated ID, at most one focused material question, complete evidence gives grounded next step. Add focused positive/negative tests for read-only behavior, empty evidence, contradictory scoped evidence and no foreign leakage. Run existing npm test and build. Exercise the candidate MCP service with real synthetic evidence and an actual configured curator on the local stand, no production data. Record tool response state, actual evidence IDs and question, model attribution, readback counts before/after, exact source commit and limits in receipts/7.7-proactive-gap.json.
