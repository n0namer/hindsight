---
title: "Evidence-first proactive knowledge gap detection"
ticket: 7
status: blocked
baseline_revision: 3503bbdb1536a485710bdd9a97cba7cdab40ac77
route: oneshot
review: none
blocked_at: "2026-12-29"
blocked_reason: "7.7 live complete-evidence gate still fails; Gonka MiniMax and DeepSeek via BMAD opencode-http return provider.auth HTTP 401. Original source and partial receipt retained."
---

## Implementation plan

Work in the existing isolated HKM worktree `C:/Users/USER/Documents/DEV/hindsight-knowledge-manager-worktrees/codex-advisor-7-local` (branch codex/hkm-advisor-local-7). Its initial base is 02a98dd. Do not edit the existing teamwork checkout, global configuration or live 3.23 manager. Reuse user-owned historical conversational commits when compatible; preserve new strict scope and existing behavior. Use local API 127.0.0.1:43379 only for explicitly owned synthetic test banks, and candidate Manager on a separate loopback port. A code commit belongs to the owned HKM branch; redacted test receipt and plan belong to the BMAD QA repo. No push, merge, VPS change or subagents. NotebookLM mapping is unavailable (BOOTSTRAP_NEEDED); isolated HKM worktree has no ArchSteer model; do not claim architecture conformance or create a baseline. Inspect source and tests directly.

Restore/register real read-only knowledge_assist tool; inspect historical src/assistant.ts and tests at d40edb2 and earlier 4fde216/057e0eb/9a95955. Reuse current HindsightClient and Curator interfaces; preserve strict all_strict evidence and existing six tools. Unknown project must ask rather than search globally; evidence IDs must be present in actual retrieved scoped results, no fabricated ID, at most one focused material question, complete evidence gives grounded next step. Add focused positive/negative tests for read-only behavior, empty evidence, contradictory scoped evidence and no foreign leakage. Run existing npm test and build. Exercise the candidate MCP service with real synthetic evidence and an actual configured curator on the local stand, no production data. Record tool response state, actual evidence IDs and question, model attribution, readback counts before/after, exact source commit and limits in receipts/7.7-proactive-gap.json.

## Implementation Notes

- QA dispatcher baseline captured from actual git HEAD; the actual HKM branch started at `02a98dd4f068a48deaebdce469f5cca4a1646da8`. Restored the historical assistant/tool registration and per-request token override from 4fde216/9a95955/057e0eb/d40edb2 with the current client contract. Used project/domain `all_strict` rather than unsupported historical tag groups. Explicit project `global` is the only global route; no implicit shared fallback.
- Added local filtering for malformed, foreign, mixed, untagged and cross-scope derived evidence. The 3.23 fixture had an alpha-tagged observation whose source facts include an untagged legacy fact; verified the current local recall shape includes `type` and `source_fact_ids`, and required independently scoped source facts before admitting an observation. Evidence IDs are validated before returning model advice.
- Missing/unknown project and no scoped results return exactly one deterministic question without invoking the curator. Model responses must contain grounded citations and at most one question. The historical correlation input remains available for follow-on dialogue work.
- NotebookLM read-only mapping check for owned HKM worktree returned `BOOTSTRAP_NEEDED`. Scoped ArchSteer health/MCP returned missing CLI/config/model / no ArchSteer workspace; the QA repo graph is oversized and invalid. Used live source and tests; no architecture conformance asserted and no new baseline. No source upload.
- Live test uses the previously accepted 3.23 isolated synthetic banks read-only, with separate candidate loopback listener. No new fixtures or production writes required. First actual curator attempts timed out; minimal same-provider Node and strict JSON probes succeeded, and historical bounded array limits were restored. The live retry uses a 90-second candidate-only timeout, the existing curator key/model chain, no service config changes.

## Auto Run Result

- Status: blocked
- Blocking condition: implementation verification failed. The live sufficient-evidence MCP call timed out through both existing curator models in the candidate, including serial attempts with 45s and 180s per-model request timeouts. Direct diagnostics on the same scoped synthetic prompt showed the 1024-token request exhausted its output budget without content and the 4096-token, alternate-format and thinking-disabled probes timed out. The underlying provider inference failure remains unresolved.
- Implemented and committed source: `f577ae00606fd9796c5138b6b35d237dd2718aee` on `codex/hkm-advisor-local-7`. `src/assistant.ts` restores scoped evidence-first advisory logic; `src/server.ts` registers the read-only MCP tool; `src/curator-llm.ts` restores bounded per-request tokens; `test/assistant.test.ts` and `test/server.test.ts` exercise behavior.
- Verification: `npm run build` exited 0, `npm test` passed 76/76, staged diff inspected and `git diff --cached --check` exited 0. Unit checks cover a sufficient-evidence grounded next step with zero questions, contradiction, scope, missing evidence, fabricated citations, and multiple questions. Live MCP verified tool registration and read-only annotation, missing deadline question with direct evidence IDs, unknown project and empty scope; the live complete-evidence case remains unverified.
- All observed live before/after inventories have identical six facts, three knowledge documents, and their respective write timestamps. The candidate listener stopped after tests. Original 3.23 manager health HTTP 200. No human-only acceptance action was identified; the unmet condition is an observed runtime verification failure.
- Review: none (pinned), no review lenses launched. The workflow halted during verification as required.
- Redacted evidence: [7.7-proactive-gap.json](../receipts/7.7-proactive-gap.json).

## Escalation resolution — candidate curator inference

Owner permits stable alternative models. The Hindsight 3.23 DeepSeek→GLM chain and running manager stay unchanged. Current bounded synthetic direct Gonka probes: DeepSeek returned 200 with content in 7.5 s, MiniMaxAI/MiniMax-M2.7 returned 200 with content in 15 s, GLM-5.3 timed out at 35 s. This does not prove full assist behavior. For the isolated candidate curator only, try MiniMax primary plus DeepSeek fallback, with concise structured response instructions and grounded evidence; use actual live complete-evidence and missing-gap calls. Preserve source commit f577ae00606fd9796c5138b6b35d237dd2718aee and original 7.7 partial receipt. Reuse 76 unit PASS from unchanged commit; if code changes rerun. No writes or duplicate seed. Do not claim completion based on a direct probe; exact live complete-evidence grounded next step with zero questions is required. If provider returns invalid data, fail closed and diagnose actual structured response without sensitive output. No subagents.


## BMAD controller execution blocker

Gonka MiniMax and DeepSeek were dispatched through the original run `20261229-174048-0ab7`. Both returned `provider.auth` HTTP 401. MiniMax separately returned HTTP 200 and responded via standalone OpenCode; the BMAD-owned HTTP path remains unresolved. The original source commit and verified partial receipt are retained. The run is stopped and subsequent tickets remain pending the live 7.7 acceptance gate.
