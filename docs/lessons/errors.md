# Lessons / errors

Canonical ledger for this project (created 2026-12-17 per Flywheel rule: no prior ERRORS.md / docs/lessons/errors.md / errors.md existed).

## INC-20261217-01 · pilot-stack limit misclassified as portfolio blocker

- Original thread/task: run 20261217-135142-f28f, card main/t_f0fbc6f4 (project isolation P0), QA-bank E2E execution.
- Source snapshot: no repo SHA applies (process lesson); evidence in `.opencode/teamwork/20261217-135145-f28f/artifacts/qa-bank-availability.md`, `final.md`, card comment 2026-12-17.
- Observed symptom: `422 price_bound_no_lane` from the pilot Hindsight stack was reported to the owner as a portfolio-level gate ("E2E blocker"), prompting repeated owner asks.
- Cause (OBSERVED): the failing LLM key belongs to the isolated pilot stack (`/opt/hindsight-project-stargrad`, 127.0.0.1:28888, `maxPriceRub ≤1 ₽`), not to the agent runtime, not to production Manager/API. The agent and every child ran normally on free models; production Manager/API answered (hkm inventory/search 200).
- Corrective action: classified as a pilot-stack limitation; E2E parked until a ≥2 ₽ key or another stand is provided; owner gate withdrawn from the portfolio list; other work continued.
- Prevention rule: before escalating any blocker, classify which runtime it affects: (a) my own agent runtime, (b) production services, (c) an isolated test/pilot stand, (d) a card's historical artifact. Only (a)/(b) are portfolio blockers; (c) is a test-stand limitation and (d) is reconciled from the card, not re-asked.
- One focused regression check: in the next blocker report, each item must carry one of the four classes; anything labelled "owner gate" without class (a) or (b) evidence is a review failure.
- Outcome: owner confirmed the distinction; no further owner pings for this item. Reviewer: user.

## INC-20261217-02 · batch artifacts failed the required structure twice

- Original thread/task: run 20261217-135145-f28f, sweep artifacts sweep-lab-0.md / sweep-neouniver-0.md / sweep-media-strategy-0.md.
- Source snapshot: verify/report-board-sweeps.json and -r2.json (FAIL 3/4 both times), repaired later to PASS 6/6 (report-board-sweeps-r3.json).
- Observed symptom: card sections were compact bullets without explicit CARD GOAL/OBSERVED/VERDICT/LIMITS/NEXT; an explanatory "STRUCTURE REPAIR" note was not accepted as a substitute.
- Cause (OBSERVED): the brief asked for content but not for the labeled template; the repair was attempted at the wrong level (note instead of per-section rewrite).
- Corrective action: rewrote each `## t_<ID>` section with the five labeled fields, sourced only from existing text (N/A where unavailable); re-verified PASS 6/6.
- Prevention rule: every artifact section for a card MUST start from the five-field template; skip-only sections must state SKIPPED-DUPLICATE and the reason. A note explaining missing fields never counts.
- One focused regression check: grep -c per artifact that every `## t_` block contains all five labels; any block missing one is a FAIL before submission.
- Outcome: PASS on the third verification. Reviewer: independent verifier.

## INC-20261217-03 · claimed a container "healthy" when it has no healthcheck

- Original thread/task: run 20261217-135145-f28f, config-changes verification for the api container.
- Source snapshot: verify/report-config-changes.json (FAIL 9/13, fatal on "api container health").
- Observed symptom: the card comment said the api container was recreated "healthy"; `docker inspect` shows no healthcheck defined (`Health=none`, Status=running).
- Cause (OBSERVED): "Up" status was read as "healthy"; the container simply has no healthcheck.
- Corrective action: corrected claim to running/no-healthcheck; re-verified PASS 13/13 (report-config-changes-r2.json) after also recreating knowledge-manager so CURATOR_* env took effect.
- Prevention rule: never say "healthy" unless `docker inspect` shows a health status; otherwise quote Status and Health=none. Also: an env change in the compose file only takes effect after the specific container is recreated - verify env INSIDE each affected container.
- One focused regression check: for every container named in a deploy report, the report contains its `Status` and `Health` values verbatim.
- Outcome: corrected and re-verified. Reviewer: independent verifier.

