---
title: "Verify the deployed API readiness and retry markers"
ticket: 1
status: blocked
baseline_revision: a6d7eb5aab3781dab8fdc4498d4b4189e4737a7e
route: oneshot
operator_actions:
  - "Build and deploy a staging/production API image from accepted PR #6 head 6d9814a4cd507971e9c82b24d0181f75391b97e3 via Coolify, so the deployed api/http.py and engine/memory_engine.py byte-hashes match PR #6 source."
  - "After that deploy, re-run the 3.1 read-only verification (same checks recorded in the receipt) to demonstrate lineage — all five file hashes equal and the revision label resolves to PR #6 head — and record a PASS in _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.1-api-markers.json."
  - "Capture a live /health/ready 503 with reason embeddings_unavailable on the deployed digest during the next embeddings outage (or a controlled one) to bind the readiness-degradation path to a digest for the record."
blocked_at: "2026-12-29"
blocked_reason: "awaiting operator: Build and deploy a staging/production API image from accepted PR #6 head 6d9814a4cd507971e9c82b24d0181f75391b97e3 via Coolify, so the deployed api/http.py and engine/memory_engine.py byte-hashes match PR #6 source.; After that deploy, re-run the 3.1 read-only verification (same checks recorded in the receipt) to demonstrate lineage — all five file hashes equal and the revision label resolves to PR #6 head — and record a PASS in _bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.1-api-markers.json.; Capture a live /health/ready 503 with reason embeddings_unavailable on the deployed digest during the next embeddings outage (or a controlled one) to bind the readiness-degradation path to a digest for the record."
---

## Auto Run Result

Status: awaiting-operator

- **route:** oneshot; **review:** none; no subagents spawned (per invocation).
- **What was completed:** read-only verification of the deployed API image, PR #6 source, and production health evidence; receipt updated and staged (`_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/receipts/3.1-api-markers.json`, prior observation preserved at commit `21581a37fc`).
- **Verdict:** FAIL_LINEAGE — markers PASS (9/9 byte-identical AST marker hashes vs PR #6 head), health LIVE 200 + READY 200 healthy (embeddings recovered; 503 `embeddings_unavailable` previously observed on prior image and marker-proven on this one). Deployed image (digest `sha256:9003115a0b6a...`, tag `gonka30-20261228`, created 2026-12-28T16:16Z) still carries revision label `eb1bcb4ec...` which is **70 commits behind** accepted PR #6 head `6d9814a4c...`; `api/http.py` and `engine/memory_engine.py` deployed bytes diverge from PR #6 source.
- **Production writes:** none (no Compose edit, no restart, no Coolify change, no HKM, no push/merge).
- **Owed (human/Coolify operator):** see `operator_actions` above — credentials/deploy rights and a live-outage observation are outside the ticket's read-only scope.
