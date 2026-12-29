---
title: "E2E proactive dialogue to approved ingest, readback and replay"
ticket: 9
status: ready-for-dev
route: oneshot
review: none
---

## Implementation plan

Work in the existing isolated HKM worktree `C:/Users/USER/Documents/DEV/hindsight-knowledge-manager-worktrees/codex-advisor-7-local` (branch codex/hkm-advisor-local-7). Its initial base is 02a98dd. Do not edit the existing teamwork checkout, global configuration or live 3.23 manager. Reuse user-owned historical conversational commits when compatible; preserve new strict scope and existing behavior. Use local API 127.0.0.1:43379 only for explicitly owned synthetic test banks, and candidate Manager on a separate loopback port. A code commit belongs to the owned HKM branch; redacted test receipt and plan belong to the BMAD QA repo. No push, merge, VPS change or subagents. NotebookLM mapping is unavailable (BOOTSTRAP_NEEDED); isolated HKM worktree has no ArchSteer model; do not claim architecture conformance or create a baseline. Inspect source and tests directly.

Start from accepted 7.7 and 7.8. Prove real end-to-end synthetic dialogue: ask, answer, reusable proposal, knowledge_preview, explicit server-side exact approval, canonical knowledge_ingest, operation status, readback and strict project search. Current source may lack an exact server-side approval gate: implement the minimal compatible gate before any live write, reuse historical consent authorization contracts where applicable. Test unapproved/stale/mismatched approval rejects with no writes, approved exact content and project persists once, exact replay is idempotent and conflicting content held for review. Create only fresh owned synthetic scope, no global route changes. Verify candidate actual MCP calls, real stored ID/provenance and project isolation, no duplicate original records, preserve existing 3.23 data. Run all HKM tests and build, record receipt 7.9-proactive-dialogue-e2e.json, retain candidate service for owner review if all pass.
