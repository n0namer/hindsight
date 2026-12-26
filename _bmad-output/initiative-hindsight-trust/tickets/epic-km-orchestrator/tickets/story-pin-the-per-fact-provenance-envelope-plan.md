---
title: "Pin the per-fact provenance envelope"
type: 'feature'
ticket: 13
created: '2026-12-26'
status: blocked
baseline_revision: '2f47770574ded5d55f422b128131bb2561fb969c'
route: 'full'
route_source: 'auto'
risk: 'medium'
review: 'quick'
review_source: 'pinned'
lenses_ran: ['quick']
review_loop_iteration: 0
followup_review_recommended: true
context: ["artifacts/qa-bank-runner/run-qa-e2e.sh", "artifacts/qa-bank-runner/README.md"]
warnings: []
deferred: []
operator_actions:
  - >-
    Copy artifacts/qa-bank-runner/run-qa-e2e.sh to /var/tmp/km-qa-e2e/ on vps190 and ensure
    the KM container hindsight-project-stargrad-knowledge-manager-1 is running with docker access.
  - >-
    Ensure the owner-gated token is present inside the container as $HINDSIGHT_API_TENANT_API_KEY
    (read from the container; never printed or copied into a chat).
  - >-
    Run /var/tmp/km-qa-e2e/run-qa-e2e.sh --keep (or default) against the deployed KM so the
    two-bank fan-out seeds, recall_additional_banks fan-out, envelope assertion and stripped-field
    marker check execute for real against km-qa-20261208-02-memory and km-qa-20261208-02-b.
  - >-
    Return the report /var/tmp/km-qa-e2e/report-<ts>.json plus responses-<ts>/ (especially
    fanout.json) as evidence; a fan-out item missing any envelope field must be reported
    ENV-ALL FAIL with its id, and a stripped-field marker fact excluded from the result must be
    reported STRIP-1 PASS — otherwise the deployed KM does not yet satisfy the per-fact provenance
    envelope contract and follow-up work is owed.
blocked_at: "2026-12-26"
blocked_reason: "awaiting operator: Copy artifacts/qa-bank-runner/run-qa-e2e.sh to /var/tmp/km-qa-e2e/ on vps190 and ensure the KM container hindsight-project-stargrad-knowledge-manager-1 is running with docker access.; Ensure the owner-gated token is present inside the container as $HINDSIGHT_API_TENANT_API_KEY (read from the container; never printed or copied into a chat).; Run /var/tmp/km-qa-e2e/run-qa-e2e.sh --keep (or default) against the deployed KM so the two-bank fan-out seeds, recall_additional_banks fan-out, envelope assertion and stripped-field marker check execute for real against km-qa-20261208-02-memory and km-qa-20261208-02-b.; Return the report /var/tmp/km-qa-e2e/report-<ts>.json plus responses-<ts>/ (especially fanout.json) as evidence; a fan-out item missing any envelope field must be reported ENV-ALL FAIL with its id, and a stripped-field marker fact excluded from the result must be reported STRIP-1 PASS — otherwise the deployed KM does not yet satisfy the per-fact provenance envelope contract and follow-up work is owed."
---

<intent-contract>

## Intent

**Problem:** The deployed Knowledge Manager (`hindsight-project-stargrad-knowledge-manager-1`, vps190) fans out an owner read across allowed banks; every fanned-out fact must carry a fixed provenance envelope — `bank_id`, `document_id` (source.ref), `occurred_at` (occurred_start), `fact_type` and `source_facts`/`proof_count` — passed through KM unchanged, and a fact missing any envelope field must be dropped from the result and reported, never returned bare. The in-repo QA harness `artifacts/qa-bank-runner/run-qa-e2e.sh` today covers only single-QA-bank isolation and cannot yet verify this.

**Approach:** Extend `run-qa-e2e.sh` into a two-bank, fan-out-aware harness: add a second QA bank (`km-qa-*`, guarded), seed sentinels in both, issue a fan-out recall via `recall_additional_banks`, assert every returned fact carries the full envelope, and add a stripped-field fixture check that a bare-envelope fact is excluded and reported rather than returned. The live run itself stays operator-owned (vps190 docker + deployed KM + owner-gated token), enumerated under `operator_actions:` in the final plan; everything the agent can do in-repo is implemented, verified locally (`bash -n`, `--dry-run`), and committed.

