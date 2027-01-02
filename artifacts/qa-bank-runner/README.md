# QA bank runner (prepared only - not executed)

Two-bank isolation + fan-out E2E against the Q/A banks `km-qa-20261208-02-memory`
(primary) and `km-qa-20261208-02-b` (recall-additional) on the pilot KM container
`hindsight-project-stargrad-knowledge-manager-1` (vps190). Verifies that every
fanned-out fact returned by the deployed Knowledge Manager carries the full
per-fact provenance envelope: `bank_id`, `document_id`, `occurred_start`, `type`,
and (`source_facts` or `proof_count`) - and that a fact missing any envelope field
is excluded and reported, never returned bare.

## Local modes (any machine, no docker/container/token)

- Syntax: `bash -n run-qa-e2e.sh` - must exit 0.
- Dry run: `run-qa-e2e.sh --dry-run` - prints every docker exec/curl command for
  both banks (token shown only as `$HINDSIGHT_API_TENANT_API_KEY`), fan-out +
  stripped-field steps print `PLAN`, executes nothing, writes no report, does not
  arm the cleanup trap, exits 0.
- Pure envelope check: `run-qa-e2e.sh --assert-envelope <body-file.json>` - reads
  a recall response body and verifies every `results[]` item carries the envelope
  plus the stripped-field marker rule:
  - item missing any envelope field -> `ENVELOPE FAIL <id>` (nonzero exit),
  - marker item missing any envelope field -> also `STRIP FAIL <id>` leaked-bare,
  - marker absent from results -> `STRIP PASS` "excluded and reported",
  - marker present with a complete envelope -> `STRIP INFO` (informational).
  One line per verdict; exit 0 only when nothing was FAIL. The same logic is what
  the live flow runs on `responses-<ts>/fanout.json`.
- Pure record check: `run-qa-e2e.sh --record-check <body-file.json> '<ids>'` -
  reads a response body, computes its SHA-256, and records one `SCENARIO` row from
  the ids passed, proving the per-scenario SHA/ID recording behind the five-scenario
  suite. Exit 0 only when a SHA-256 is computed and the row is printed.

## Stripped-field fixture marker

The live flow seeds a sentinel containing the documented marker text
`hindsight-km-qa-strip-marker-20261208` (override: `KM_QA_STRIP_MARKER`, second
bank override: `KM_QA_BANK2`) into the recall-additional bank, then runs the
envelope assertion on the fan-out result. Presence-in-results is the surface:
excluded = PASS (the KM dropped and reported it), present-with-full-envelope =
informational WARN, present-bare = leaked FAIL.

## Step ids

- `BANK`, `BANK2` - bank ensure (2 Q/A banks, never production).
- `SEED:*` - sentinels (SG in primary, NU + marker in additional), each per bank.
- `OP:*`, `READBACK`, `R1-untagged`..`R5-domain` - existing single-bank checks,
  now parametrized per bank where relevant.
- `FANOUT` - fan-out recall naming `recall_additional_banks: ["<additional>"]`.
  The exact request field name is OQ2 (operator-owned); a rejected request shape
  records `MANUAL` with the body saved, never a fabricated `PASS`.
- `ENV-ALL` - envelope completeness on every `results[]` item; any bare item names
  its id and FAILs.
- `STRIP-1` - stripped-field marker rule on the same fan-out result.
- `S1`..`S5` - the five PRD acceptance scenarios, recorded as a suite with
  per-scenario ids and the SHA-256 of each response (see below).
- `CLEANUP`, `CLEANUP2` - delete + post-delete probe for both banks.

## Five PRD acceptance scenarios (recorded suite)

Ticket 9.12 runs the five PRD `Acceptance Scenarios` as ONE recorded suite. The
report's `scenarios[]` holds one entry per scenario with `{id, name, verdict,
sha256, ids, detail}` where `sha256` is the SHA-256 of the scenario's response(s)
and `ids` the returned memory/fact/document ids. A red scenario (`FAIL`) stops the
run and is reported with its evidence; `MANUAL` steps are operator-owned and never
a fabricated `PASS`.

1. `S1` multi-project isolation (both directions) - A-scoped recall returns only A
   ids, B-scoped only B ids, no cross leak. Checked in-repo against the two Q/A
   banks.
2. `S2` guest denial - an unauthenticated call is refused 401/403 (checked in-repo
   via a bogus bearer). The "never lands in `hermes`" readback and "guest sees only
   its `guest-<slug>` bank" halves need the identity-gated guest token -> operator.
3. `S3` owner fan-out with per-fact provenance - the `FANOUT`/`ENV-ALL`/`STRIP-1`
   checks. Guest fan-out denied needs the guest token -> operator (OQ2).
4. `S4` no caller-chosen bank - a call naming a foreign/nonexistent bank is
   refused/overridden and no bank is created for a new project slug. Registry
   policy + bank-list introspection live on the deployed KM -> operator.
5. `S5` trust-domain creation - an owner-confirmed guest registry entry creates
   `guest-<slug>` on first write; an ordinary project creates only a tag ->
   operator.

## Writes

Bank create (both Q/A banks), 3 sentinel facts, optional bank delete. Nothing
outside `km-qa-*`. Token: read inside the container (`$HINDSIGHT_API_TENANT_API_KEY`),
never printed.

## Operator run on the VPS (vps190) - live, owner-gated

1. Copy `run-qa-e2e.sh` to `/var/tmp/km-qa-e2e/` on the VPS.
2. Ensure docker access to `hindsight-project-stargrad-knowledge-manager-1` and an
   owner-gated token present inside the container as `$HINDSIGHT_API_TENANT_API_KEY`.
3. Run `/var/tmp/km-qa-e2e/run-qa-e2e.sh [--keep]` (`--keep` leaves both banks).
4. Return the report `/var/tmp/km-qa-e2e/report-<ts>.json` plus
   `responses-<ts>/` (especially `fanout.json`) as evidence. A fan-out item missing
   any envelope field is reported `ENV-ALL FAIL` with its id; a stripped-field
   marker fact excluded from the result is reported `STRIP-1 PASS`.

## Reporting

Report: `/var/tmp/km-qa-e2e/report-<ts>.json` (schema `run`, `generatedAt`,
`container`, `api`, `bank`, `bank2`, `keep`, `failures`, `manual`, `steps[]`) plus
raw responses in `responses-<ts>/`. Exit 0 only if mandatory checks pass; WARN /
EXPECTED-GAP / MANUAL are reported but MANUAL only blocks the `RESULT PASS` verdict.

## Local status

`bash -n`, `--dry-run`, `--record-check`, and `--assert-envelope` verified locally
(against local fixtures). Full live run not executed locally, not uploaded - it is
the operator's step above.
