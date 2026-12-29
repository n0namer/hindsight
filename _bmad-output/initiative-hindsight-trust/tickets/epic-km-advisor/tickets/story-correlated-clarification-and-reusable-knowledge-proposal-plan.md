---
title: "Correlated clarification and reusable knowledge proposal"
ticket: 8
status: ready-for-dev
route: oneshot
review: none
---

## Implementation plan

Work in the existing isolated HKM worktree `C:/Users/USER/Documents/DEV/hindsight-knowledge-manager-worktrees/codex-advisor-7-local` (branch codex/hkm-advisor-local-7). Its initial base is 02a98dd. Do not edit the existing teamwork checkout, global configuration or live 3.23 manager. Reuse user-owned historical conversational commits when compatible; preserve new strict scope and existing behavior. Use local API 127.0.0.1:43379 only for explicitly owned synthetic test banks, and candidate Manager on a separate loopback port. A code commit belongs to the owned HKM branch; redacted test receipt and plan belong to the BMAD QA repo. No push, merge, VPS change or subagents. NotebookLM mapping is unavailable (BOOTSTRAP_NEEDED); isolated HKM worktree has no ArchSteer model; do not claim architecture conformance or create a baseline. Inspect source and tests directly.

Start from accepted 7.7 source commit. Verify real two-turn correlationId/priorContext/answers by questionId; incorporate supplied answer, preserve evidence and project scope, do not repeat answered question, ask at most one new material question or return structured reusable proposal and approval-aware next step. Reject stale/mismatched IDs and untrusted prior context as appropriate; no durable pending state or writes from assist/clarification. Ensure historical behavior is adapted to current client. Run focused tests plus live actual LLM-backed two-turn MCP on candidate, compare before/after counts, save receipts/7.8-correlated-dialogue.json.
