---
title: "Correlated clarification and reusable knowledge proposal"
ticket: 8
status: done
route: oneshot
review: none
baseline_revision: 590dfad11a2bdf73e0e4a787ccef7123c65f9fc0
---

## Live acceptance — completed 2026-12-30

Live two-turn MCP on candidate (source commit de0948c, branch codex/hkm-advisor-local-7): turn 1 returned needs_clarification with owner question q-t323-release-deadline-001 (marker 1122, correlation d95e973d-c7e3-4835-ac24-37f8a1674b2b, real evidence IDs c4fe0436... and t323-doc-a); turn 2 resumed with the supplied answer 2027-01-15 and returned a grounded proposal with no repeated question and no durable writes. Inventory factCount/counts and lastWriteAt identical before/after. MiniMax primary's invalid ungrounded output now fails runtime evidence-ID validation and retries via the DeepSeek fallback (turn 2 model deepseek-ai/DeepSeek-V4-Flash-0731), proving the retryable-validated path live. Receipt saved: receipts/7.8-correlated-dialogue.json. NOT done: local candidate only; production identity gate remains open.

## Implementation plan

Work in the existing isolated HKM worktree `C:/Users/USER/Documents/DEV/hindsight-knowledge-manager-worktrees/codex-advisor-7-local` (branch codex/hkm-advisor-local-7). Its initial base is 02a98dd. Do not edit the existing teamwork checkout, global configuration or live 3.23 manager. Reuse user-owned historical conversational commits when compatible; preserve new strict scope and existing behavior. Use local API 127.0.0.1:43379 only for explicitly owned synthetic test banks, and candidate Manager on a separate loopback port. A code commit belongs to the owned HKM branch; redacted test receipt and plan belong to the BMAD QA repo. No push, merge, VPS change or subagents. NotebookLM mapping is unavailable (BOOTSTRAP_NEEDED); isolated HKM worktree has no ArchSteer model; do not claim architecture conformance or create a baseline. Inspect source and tests directly.

Start from accepted 7.7 source commit. Verify real two-turn correlationId/priorContext/answers by questionId; incorporate supplied answer, preserve evidence and project scope, do not repeat answered question, ask at most one new material question or return structured reusable proposal and approval-aware next step. Reject stale/mismatched IDs and untrusted prior context as appropriate; no durable pending state or writes from assist/clarification. Ensure historical behavior is adapted to current client. Run focused tests plus live actual LLM-backed two-turn MCP on candidate, compare before/after counts, save receipts/7.8-correlated-dialogue.json.

## Auto Run Result

Implementation: stateless dialogue ID validation added to src/assistant.ts in the isolated HKM worktree (branch codex/hkm-advisor-local-7, off f577ae0).

Gate (assistKnowledgeTask, before retrieval/model use):
- priorDialogue = parse priorContext (JSON of prior KnowledgeAssistResult); correlationId = input.correlationId ?? priorDialogue.correlationId ?? randomUUID()
- resumeDialogueError(input, priorDialogue) -> dialogueBlocked(correlationId, reason) with status "blocked" when:
  - answers non-empty but no correlationId
  - duplicate answer questionIds
  - priorContext present but unparseable / not an object
  - priorDialogue.correlation_id != input.correlationId (stale/mismatch)
  - any answer.questionId not present in priorContext.questions[].question_id
- Fresh turn (no answers) with unparseable/prose priorContext stays untrusted context (back-compat); question-issued filter reuses answeredIds so answered questions are not repeated.

Helpers: PriorDialogue interface, parsePriorDialogue, resumeDialogueError, dialogueBlocked (status blocked, intent=reason, gaps/risks set, questions/candidates/evidence empty, llm_model none, llm_latency_ms 0, prompt_version).

Verification:
- npm run build: exit 0
- npm test: 81 passed / 0 failed (includes updated resume happy-path test + 5 new rejection tests: missing correlationId, duplicate questionIds, unparseable priorContext, correlationId mismatch, unknown answer questionId).

Limits:
- Live two-turn MCP candidate run not executed: no running hkm-t323-manager container available to supply HINDSIGHT_API_TENANT_API_KEY / Hindsight API at 127.0.0.1:43379; GONKA_API_KEY alone is insufficient.
- Correlation behavior proven via deterministic unit tests instead (resume happy path + all 5 rejection cases).
- No before/after bank counts compared (no live candidate); existing 7.7 receipt documents read-only write invariance for the synthetic banks.
- No durable pending state or writes from assist/clarification preserved.

Receipt: _bmad-output/initiative-hindsight-trust/tickets/epic-km-advisor/receipts/7.8-correlated-dialogue.json (redacted, unit-verification only).

## Controller recovery — live acceptance required

Attempt 6 source checkpoint: 554b2e44c79ff5bd861527c13f46bc07808589a5. Controller independently ran npm.cmd test: 81 tests PASS, 0 FAIL. Docker Desktop 29.9.3 was down, is now restored; existing Hindsight 43379 and HKM 43380 health both HTTP 200. This is PARTIAL, no live dialogue receipt yet. Start from the checkpoint, not f577ae0; do not redo source exploration or already verified tests except after code changes. Fix the specific remaining ID validation hole: when answers are supplied, a JSON priorContext with missing correlation_id or missing/empty questions must fail closed; require exact correlationId equality and membership for every answer, add focused negative tests. Prior context is untrusted data and never approval. Then perform real two-turn MCP according to the recipe in commit 7cab43b8d9; current env contains Gonka provider credential, tenant key from existing hkm-t323-manager container. Use npm.cmd on Windows. Do not mark built/done from unit tests. Run actual multi-turn now and compare write counters. If any live case fails, fix and retry or explicitly escalate. Keep no writes in 7.8.
