# Recovery report — ticket 3.5 artifact

Self-contained artifact for ticket 3.5 (epic-durability-recovery, R3): the recovery report
counts operations by a **verified terminal fact** (`retry_completed` = ops whose
terminal status is observed as `completed` in the durable record), never by HTTP 200.

## Reading order

1. **[recovery-report-contract.md](recovery-report-contract.md)** — authoritative definitions: snapshot format, operation entry schema, the three bucket rules, bucket precedence, invariants, and poller terminal semantics. The source of truth for all other files.
2. **[check_recovery_report.py](check_recovery_report.py)** — executed by CI or locally to verify a snapshot against its recorded expected block. Pure stdlib; one positional argument: the snapshot JSON path.
3. **[samples/](samples/)** — fixtures that exercise the contract:
   - `sample_recovery_terminal.json` — canonical positive fixture derived from the accepted 3.18 receipt (`run_id 1798483575-35313`). Contains the fact-verified `completed` op from 3.18 (id `0bb5d969...`) plus a fact-verified `failed` op and a synthetic fabricated-200-with-incomplete op. Exercises all three buckets.
   - `sample_recovery_200_not_terminal.json` — synthetic negative fixture. Every operation returns a 2xx accept and has no verified terminal completion. `retry_completed == 0`; all three ops land in `http200_not_completed`. Proves that "200" alone is never counted as completion.
   - `expected_output.txt` — captured PASS output from `check_recovery_report.py` against `sample_recovery_terminal.json`.

## Verification commands

```powershell
# Canonical terminal fixture — expected PASS (exit 0)
python parallel-delivery/5/check_recovery_report.py parallel-delivery/5/samples/sample_recovery_terminal.json

# Negative 200-not-terminal fixture — expected PASS (exit 0)
python parallel-delivery/5/check_recovery_report.py parallel-delivery/5/samples/sample_recovery_200_not_terminal.json

# Mutated-negative: fabricated op forced into retry_completed — expected FAIL (exit 1)
# Mutates the canonical expected count from 1 to 2 (observed 1 != recorded 2)
$tmp = Join-Path $env:TEMP 'mutated_count.json'
python -c "import json,os; d=json.load(open('parallel-delivery/5/samples/sample_recovery_terminal.json')); d['expected']['retry_completed']['count']=2; json.dump(d,open(os.path.join(os.environ['TEMP'],'mutated_count.json'),'w'),indent=2)"
python parallel-delivery/5/check_recovery_report.py $tmp  # exit 1

# Syntax check
python -m py_compile parallel-delivery/5/check_recovery_report.py
```

## What was not changed

- No `hindsight-api-slim` source modified.
- No receipts modified (the accepted 3.18 receipt and its verifier addendum are read-only source values; no receipt file is written or edited).
- No production metrics or poller behavior changed.
- Only new files under `parallel-delivery/5/`: the contract doc, the check script, and the three fixture files described above.
