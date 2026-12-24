---
tracker_id: ""
type: initiative
title: Hindsight production trust
sources: []
companions: []
refined: false
risk: high
---

# Hindsight production trust

## Description

Довести Hindsight как самостоятельный production memory engine до безопасной, надёжной и доказуемо восстанавливаемой работы: доверенная изоляция проектов, серверная привязка identity, автоматическая маршрутизация Memory/Knowledge, долговечные операции и воспроизводимые доказательства независимой приёмки. Входы: DoD Северной звезды, run 20261217-135145-f28f (final.md, mission-handoff-v2.md), ADR-untagged-policy, C1-production-migration plan.

## Outcome

Для владельца памяти Hermes: проектные ответы больше не содержат чужих/untagged фактов, а неизвестный вызывающий не получает доступ к памяти; каждый остаточный риск назван и проверяется одним E2E-прогоном.

## Requirements

1. **R1 (isolation):** project-scoped recall/search/reflect возвращают только факты своего проекта; untagged legacy скрыт под strict (проверяемо на QA-банке: positive+negative в обе стороны). Evidence: E2E re-run PASS 8/8.
2. **R2 (identity):** неизвестный или отсутствующий ключ вызывающего отклоняется (401/403), а не падает в статический банк hermes; известный ключ видит только разрешённые банки. Evidence: pilot C1 PASS 6/6.
3. **R3 (no silent fallback):** при пустых tags и strict-намерении сервер отказывает (omission guard), клиент не может молча расширить выдачу.
4. **R4 (routing):** Knowledge Manager маршрутизирует запись по классификации (memory/reference/both/skip), передавая project+domain; запись без проекта помечается project:unscoped, а не тихая global.
5. **R5 (durability):** ни одна операция не теряется при сбое провайдера/embeddings; readiness деградирует, liveness остаётся; recovery-отчёты правдивы (retry_completed по факту). Evidence: fault injection PROVEN.
6. **R6 (E2E acceptance):** health → retain → terminal operation → readback → recall → fault injection исполнены на QA-стенде с записанными ID/SHA.
7. **R7 (ops):** runbook/observability/backup/rollback существуют; очереди видны в /metrics; compose-бэкапы и откат проверены. Evidence: queue gauge deployed 8/8, rollback plan 5/5.
8. **R8 (zero open P0/P1):** каждая P0/P1 карточка закрыта независимой приёмкой или имеет явный owner-гейт с причиной.

## Constraints

- Production-изменения только с бэкапом, проверкой и откатом; без merge/push/Telegram/банк-мутаций без отдельного разрешения владельца.
- Один Sentinel/диспетчер; Kanban (herr VPS) — единственный источник задач; Linear запрещён.
- Дети Teamwork работают на free-first модели из teamwork.json; фактическая модель проверяется экспортом.
- Не переписывать историю завершённых run-ов; переиспользовать принятые доказательства.

## Done when

- [ ] deployed Manager отказывает неизвестному вызывающему (negative test 401/403) и изолирует проекты (positive/negative E2E на проде или production-equivalent QA).
- [ ] E2E-сценарий с fault injection исполнен и приложен отчётом с ID/SHA.
- [ ] P0/P1 список не содержит открытых пунктов без owner-гейта и причины.
- [ ] Runbook + backup/rollback проверены на существующих compose-бэкапах.

## Boundaries

- Must not change: содержание банков без owner-approval; recovery 37 failed memories; Run114.
- Touch point: Hindsight API (production `api-iimetojv5mvhtoffvtuqirrr`) — guard audit/enforce; owner: epic-identity-binding.
- Touch point: Knowledge Manager (production) — strict scope; owner: epic-manager-scope.
- Touch point: Coolify (service `hindsight`) — compose pin; owner: epic-manager-scope.
- Touch point: Hermes container config (memory cap, worker limit) — owner: epic-ops-observability.

## References

- parent evidence — .opencode/teamwork/20261217-135145-f28f/final.md, mission-handoff-v2.md, p0-dod-checklist.md
- architecture decision — .opencode/teamwork/20261217-135145-f28f/artifacts/adr-untagged-policy.md (ACCEPTED)
- migration plan — .opencode/teamwork/20261217-135145-f28f/artifacts/c1-production-migration.md
- Hindsight docs alignment — artifacts/tags-match-docs-alignment.md

## Notes

- Assumption: гостевые проекты получают отдельный банк; личная память остаётся в hermes (ADR C1).
- Decision: 2026-12-17 untagged = legacy-global, hidden under strict, reachable unfiltered; no 21k backfill (owner-delegated).
- Decision: 2026-12-17 Manager strict E1+E2, combined overlay (M1/M3/M4), Coolify pin, guard audit, queue gauge задеплоены и верифицированы независимо.
- Open question: включать ли tenant-схемы (S1 миграция, 30-мин окно) или ограничиться OperationValidator allowlist; waits on owner window.
- Open question: нужен ли отдельный KM-инстанс для гостевого проекта; waits on owner.
- Parked: 37 failed consolidation memories (owner approval required).
- Open question: shared-library consumer grant = per-bank MCP or library-scoped KM token? (owner, ADR-0010 OQ4)

## Owner decisions log
- 2026-12-18: physical banks = trust-domain boundaries; tenant schemas deferred until several independent tenants must share one bank (Decision, owner-delegated).
- 2026-12-18: Phase 1 = maximal personal functionality first; multi-user is a later step (Decision).
- 2026-12-18: tags are metadata, never authorization; server-side identity (per-caller keys + OperationValidator) is the boundary (Decision).
- 2026-12-18: cross-project reuse is owner-confirmed first; shared library is a separate permissioned read-only circuit (Decision, see ADR-0010 draft).
- 2026-12-18: S1 tenant-schema window withdrawn from the owner-gate list; remaining owner gates: keys+enforce pilot, QA bank+token, LLM channel, memory cap/shm, disk cleanup, t_40cbd130 close, Google OAuth (Decision).