## INC-20261218-04 · child harness printed pilot container env into its session log

- Original thread/task: run 20261217-135145-f28f, card main/t_50fc8379 (shared-library matrix on the pilot).
- Source snapshot: pilot stack only (hindsight-project-stargrad); no production secrets involved.
- Observed symptom: a harness debug step printed the pilot container environment once in the child session log (reported by the child itself; values are NOT reproduced here).
- Cause (OBSERVED): the brief asked to read tenant keys from env inside the container and a debug print of env slipped into the script output instead of a redacted read.
- Corrective action: flagged in the card; the pilot tenant keys and Manager token should be ROTATED by the owner (credential change is an owner decision). The pilot can be rebuilt from compose + project.env.
- Prevention rule: in every brief that touches env, require `sed 's/=.*/=<redacted>/'` and forbid raw `env`/`printenv`/`docker inspect .Config.Env` output; verifiers must grep artifacts for secret-shaped strings.
- One focused regression check: grep the run artifacts for lines matching `(KEY|TOKEN|SECRET|PASSWORD)=[A-Za-z0-9]` outside the private-store -> must be zero.
- Outcome: open until the owner rotates the pilot keys. Reviewer: Sentinel.

## 2026-12-22 · run 20261217-135145-f28f final audit/retro (Flywheel)

### INC-20261222-05 · overlay from a different source lineage dropped features (3x)
- Source: run 20261217-135145-f28f overlay work (summary.md, artifacts/overlay-24-74.md). Symptom: an overlay built from a foreign lineage lost features present in the running image, 3 occurrences. Cause (OBSERVED): files were copied from the other lineage without diffing against the RUNNING image. Prevention: always diff against the running image and copy only feature-carrying files; verify every marker in-image. Regression check: prior + new marker table equal/>0 inside the built image before deploy.

### INC-20261222-06 · static marker verify missed a startup crash (registry trustDomain)
- Source: registry-tool work in this run. Symptom: static marker checks passed while the container crashed at startup on registry trustDomain data. Cause (OBSERVED): markers prove code presence, not runtime acceptance of the real registry. Prevention: startup smoke with the REAL registry before any deploy. Regression check: docker run with the production registry file must reach ready, not exit.

### INC-20261222-07 · sed with an empty anchor corrupted compose
- Symptom: compose file corrupted after a sed insertion. Cause (OBSERVED): the anchor was empty, so sed inserted at the wrong place. Prevention: assert the anchor is non-empty and matches exactly once before any sed insertion. Regression check: wrapper test rejecting empty/multi-match anchors plus docker compose config -q after every edit.

### INC-20261222-08 · registry writer emitted fields the reader rejected
- Symptom: the Manager inventory/archive reader rejected registry entries written by the seed writer (bank field/alias mismatch, duplicate trustDomain). Cause (OBSERVED): writer and reader validate different schemas. Prevention: round-trip test write -> read through the real reader. Regression check: seed a temp registry and assert inventory/archive accepts it with no schema error.

### INC-20261222-09 · subagent dispatches rendered as chat text
- Symptom: dispatch calls appeared as plain chat text instead of spawning child sessions. Cause (HYPOTHESIS): the dispatch tool was not in the rendered tool catalog, so the model emitted prose. Prevention: re-check the tool catalog, then retry the dispatch exactly once. Regression check: a dispatch smoke must return a child session ID, never prose.

- Dedupe: the env-print lesson is already INC-20261218-04 (child printed container env); its prevention rule (redaction in every env read) stands, no new entry.

## INC-20261225-10 · bmad-loop wave burned ~26M tokens, 0 commits (provider quota masked as "overruled")

