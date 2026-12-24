# hkm --bank-id fail-closed patch

File: `C:\Users\USER\.agents\scripts\hkm_cli.js`
Backup: `hkm_cli.js.bak-bankid-20261222-163721` (same directory)

## Diff size
`git diff --no-index --stat` vs backup: **15 insertions(+), 0 deletions** (1 file changed).

Change: `--bank-id` / `--bank` supplied for any command other than `operation` now prints
`ERROR: --bank-id is only supported by 'operation'; writes are routed by Manager`
and exits 2, instead of being silently ignored. `operation` path untouched.

## Tests
- `preview --bank-id hermes --content test --source-type user-instruction` -> exit 2, message above.
- `preview --bank hermes ...` -> exit 2, message above.
- `inventory --bank-id hermes` -> exit 2, message above.
- `inventory` (no bank flag) -> exit 0, normal inventory JSON.
- `operation --bank-id 00000000-0000-0000-0000-000000000000 --operation-id bogus-op`:
  - before (backup): `ERROR: Manager tool failed: Hindsight API 400: Invalid operation_id format: bogus-op`, exit 1
  - after: identical message, exit 1 (no crash)
