---
title: "Evidence-first proactive knowledge gap detection"
ticket: 7
status: done
baseline_revision: a713d252622b934618fff5fd139d52ac9e5ddfa2
route: oneshot
review: none
review_source: pinned
lenses_ran: []
followup_review_recommended: false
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

## Escalation resolution — candidate curator inference

Owner permits stable alternative models. The Hindsight 3.23 DeepSeek→GLM chain and running manager stay unchanged. Current bounded synthetic direct Gonka probes: DeepSeek returned 200 with content in 7.5 s, MiniMaxAI/MiniMax-M2.7 returned 200 with content in 15 s, GLM-5.3 timed out at 35 s. This does not prove full assist behavior. For the isolated candidate curator only, try MiniMax primary plus DeepSeek fallback, with concise structured response instructions and grounded evidence; use actual live complete-evidence and missing-gap calls. Preserve source commit f577ae00606fd9796c5138b6b35d237dd2718aee and original 7.7 partial receipt. Reuse 76 unit PASS from unchanged commit; if code changes rerun. No writes or duplicate seed. Do not claim completion based on a direct probe; exact live complete-evidence grounded next step with zero questions is required. If provider returns invalid data, fail closed and diagnose actual structured response without sensitive output. No subagents.

## Auto Run Result

- Status: built
- Implemented and committed source: `f577ae00606fd9796c5138b6b35d237dd2718aee` on `codex/hkm-advisor-local-7` (preserved, unchanged this run). `src/assistant.ts` restores scoped evidence-first advisory logic; `src/server.ts` registers the read-only MCP tool; `src/curator-llm.ts` restores bounded per-request tokens; `test/assistant.test.ts` and `test/server.test.ts` exercise behavior.
- This run re-verified every gate fresh on the preserved source: `npm run build` exit 0, `npm test` passed 76/76, staged diff inspected, and the live MCP candidate was re-exercised end to end.
- Fresh live verification (isolated candidate on 127.0.0.1:43387, existing 3.23 synthetic t323 banks read-only, candidate curator MiniMax primary + DeepSeek fallback on `api.proxy.gonka.gg`, keys passed by environment name only):
  - Complete-evidence case returned `status: proposal` with a grounded next step, zero questions, and only the two expected direct evidence IDs (`c4fe0436-...`, `t323-doc-a`) — the previously failing live gate now PASSES.
  - Missing-knowledge case returned exactly one targeted owner question with real evidence IDs, no repeated known facts.
  - Unknown project and empty scope returned exactly one deterministic question with no model call and no fabricated IDs.
  - Foreign-scope (`t323-beta`) request failed closed (unverified evidence reference) instead of leaking cross-scope facts.
  - Read-only confirmed: knowledge_inventory before/after identical (6 facts, 3 documents, same write timestamps); no advisor writes.
- Review: none (pinned), no lenses launched.
- Redacted evidence: [7.7-proactive-gap.json](../receipts/7.7-proactive-gap.json).
- Residual risks: production identity gate remains open (epic-identity-binding); live provider latency is high (MiniMax fallback to DeepSeek ~27-60 s) and the GLM path remains slow; NotebookLM/ArchSteer mappings unavailable (BOOTSTRAP_NEEDED / no model) so no architecture conformance was asserted; local synthetic-only scope.