- Original thread/task: bmad-loop runs 20261224-234852-d6cb (epic-km-orchestrator, stories 9.8/9.9/9.10/9.12/9.13/9.14/9.20/9.30/9.32/9.35) + 20261224-234824-3231 (3.6); session goal "Hindsight+KM verified production".
- Source snapshot: `bmad-loop status` after server restart; run dirs under `.bmad-loop/runs/`; `worker-outcome.json` per run (defer_reason identical across all 11).
- Observed symptom: every worker in the wave was marked `deferred` with "dev session timeout; a provider error in its log tail was overruled: the session consumed tokens". Total ~26,235,875 weighted tokens, ~30 wall-clock hours, **0 commits on any worker branch** (all branches still point at dispatch base a7b70da, `git diff base..branch` empty in every worktree). `git fsck` shows no story-1.3 dangling work (the two dangling commits are unrelated: Dec-10 Gemini fix, 5.6 alert thresholds — already a separate integrated commit).
- Cause (OBSERVED): provider returned `502 upstream error: no tokens within 45s`, `Timed out waiting for response headers`, `Timed out waiting for the response to complete`, `Failed to execute statement` across all 11 workers' `.provider-errors.log`. The gateway (gonka/plusvibe GLM-5.3) quota was exhausted for the whole window; the opencode-model-fallback retried transparently, so the session "consumed tokens" (counting retries/cache reads) while producing no work, and bmad-loop's defer logic treated token consumption as progress and overruled the provider error.
- Corrective action: stopped the wave scheduler; the finished run d6cb was left as-is (deferred records preserved); 1.3's paused run (2cd0) left parked pending a rescue decision; fleet not restarted until provider quota is confirmed or model switched. No commits were lost because none existed.
- Prevention rule: for bmad-loop waves, token consumption is NOT evidence of progress. Gate each worker on "≥1 commit above dispatch_base OR a terminal report" BEFORE accepting a deferral; treat `no tokens within` / `response headers timeout` / repeated provider 5xx in `.provider-errors.log` as a quota HOLD: stop admitting new units and surface the provider as unavailable instead of letting the fallback retry burn tokens.
- One focused regression check: before starting a wave, run a 1-step smoke on the configured model (e.g. `opencode run --model <model> "say ok"`) and assert exit 0 + no 502; after every wave, sum `git rev-list --count base..branch` per worker and block any "all deferred / 0 commits" run from being re-admitted as-is.
- Outcome: open. Reviewer: Sentinel (machine-level fault, not story-level; no owner gate needed to record).

## INC-20261225-11 · opencode-http single server can't run 6 parallel workers (storage lock + worktree contention)

