# QA bank runner (prepared only - not executed)

One-command isolation E2E against QA bank `km-qa-20261208-02-memory` on the pilot KM container.

- Deploy: copy `run-qa-e2e.sh` to `/var/tmp/km-qa-e2e/` on the VPS (vps190); needs docker access to `hindsight-project-stargrad-knowledge-manager-1`.
- Run: `/var/tmp/km-qa-e2e/run-qa-e2e.sh [--keep]` - `--keep` leaves the bank, default deletes it.
- Dry run: `run-qa-e2e.sh --dry-run` - prints every docker exec/curl command (token stays as `$HINDSIGHT_API_TENANT_API_KEY`), executes nothing, writes no report, does not arm the cleanup trap, exits 0. Needs only bash: no docker, container or token.
- Token: read inside the container (`$HINDSIGHT_API_TENANT_API_KEY`), never printed.
- Writes: bank create, 2 sentinel facts, optional bank delete. Nothing outside the QA bank.
- Exit 0 only if mandatory checks pass; WARN / EXPECTED-GAP are reported but do not fail.
- Report: `/var/tmp/km-qa-e2e/report-<ts>.json` plus raw responses in `responses-<ts>/`.
- Local status: `bash -n` and `--dry-run` verified locally on WDA (Git bash); full run not executed locally, not uploaded.