## Boundaries & Constraints

**Always:**
- Keep the existing single-bank isolation steps, report JSON schema (`steps[]` + `failures`/`manual` counts), `--keep`/`--dry-run` flags, cleanup trap, and the `km-qa-*`-only guard working unchanged for the current bank.
- The fan-out recall must target only the two Q/A `km-qa-*` banks; every `http_call` path stays inside those two banks (extend the existing path guard, never widen it to production banks).
- The bearer token stays `$HINDSIGHT_API_TENANT_API_KEY` inside the container; never printed. Dry-run must print nothing sensitive.
- Both new assertions report per-`step()` exactly like existing checks: PASS/FAIL/WARN/MANUAL with saved response bodies, so the human operator can read back what happened per assertion.
- The envelope/stripped-field assertion logic must be a local pure function over a response JSON body, exposed as `run-qa-e2e.sh --assert-envelope <body-file.json>` (no docker/container needed), so the logic is provable locally against example bodies — the live KM run stays operator-owned but the logic is not.

**Never:**
- Do not touch Hindsight/KM production code — the KM is a deployed service outside this repo; there is no in-repo KM implementation to change.
- Do not invent or assert the exact fan-out request field name at the API level: `recall_additional_banks` naming is OQ2 (open), so the harness sends a documented request body and, if the deployed KM rejects the request shape, records `MANUAL` with the saved body — never a fabricated PASS.
- Do not make the acceptance depend on a real two-bank run this session (no VPS/docker/KM/token access); the harness + local verification are the deliverable, the live run is `operator_actions`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| TWO_BANK_FANOUT_OK | Complete-body JSON fixture (`--assert-envelope`) | Every `results[]` item carries `bank_id`, `document_id`, `occurred_start`, `type`, and (`source_facts` or `proof_count`) → each reported complete; exit 0 | Deployed KM refuses the request shape → step `MANUAL` with body saved (same `case` pattern as `seed_one`'s refusal branch); never a fabricated PASS |
| STRIPPED_FIELD_ABSENT | Body JSON without the marker text (`--assert-envelope`) | Marker absent from results → "excluded and reported" PASS; exit 0 | No error |
| STRIPPED_FIELD_LEAK | Body JSON with a marker item missing an envelope field (`--assert-envelope`) | Nonzero exit; item id named; marker flagged leaked-bare | Reported as FAIL |
| BARE_ITEM | Body JSON with an item missing `bank_id` (`--assert-envelope`) | Nonzero exit; offending item's id named | Reported as FAIL |
| DRY_RUN | `--dry-run` on any machine | Prints every docker/curl command for both banks; token as `$HINDSIGHT_API_TENANT_API_KEY`; new steps print `PLAN`; no side effects; exits 0; no report written | All new steps return `PLAN` status, never touch containers |

</intent-contract>

## Code Map

- `artifacts/qa-bank-runner/run-qa-e2e.sh` — the single file to extend. It curls the deployed KM's API from inside the container (`API="${KM_API_URL:-http://api:8888}"`, container `C="${KM_CONTAINER:-hindsight-project-stargrad-knowledge-manager-1}"`). Key anchors: `TB="km-qa-20261208-02-memory"` at line 12; `http_call()` path guard at lines 94-97 restricts every path to `$TB` and must also admit a second `km-qa-*` bank; `seed_one()` at lines 167-185 hardcodes `$TB` and is reusable for a second bank by parameterizing the bank; the step/report/save_body/on_exit plumbing (lines 49-122) is unchanged and reused. Add the fan-out section after the existing R1-R5 read-only checks (line 273) and before cleanup (line 275).
- `artifacts/qa-bank-runner/README.md` — document the second bank, the fan-out + envelope steps, the stripped-field fixture, and the operator instructions.
- Reuse point (do not copy a new mechanism): the existing `count_ids`, `extract_ops`, `save_body`, `step`, and cleanup patterns are the house style for every new assertion.

## Tasks & Acceptance

**Execution:**
- [ ] `artifacts/qa-bank-runner/run-qa-e2e.sh` — add a second guarded QA bank (e.g. `TB2="${KM_QA_BANK2:-km-qa-20261208-02-b}"`), extend the `$TB`/`km-qa-*` guards and `http_call` path guard to both banks, and refuse production banks for both — so every call stays inside QA banks.
- [ ] `artifacts/qa-bank-runner/run-qa-e2e.sh` — generalize `seed_one()` to take a bank id and seed one sentinel in each bank; wait on both banks' operations like the existing op-wait loop.
- [ ] `artifacts/qa-bank-runner/run-qa-e2e.sh` — add a fan-out section: recall the primary bank with a documented body that names the second bank as a recall-additional bank (`recall_additional_banks`/`recallAdditionalBanks`), assert HTTP 200 and that every `results[]` item carries `bank_id`, `document_id`, `occurred_start`, `type`, and (`source_facts` or `proof_count`); any bare item → FAIL naming the id; a refused request shape → MANUAL with the body saved.
- [ ] `artifacts/qa-bank-runner/run-qa-e2e.sh` — add a local pure `--assert-envelope <body-file.json>` mode: parse the file's `results[]`, require the envelope fields on every item and the stripped-field marker rule (marker present bare → FAIL; marker absent → PASS "excluded and reported"); exit nonzero on FAIL, print one line per verdict. It must need no docker/container/token.
- [ ] `artifacts/qa-bank-runner/run-qa-e2e.sh` — add a stripped-field fixture check in the live flow using a documented marker text, reusing the same assertion logic as `--assert-envelope`.
- [ ] `artifacts/qa-bank-runner/README.md` — document the second bank, the new step ids (e.g. `FANOUT-*`, `ENV-*`, `STRIP-*`), the `--assert-envelope` mode, the fixture marker, and the operator run instructions (copy to `/var/tmp/km-qa-e2e/` on vps190, docker to the KM container, owner-gated token, return the report as evidence).

**Acceptance Criteria:**
- Given the harness on any machine without docker, when I run `bash -n artifacts/qa-bank-runner/run-qa-e2e.sh`, then it exits 0 with no syntax errors.
- Given the harness on any machine, when I run `artifacts/qa-bank-runner/run-qa-e2e.sh --dry-run`, then it exits 0, prints each docker/curl command for both banks with the token as `$HINDSIGHT_API_TENANT_API_KEY`, includes steps for the fan-out and stripped-field checks (status `PLAN`), writes no report, and lists no non-QA path.
- Given a response body JSON with an item carrying all envelope fields, when I run `run-qa-e2e.sh --assert-envelope <file.json>`, then it exits 0 and reports the item's envelope as complete.
- Given a response body JSON with an item missing `bank_id` and a bare stripped-marker item, when I run `run-qa-e2e.sh --assert-envelope <file.json>`, then it exits nonzero, names the offending item's id, and flags the marker as leaked-bare.
- Given the extended harness, when I read the code, then every new HTTP path targets only the two `km-qa-*` banks and the path guard refuses `hermes`/`hermes-knowledge` for both banks.
- Given the extended harness, when the operator runs it against the deployed KM with a seeded second bank, then a fan-out result item missing any envelope field is reported as FAIL with its id, and a stripped-field marker fact is excluded from the result and reported as PASS.

## Implementation Notes

## Plan Change Log

## Review Triage Log

### 2026-12-26 — Review pass
- verdicts: 7 findings — high 1, medium 4, low 2, false 0, maybe-false 0
- findings:
  - `[medium]` `[patch]` `--assert-envelope` mode runs `mkdir -p "$RESP_DIR"` (DRY=0) before the assert block, adding side effects / a writable-/var/tmp requirement to a pure local check — line 47 must skip mkdir when ASSERT_ENV is set.
  - `[medium]` `[patch]` `assert_envelope_file` treats empty/unreadable/malformed body as PASS ("NOTE 0 results items" + `STRIP PASS` + exit 0); helper errors are swallowed by `|| true` — a no-items/no-parse body must not yield a fabricated PASS.
  - `[high]` `[patch]` Live fan-out 200 branch never verifies the additional bank was consulted; a response with only primary-bank results produces ENV-ALL PASS + STRIP-1 PASS + RESULT PASS — contradicts "never a fabricated PASS".
  - `[medium]` `[patch]` `elem_has_field` accepts empty-string values and empty containers as satisfying envelope fields (`"bank_id": ""`, `[]`, `{}`) — empty provenance must count as missing.
  - `[low]` `[patch]` `--dry-run` emits `STEP READBACK PASS "sentinels visible in both banks"` for a check that never ran (rb1/rb2 forced to 1 under DRY) — must print PLAN (or nothing) under DRY, not a PASS.
  - `[low]` `[reject]` Crafted `KM_QA_BANK2` with path traversal could bypass the km-qa-* guard / http_call prefix guard — only real under adversarial env injection; operator already holds the token; strict-pattern fix adds a branch (more than a direct correction) and is unlikely to be met in everyday use.
  - `[medium]` `[patch]` Single shared `BANK_READY` set as soon as either PUT succeeds; flow continues with one bank missing and on_exit deletes both banks — track readiness per bank and scope cleanup to banks actually ensured.

### 2026-12-26 — Patches applied (review loopback, commit 3645719357)
- `[medium]` F1 mkdir side effect — line 47 now skips `mkdir -p "$RESP_DIR"` when ASSERT_ENV is set; assert mode has no filesystem side effects.
- `[medium]` F2 fabricated vacuous PASS — `assert_envelope_file` now FAILs ("cannot assert envelope") on unreadable files, awk parse errors, empty/malformed bodies, and missing/empty `results[]`; STRIPPED_FIELD_ABSENT with non-empty results still PASSes.
- `[high]` F3 never-a-fabricated-PASS — fan-out HTTP 200 branch now requires bank2 evidence (marker in results, a `bank_id == $TB2` item, or marker in a stripped/reported list); without it, `FANOUT MANUAL` + `STRIP-1 MANUAL` with body saved; STRIP-1 PASS only on observed bank2 evidence.
- `[medium]` F4 empty envelope values — `elem_has_field` now counts `""`, `[]`, `{}` as missing (requires non-empty string/container).
- `[low]` F5 dry-run READBACK — emits `STEP READBACK PLAN` instead of a fabricated PASS.
- `[medium]` F7 per-bank readiness — `TB1_READY`/`TB2_READY` replace shared flag; both banks required or abort (`BANKS FAIL`, exit 1); exit-trap cleanup only deletes banks ensured this run.

## Design Notes

The envelope assertions reuse the raw API response shape Hindsight already returns per recall result (`id`, `type`, `occurred_start`, `document_id`, `proof_count`, plus top-level `source_facts` for observations); the KM's added `bank_id` is the only field the harness cannot fabricate — it must be observed from the live fan-out result, which is why envelope completeness is asserted on every returned item and the request-shape field name stays operator-owned. The stripped-field fixture uses presence-in-results as the surface: excluded = PASS (the KM dropped and reported it), present-with-full-envelope = informational, present-bare = leaked (FAIL). Locally, `bash -n` proves syntax and `--dry-run` proves the two-bank flow without side effects; the live assertions are executed only when the operator runs the harness on the VPS.

## Verification

**Commands:**
- `bash -n artifacts/qa-bank-runner/run-qa-e2e.sh` -- expected: exit 0, no output
- `bash artifacts/qa-bank-runner/run-qa-e2e.sh --dry-run` -- expected: exit 0; every docker/curl line shown for both banks; token always printed as `$HINDSIGHT_API_TENANT_API_KEY`; no report file created; `RESULT DRY-RUN` line
- `bash artifacts/qa-bank-runner/run-qa-e2e.sh --assert-envelope <example-complete.json>` -- expected: exit 0, each item's envelope reported complete (fixture created under the system temp dir for the check)
- `bash artifacts/qa-bank-runner/run-qa-e2e.sh --assert-envelope <example-bare.json>` -- expected: nonzero exit, offending item's id named, marker flagged as leaked-bare (fixture created under the system temp dir for the check)

**Manual checks (if no CLI):**
- None; the commands above are the local proof. The live two-bank run against the deployed KM is the operator's step (enumerated in `operator_actions:` at finalize), not part of this session's verification.

## Auto Run Result

**Status: awaiting-operator** — every part an agent can do in this repo is complete, committed, and locally verified; the remaining acceptance steps require a human operator on vps190 (docker access to the deployed KM container, owner-gated token inside the container) and are enumerated under `operator_actions:` in the frontmatter. This status is not `blocked` and not `done` — the orchestrator marks the ticket done after its own verification.

**Summary of implemented change:** Extended the in-repo QA harness `artifacts/qa-bank-runner/run-qa-e2e.sh` from single-bank isolation into a two-bank, fan-out-aware E2E that pins the per-fact provenance envelope (`bank_id`, `document_id`, `occurred_start`, `type`, `source_facts`/`proof_count`). It adds a second guarded QA bank (`km-qa-20261208-02-b`), a documented fan-out recall naming `recall_additional_banks`, envelope-completeness and stripped-field-marker assertions (live flow + a pure local `--assert-envelope <body.json>` mode), per-bank readiness and cleanup scoping, and a README documenting step ids, the marker fixture, and the operator run.

**Files changed:**
- `artifacts/qa-bank-runner/run-qa-e2e.sh` — second guarded QA bank; generalized `seed_one` (per-bank send + stripped-marker sentinel); fan-out + envelope + marker sections (`FANOUT`/`ENV-ALL`/`STRIP-1`); pure local `--assert-envelope <body.json>`; per-bank readiness (`TB1_READY`/`TB2_READY`) and scoped cleanup; extended path guard refuses production paths for both banks.
- `artifacts/qa-bank-runner/README.md` — documents both banks, new step ids, the `--assert-envelope` mode, the fixture marker, and the vps190 operator instructions.
- Commits: `4fb2d1b0c3` (initial implementation) and `3645719357` (review loopback fixes).

**Review:** quick lens, 7 findings — 1 high, 4 medium, 2 low, 0 false, 0 maybe-false. All six routed findings patched and reverified; the one `low` finding (crafted `KM_QA_BANK2` path-traversal guard bypass) was rejected: only real under adversarial env injection, the operator already holds the token, and the strict-pattern fix adds a branch beyond a direct correction. No items deferred.

**Follow-up review recommendation: true** — one `high` patched entry on this first pass. The unverified risk it names: the live two-bank fan-out against the deployed KM has not actually executed in this session, so the deployed KM's real envelope behavior (and whether it honors/ignores `recall_additional_banks`) is not yet proven; the operator run under `operator_actions:` settles it.

**Verification performed (all passed locally, WSL bash, no docker used):**
- `bash -n artifacts/qa-bank-runner/run-qa-e2e.sh` → exit 0, no syntax errors.
- `bash artifacts/qa-bank-runner/run-qa-e2e.sh --dry-run` → exit 0; docker/curl printed for **both** banks; token always literal `$HINDSIGHT_API_TENANT_API_KEY` (17 auth lines, no real token); `FANOUT`/`ENV-ALL`/`STRIP-1` and `READBACK` = `PLAN`; no report or `responses-*` dir written; URL scan confirms all paths inside the two `km-qa-*` banks (no non-QA path).
- `--assert-envelope complete` → exit 0, each item reported envelope-complete.
- `--assert-envelope bare/leak` → exit 1, offending id (`fact-missing-bank`) named, marker flagged leaked-bare.
- `--assert-envelope` no-marker → exit 0, `STRIP PASS excluded`.
- Patch-introduced failure modes → empty `results[]` exit 1, malformed body exit 1, missing `results` key exit 1, empty-string envelope fields exit 1 with id named, missing file REFUSED exit 2.
- Assert mode leaves no `/var/tmp/km-qa-e2e` side effects; dry-run leaves no report.
- Matrix audit: all 5 I/O & Edge-Case rows covered by a passing local test; the MANUAL refusal/evidence branches are code-visible and operator-owned.

**Residual risks:**
- The live two-bank run against the deployed KM on vps190 was not executed (no VPS/docker/KM/owner-token access this session) — this is the operator-owned step (`operator_actions:`), and the harness records `MANUAL` with the saved body rather than a fabricated PASS if the request shape or fan-out evidence is not observed.
- The pure parser is a brace/string-aware JSON walker scoped to a root-object recall response with a top-level `results` array (matches the KM shape and fixtures); it is not a general JSON parser.
- Repo hygiene: `core.autocrlf=true` may re-CRLF these files on a future checkout, which would break `bash -n` on Linux; not addressed here (out of scope).