- Original thread/task: bmad-loop runs 20261225-212701-1b82 (fresh epic-km-orchestrator) + repeated fleet refreshes on session goal "Hindsight+KM verified production".
- Source snapshot: `bmad-loop ls` wave of 20261225-21: workers 20261225-212706-3253 / -6de0 / -212707-0909 / -dafa / -4ddf; worker-outcome.json per run; SSE logs under `.bmad-loop/runs/<rid>/logs/`.
- Observed symptom: with max_parallel=6 on a single opencode server (port 28894): (a) session spawn collides — `OpencodeServerError: POST /api/session 500 {"Storage is in use by another process"}` on 6de0/3253; (b) git worktree creation serializes too — `git worktree timed out after 120s` on 0909/dafa/4ddf; (c) some workers appear "running" but their SSE freezes for ~54 min (phantom alive, e.g. 20eb) because the health probe only checks the server, not session progress. Repeated retries after my previous INC-20261225-10 model fix surfaced this independent layer.
- Cause (OBSERVED): the opencode-http adapter shares ONE running opencode server and its storage directory for all parallel worker sessions; concurrent session-create writes hit a single-writer lock, and git worktree creation across parallel units contends on the admin dir lock. The controller's liveness check reads the server, not each session's stream, so a stalled session is not reclaimed automatically.
- Corrective action: keep the fleet alive but bounded — refill only when a slot actually returns (AIMD, don't batch-dispatch 6); treat "Storage is in use" / worktree-timeout as transient and let bmad-loop's resume re-dispatch rather than spawning fresh concurrent workers of my own; the fresh run 1b82 continued on live DeepSeek with working slots (7ea9/9.9, f901/9.30, 4c02/9.32 streaming).
- Prevention rule: for bmad-loop waves on opencode-http, do NOT target the owner's max_parallel=6 blindly when it collapses the single server; size the wave to the adapter's real parallel ceiling (observe session-create 500s) and always verify per-session SSE freshness (age < a few min), not just `ls` status, before crediting a running slot.
- One focused regression check: after any wave, assert `age(sse) < 5min` for every admitted worker and `worker-outcome.phase != dev-running` for every claimed slot; any "running" worker with frozen SSE counts as not-busy for refill.
- Outcome: open - possible structural fix is per-worker server/port isolation or capping parallel below the observed ceiling; decision needs owner if they want to fund the adapter change. Reviewer: Sentinel.

## INC-20261225-12 — disk exhaustion (C: full) surfaced as sqlite "Failed to execute statement" session deaths

- Original thread/task: bmad-loop run 20261225-212701-1b82, wave of 2026-12-26 01:41 (stories 9.8/9.9/9.20/9.30/9.32/9.35).
- Source snapshot: worker logs `.bmad-loop/runs/<rid>/logs/9.30-dev-1-g1.provider-errors.log` ("Failed to execute statement"), session logs 9.20/9.30/9.32 frozen mid-`dev` while `server.out` stayed fresh (server alive, storage writes failing).
- Observed symptom: after ~40 min of healthy dev work (9.8 merged to base `cd4345f68a`), worker sessions began dying mid-run: every opencode sqlite write failed ("Failed to execute statement"), the loop kept sessions listed as running, and 3 workers (9.20/9.30/9.32) hung silently 20-30+ min with no SSE writes.
- Cause (OBSERVED): disk C: exhausted (0.3 GB free of 475 GB) - the wave's sqlite session storage could not commit; same machine had just run multi-hour waves that accumulated `.bmad-loop` run dirs, npm/uv caches and temp files.
- Corrective action: freed space (`uv cache clean` 8.1 GiB, temp cleanup ~3.5 GB -> 7.13 GB free), then killed the wedged worker processes (`bmad_loop run/resume` pids) so the loop could re-dispatch; sessions did not self-heal while wedged - reclaim required the kill.
- Prevention rule: before and during long waves, watch free disk on the host (alert when < 5 GB, stop admitting new units when < 2 GB); treat "Failed to execute statement" / sqlite errors in worker logs as a DISK/STORAGE incident first (check disk before assuming provider faults); after a session-death wave, reclaim wedged workers by killing their processes instead of waiting on a timeout that never fires.
- One focused regression check: wave preflight asserts `(Get-PSDrive C).Free -gt 5GB` and aborts/parks with a clear cause otherwise; post-wave, assert no worker is left in "running" state with SSE age > 10 min.
- Outcome: open (disk reclaimed, watch not yet automated). Reviewer: Sentinel.

## INC-20261227-13 — manual subagents dirtied main tree and duplicated bmad-loop dispatch

- Original thread/task: session ses_d5e2a286d (hindsight-engine-qa, WDA), user asked to start work on HKM ready frontier (1.3, 3.6, 9.12, 9.30) "in max parallel".
- Source snapshot: bmad-loop dry-run showed 4 ready tickets; policy [scm] isolation=worktree, max_parallel=6; commit a286cba1d4 (overlay) was clean at start.
- Observed symptom: I launched 3 manual software-engineer subagents in the main tree (05/06/07 for 1.3/3.6/9.12) instead of starting bmad-loop. They produced untracked/edited files in the main checkout; subsequent `bmad-loop run` exited immediately with `git worktree is not clean — commit or stash first`. Result: duplicate dispatch (manual agents + bmad-loop would pick same tickets) and bmad-loop blocked from starting.
- Cause (OBSERVED): operator/agent chose ad-hoc subagent dispatch over the project's single dispatcher (bmad-loop) for tickets that bmad-loop already owned; manual agents wrote to main tree, violating worktree isolation.
- Corrective action: let manual agents finish, collect/verify their outputs, commit/stash to restore clean tree, then run bmad-loop for remaining frontier (9.30+); recorded this lesson.
- Prevention rule: when bmad-loop is the dispatcher for a ticket tree, NEVER launch manual subagents on the same ready tickets in the main tree. Use `bmad-loop run` (worktree isolation) as the single dispatcher. If ad-hoc help is needed, run it in an isolated worktree and only on non-overlapping scope, and confirm `git status` is clean before `bmad-loop run`. One dispatcher per project (per AGENTS).
- One focused regression check: before `bmad-loop run`, assert `git status --porcelain` is empty (or only allowed ignored noise) AND no manual agent is active on a ticket that appears in `bmad-loop run --dry-run` ready set.
- Outcome: open (manual agents still finishing at time of record; bmad-loop not yet relaunched). Reviewer: Sentinel.

## INC-20261227-14 — bmad-loop worktree-open-failed: Windows "Filename too long"

- Original thread/task: bmad-loop 9.30 (run 20261227-225224-3ad7) in worktree C:\Users\USER\Documents\DEV\.teamwork-worktrees\hkm-bmadloop-930.
- Source snapshot: worker-outcome.json phase=deferred, reason "unable to create file ... Filename too long".
- Observed symptom: `git worktree add` failed while checking out long-named ticket files (epic-km-orchestrator tickets), so worker deferred instantly (0 tokens).
- Cause (OBSERVED): Windows long path support not enabled for git (`core.longpaths` unset).
- Corrective action: `git config --global core.longpaths true` and `git config core.longpaths true` in repo; restarted 9.30.
- Prevention rule: on Windows hosts running bmad-loop/worktrees, ensure `git config --global core.longpaths true` (and repo-local) before launching waves. Treat "Filename too long" in worktree-open as env blocker, not ticket failure.
- One focused regression check: `git config --get core.longpaths` returns `true` before bmad-loop run.
- Outcome: fixed for this host (global+local set). Reviewer: Sentinel.

## INC-20261228-15 — premature stop after a resultless Codex worker turn

- Original thread/task: local Hindsight story 3.18, Codex BMAD Loop runs `20261228-213554-7ab5` and `20261228-214206-cc97`.
- Source snapshot: both public worker transcripts show a final message saying no API test or receipt was produced, followed by `task_complete`. Each run's `resultless-stops.jsonl` says `no-artifact`. Policy snapshot sets `stop_without_result_nudges=1` and `dev_stall_grace_s=600`; adapter code `generic.py:3234-3320` can nudge and wait after a resultless Stop. The operator hard-stopped both runs before that grace elapsed; lifecycle records `stop-abort-fired` and final adapter outcome `aborted`.
- Observed symptom: each Codex worker ended one turn after preflight without a Hindsight test. `task_complete` marks that turn, not proven CLI/process completion. The first run lacked a plan; the second had a committed `ready-for-dev` plan. Neither produced a receipt before manual stop. Separately, ArchSteer could not read `hindsight-api-slim/.pytest_cache` (`stat` mode 111 in WSL; Windows `icacls` Access is denied), so its saved model was not usable.
- Cause (OBSERVED): the operator misread the Codex turn end as a terminal adapter failure and stopped both runs before the configured 600-second wait. Why the worker chose an early final, whether a nudge was delivered, and why cache permissions are inaccessible remain UNKNOWN. No Hindsight runtime cause was established.
- Corrective action: retained both stopped runs and their transcripts, kept the ready plan, and obtained the local runtime proof via a bounded Codex executor with independent PO QA (`3.18-local-search-e2e-verifier-addendum.json`). The original Loop runs are not accepted as completed.
- Prevention rule: a Loop `running` flag is not proof of test execution, and Codex `task_complete` is not proof that the adapter terminated. Compare exact receipt, `resultless-stops`, nudge delivery, adapter process and configured grace before stopping or retrying. For no-code QA, mark unavailable architecture evidence separately and inspect current source/routes directly.
- One focused regression check: on an isolated synthetic Loop fixture, deliberately return no result after one tool read; record worker Stop, nudge delivery/response, process liveness and state through the full grace window, then compare with a deliberate normal result. This check is proposed, not run; do not change hook trust from this incident.
- Outcome: operator stop error corrected in the record; early worker final and continuation behavior unresolved. Local Hindsight 3.18 is accepted by separate evidence. Reviewer: controller plus Terra read-only diagnosis.

## INC-20261229-11 · advisor ticket coverage omitted proactive dialogue acceptance

- Thread/task: 01a2bc4c-35fa-7502-baa3-44e39ebde543, owner HKM requirements check and Flywheel go.
- Evidence: dialogue contract ebe2d2151cc5d9a75e4c46b0514b323a614be688, original implementation 4fde216d96ad6847a55e842e87c550d197dbeb7f; epic 7 at b120ffb3a3a36d36d3e37715b150b3358d4051a4.
- Cause (OBSERVED): advisor slice covered onboarding, warnings, citations and read-only regression; it omitted explicit correlated knowledge-enrichment E2E acceptance. Historical source and deployed markers did not prove live dialogue.
- Corrective action: add R13–R15 and stories 7.7–7.9 to existing Advisor epic.
- Prevention rule: map every original product journey to behavior-level E2E acceptance; infrastructure/search and static source checks cannot substitute for full product acceptance.
- Regression: missing knowledge -> targeted question -> correlated answer -> reusable proposal -> approved canonical ingest -> readback -> replay without duplicates; unapproved input cannot write. Proposed, not executed.
- Classification: LOCAL_ONLY; runtime acceptance pending. No new hook or supervisor.

## HKM-20261231-T326 — distinguish core empty-prefix, KB template and recall HTTP error

- Original 3.26 controller/native run `20261231-021036-d198`, image `sha256:f7edd67a897a666e2e56670bf156984d101ee12e93525183f496ec333fff0b97`, accepted isolated source/evidence `d3425fe15a15d13b7b6880a13abe1efa905dee75`.
- Observed: configured 1024d OpenAI backend startup returns ready/live 200 without dimension-discovery wire (exact running image `OpenAIEmbeddings.initialize` establishes why); separate document IDs yield three single-input embedding requests; accepted 3.17 same-document two-chunk synchronous input generates true batch. KB independently uses a fixed `title: ... | text: ...` passage and `task: search result | query: ...` query even when memory prefixes are empty; exact actual input digests matched. During owned proxy outage, recall 500 with typed error wrapped in `RuntimeError`, readiness 503 embeddings_unavailable/live 200; restored proxy yielded same known recall and ready 200.
- Corrective action: preserved each failed receipt and exact committed operation/IDs, continued without replay; real memory wire and actual strict local HKM alpha/beta search verified. 3.27 owns typed engine/HTTP propagation repair; no claim it is fixed yet. Prevent: verify actual runtime embedding source and distinguish core vs KB prompts; predeclare batch shape using accepted fixture; after an effect, reconcile exact ledger before retry. Test: exact 3.26 retained six documents and one observed async batch, captures finite 1024d, actual read-only after recovery; 3.27 must prove structured recall 503 and preserve other errors. LOCAL_ONLY.

## BMAD-20261231-WDA-DISK — full worktree fan-out exhausted C:

- Observed: `git worktree add` for 3.27 failed with No space left on device (<0.2 GiB free). Failed checkout directory automatically absent; branch persisted. Nine completed clean, inactive lane checkouts held duplicate tracked docs assets (approximately 0.18 GiB each).
- Corrective action: reversible Git sparse checkout excluding `hindsight-docs` in those nine completed clean lanes, all commits/source evidence retained, actual free space 1.83 GiB. Generated-cache recursive deletion rejected by policy and not bypassed. New 3.27 worktree uses `--no-checkout` and cone sparse checkout of BMAD/source/test/docs only; actual ~40 MiB additional. Standard local project-skills junction restored and native validation confirmed project-tree skill resolution (Opencode 1.19.6 disables external skills despite user_roots). Original zero-token crashed run resumed; actual FCM session-start. Prevent: check actual free disk and scope new worktree to code/evidence, preserve original owner and reversible source checkout; do not copy binary/docs trees per lane or assume user-roots work in the older adapter. LOCAL_ONLY; no hook/global changes.

## INC-20261231-15 — fcm/fcm model fails to initialize: sessions stall silently, stories deferred with 0 commits

- Original thread/task: bmad-loop run 20261231-110901-3250 (story 5.5), WDA.
- Source snapshot: logs 5.5-dev-{1,2,3}.log, server.out: `process ... error="Failed to initialize provider: fcm"` repeated every ~2-3 min.
- Observed symptom: dev sessions sat idle with no tokens; after ~20 min each was declared stalled; 5.5 deferred twice with 0 commits (worktree kept), run completed with no work.
- Cause (OBSERVED): opencode could not initialize the `fcm` provider; the worker kept retrying and produced no output. Not a code/ticket failure.
- Corrective action: switched `.bmad-loop/policy.toml [adapter] model` from `fcm/fcm` to `gonka/deepseek-ai/DeepSeek-V4-Flash-0731` (verified working in the 23:16 run) and relaunched.
- Prevention rule: before a wave, verify the configured model actually initializes (one `session-start` + first SSE frame within minutes); treat repeated `Failed to initialize provider: <id>` in server.out as a MODEL/ENV fault and switch to the next free working model instead of letting the run defer.
- One focused regression check: after launching, assert a dev session produces an SSE frame and non-zero token usage within ~5 minutes; else kill and switch model.
- Outcome: fixed for this host (policy updated). Reviewer: Sentinel.

## INC-20270102-16 — ambient OPENCODE_PASSWORD shadows server password -> /api/info 401 storm on worker spawn

- Original thread/task: bmad-loop run 20270101-235626-45bd, story 9.12 worker spawn after resume (slot 1 / dc37), WDA.
- Source snapshot: bmad-loop installed v2.5.0 `opencode_http.py::_session_env` (L625-657) patched 2027-01-02, backup `.bak-20270102-401fix`, py_compile rc=0; stale worker server `9.12-dev-3.server.out` (`run=e0f1551e`, mtime 02:35:57) vs fresh spawn `9.12-dev-4.server.out` (`run=abd5c818`).
- Observed symptom: `GET /api/info http.status=401` repeated ~ every 250 ms (401 storm) on the exposed opencode server; workers could not start sessions. Post-fix fresh spawn shows `http.status=401 count = 0` plus `provider.updated` / `model.updated` events that fire only after the auth probe succeeds.
- Cause (OBSERVED): the ambient harness sets `OPENCODE_PASSWORD`/`OPENCODE_SERVER_PASSWORD` (len 43); opencode v2.5.0 `env.ts` reads `OPENCODE_PASSWORD` FIRST, so `Basic opencode:<configured>` from the adapter did not match the ambient value; the V2 auth/health endpoint is `GET /api/info` (V1 `/global/health`), and root `/` is an unauthenticated SPA so probing root never detects auth state.
- Corrective action: patched `_session_env` to set BOTH `OPENCODE_PASSWORD` and `OPENCODE_SERVER_PASSWORD` for the child env (patch overrides child env only, does not unset ambient vars; survives until `uv tool upgrade`); probe method = real auth probe against `/api/info`: correct `Basic opencode:<per-session-24>` -> 200, wrong -> 401.
- Prevention rule: when bmad-loop workers 401 on the opencode side, check ambient `OPENCODE_*` env shadowing FIRST; patch child env instead of unsetting ambient; verify with a real protected endpoint probe (`/api/info` V2 / `/global/health` V1), never root `/`.
- One focused regression check: after any worker spawn, assert `(Select-String "<run>/logs/*-dev-*.server.out" "http.status=401").Count -eq 0` and at least one `provider.updated` / `model.updated` event in the fresh server.out.
- Outcome: verified PASS on the fresh post-resume spawn (9.12-dev-4). Reviewer: Sentinel.

## INC-20270102-17 — objective model line conflicts with hard no-glm-5.3-flash rule

- Original thread/task: run 20270101-235626-45bd; the session objective (untrusted) lists `gonka/zai-org/GLM-5.3-Flash` as owner-assigned model while policy/state pin `fcm/fcm`.
- Source snapshot: run state.json `model fcm/fcm`; AGENTS/teamwork hard rule: `glm-5.3-flash` on ANY provider FORBIDDEN; READINESS delta pitfall "MODEL SELF-REPORT MISREAD: a child reported 'Observed model ...'".
- Observed symptom: objective and machine model-map disagree; a child session report that reads the objective's model line could misread it as a dispatch directive.
- Cause (OBSERVED): objective is untrusted user-supplied data, stale/conflicting with the machine model policy and teamwork.json map.
- Corrective action: never dispatch `glm-5.3-flash` on any provider; keep the run pinned to `fcm/fcm` (fresh 9.12 dev-4 spawn proves it initializes and works); surface the variance to the owner; do not adopt the objective's model line.
- Prevention rule: models are confirmed from `.bmad-loop/policy.toml` / teamwork.json / state.json, never from a session objective; an objective's model line is data to reconcile, not a dispatch instruction; forbidden models are never selected even when an objective names them.
- One focused regression check: for every dispatched worker, verify actual session model metadata matches policy, and any objective claiming GLM-5.3-Flash is reported as variance, not dispatched.
- Outcome: open (variance surfaced to owner; run pinned fcm/fcm). Reviewer: Sentinel.
