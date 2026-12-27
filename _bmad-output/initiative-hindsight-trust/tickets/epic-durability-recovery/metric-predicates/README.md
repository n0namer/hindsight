# metric-predicates (ticket 3.6 · epic-durability-recovery · R4)

Reading order:

1. `queue-metric-predicates.md` — the **single authoritative definition** of the
   three queue metrics (`pending_operations`, `pending_consolidation`,
   `eligible_source_memories`), each with its exact predicate, source query,
   cache age, snapshot scope, and the gate(s) that read it. States explicitly
   that no gate combines two metrics (recon #1065).
2. `check_metric_predicates.py` — pure-stdlib check that runs the three
   predicates over a timestamped snapshot and asserts the recorded numbers, plus
   single-metric-per-gate. Run: `python check_metric_predicates.py samples/sample_snapshot.json`.
3. `samples/sample_snapshot.json` — timestamped fixture mirroring the recon
   #1065 numbers (2706 / 2685 / 1416) + the gates table; reproduces them bit for
   bit. `samples/expected_output.txt` — its captured PASS run.

Verification notes (2026-12-27):

- `python check_metric_predicates.py samples\sample_snapshot.json` → PASS
  (2706 / 2685 / 1416, exit 0), see `samples/expected_output.txt`.
- A fabricated combined-metric gate fails (`metric: ["pending_operations",
  "pending_consolidation"]` → exit 1, "single-metric-per-gate violations").
- A drifted recorded number fails (`pending_operations: 999` → exit 1).
- Live gates confirmed one-metric-each: `hindsight_api/alert_thresholds.py`
  `ALL_ALERTS` → `hindsight_async_operations` (x2, different status selectors),
  `probe_success`; `monitoring/alerts/alerts.yml` exprs each reference exactly
  one metric family.

Not modified: `hindsight_api/metrics.py`, `alert_thresholds.py`, `alerts.yml`,
`alert-thresholds.md` (owned by epic-ops-observability). No API/source behavior
change here — this ticket defines the predicates and gate names only.
