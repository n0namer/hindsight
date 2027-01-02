---
title: "BMAD 7.11 - Local Onboarding Survey and Inventory-Checked Setup Checklist Contract"
ticket: "11"
delivered_by: "fcm"
delivered_at: "2026-12-31T01:10:00+03:00"
status: "done"
kanban_task: "t_27238299"
branch: "bmad/fcm-parallel-7-11-20261231"
commits:
  - hash: "f6e2ec62be"
    message: "e: LocalInterfaceConfiguration: local-onboarding-survey.ts + tests (26/26 passing)"
  - hash: "9f295a27fc"
    message: "docs: update plan status to done"
hkm_pinned_commit: "14d1b2da59ea11d41abdf3235cf85bffc2474178"
tests: "26/26 passed"
test_command: "vitest run --config vitest.config.cjs"
test_runner: "C:\\Users\\USER\\AppData\\Local\\hermes\\hermes-agent\\apps\\shared\\node_modules\\.bin\\vitest.cmd"
output_dir: "_bmad-output/initiative-hindsight-trust/tickets/epic-km-advisor/parallel-delivery/11/"
files_delivered:
  - local-onboarding-survey.ts
  - local-onboarding-survey.test.ts
  - vitest.config.cjs
detection_paths: 6
  - "empty projectSlug → asking"
  - "empty owners → asking"
  - "approvedBankIds empty → asking"
  - "approved bank not in inventory (both banks present) → checklist + warning"
  - "no inventoryEvidence → checklist + inventory-missing warning"
  - "both banks present → checklist with populated fields + SCREAMING_SNAKE env vars"
integration_deferred_to: "ticket-7.2 (local-advisor.ts under identity gate)"
---
