# HKM investigation (WDA) — 2026-12-31

Continuation of Codex thread 01a2bc4c (Graphify/ArchSteer → fallback to local Hindsight + skills).
FCM is an opencode model provider (`fcm/fcm`), not a CLI; semantic scan done locally.

## Evidence gathered
- ArchSteer (read-only, fresh): repo hindsight-knowledge-manager, 18 components, layers=[], conformance 91.7, drift 8.3, 14 open violations. Target: migrate Express + raw SQL controllers to Next.js route handlers + repository pattern.
- Git log: latest are auto-sync snapshots; recent fixes: strict project tag scope on retrieval paths; safer cross-domain capture + bounded reflection.
- Docs: brief.md (product), MEMORY_POLICY.md (one shared bank `hermes`; `hermes-knowledge` read-only), OPERATIONS.md (topology: MCPHub → Manager → Hindsight; release: npm ci/test/build), AGENT_MEMORY_WORKFLOW.md.
- HKM search (hermes bank): incident ERR-2026-12-29-003 (MCP fan-out resource exhaustion; mitigation proposed, not deployed); registry via regtool MCP is read-only.
- summary.md: QA bank km-qa-20261208-02-memory is ABSENT.

## Real problems → solutions
| # | Problem (evidence) | Solution |
|---|---|---|
| 1 | Architecture migration incomplete: Express + raw SQL controllers remain; 14 ArchSteer violations, drift 8.3 | Migrate module-by-module to Next.js route handlers + repository pattern using ArchSteer get_target_pattern before edits and check_file after; run npm ci/test/build per OPERATIONS.md |
| 2 | MCP fan-out exhausts VPS (ERR-2026-12-29-003): many OpenCode contexts × MCP connections | Deploy the proposed isolation (owner-authorized): native `mcp.servers.<name>.disabled` for unused, pool through MCPHub, backend limits (~0.5 vCPU/1.5GiB/128 PIDs/2 conc), validate at 1/5/10/20 contexts, 24h observation |
| 3 | QA bank `km-qa-20261208-02-memory` absent → blocks QA-gated stories (1.1, 9.x) | OWNER: recreate QA bank + provide QA_HINDSIGHT_TOKEN (owner-gate already recorded in t_421a4d3f) |
| 4 | Registry writer/reader schema mismatch (INC-20261222-08) | Keep round-trip write→read regression test; only canonical fields |
| 5 | Disk/cache pressure (~1.9 GB reclaimed in thread) | Keep >5 GB preflight before waves (INC-20261225-12) |

## Status
Investigation complete (local). No repo edits. FCM/Graphify-LLM path unavailable as CLI → fallback used per thread rule.

## Requirements reconciliation (handoff step: docs + memory + tickets)
Sources: prd-km-orchestrator.md, epic-km-advisor/epic-km-orchestrator tickets, brief.md, HKM memory.

ALREADY RECORDED (no new work needed, reference only):
- Curator decides fate of each knowledge item (create/update/append/link/conflict/duplicate/reject) — brief.md + Hindsight memory.
- Proactive dialog / clarifications — epic-km-advisor 7.7-7.9.
- Best-practices document KM-architecture-and-usage, must be cited by id — 7.4 / 7.12.
- Inventory/onboarding survey on connect — 7.2 / 7.11.
- Registry, routing, multi-bank read with provenance — epic 9 (9.13/9.14/9.20-9.26), advisor project->bank decision 9.33/9.34 (done).

DIVERGENCE (needs OWNER decision + PRD revision):
- prd-km-orchestrator.md L20: "Non-Goal: per-project physical banks for ordinary owner projects" and D1 "trust domain governs bank scope, project tag governs retrieval".
- Owner's newer intent: HKM should CHOOSE the structure (one bank + area tags for small projects; separate dev/marketing banks for big ones), keeping backward compatibility.
- => PRD must be revised by owner; implementation depends on that decision.

GAP (not recorded as a full requirement):
- Persistent semantic index per connected Hindsight instance: first scan of a new store, catalog of banks/topics/links, proposal of the new structure while keeping old data reachable, catalog refresh on change.
- Multi-instance HKM (several Hindsight stores at once): current verified config has one HINDSIGHT_API_URL; support is unconfirmed -> must become an explicit requirement if wanted (per-instance id + per-instance index).

BLOCKERS:
- OWNER: QA bank km-qa-20261208-02-memory ABSENT + QA_HINDSIGHT_TOKEN missing.
- OWNER: PRD decision on per-project banks vs shared hermes bank.
- ENV: disk pressure; ArchSteer model for HKM includes BMAD worktree copies -> its numbers are unreliable until remapped.
