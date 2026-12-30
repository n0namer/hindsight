---
tracker_id: ""
id: 8
type: epic
title: "Hermes KM memory provider"
parent: initiative-hindsight-trust
covers: ["R2", "R4", "R7"]
sources: []
companions: []
after: []
assignee: ""
refined: true
hitl: false
risk: high
---

# Hermes KM memory provider

## Description

Hermes должен работать с нашим Knowledge Manager как с ЕДИНСТВЕННЫМ путём памяти: каждый ход пишется через KM (курация, дедуп, маршрутизация по проекту, readback), чтение также через KM, с fallback в Hindsight при его недоступности. Это тонкий MemoryProvider-плагин `km` поверх KM MCP, а не «MCP рядом с провайдером»: хуки auto-recall/auto-retain остаются детерминированными, субагенты получают read-only инструменты, нативный retain не дублирует запись.

## Outcome

Для владельца: память Hermes пополняется через один управляемый контур с правдивыми receipt-ами, без тихой потери фактов и без двойной записи; при падении KM запись не теряется, а помечается как fallback.

## Requirements

1. **R1 (parent R2):** Hermes-плагин регистрируется как `memory.provider=km` и предоставляет хуки `auto_recall`, `auto_retain`, `initialize`, `system_prompt_block`, `read_only_tool_names`; фактическая модель/провайдер сессии проверяются экспортом.
2. **R2 (parent R2):** `auto_retain` отправляет ход в KM `knowledge_ingest` (source-id стабилен, project из доверенного контекста), принимает ответ только при terminal receipt + readback, и НИКОГДА не вызывает нативный Hindsight retain параллельно.
3. **R3 (parent R4):** `auto_recall` использует KM `knowledge_search` с project-scope из доверенного контекста; при пустом/недоступном KM выполняется bounded Hindsight fallback, результат помечен источником.
4. **R4 (parent R2):** субагенты получают только read-only KM инструменты (`knowledge_search`), запись им недоступна; настройка наследования MCP проверяется фактическим вызовом, а не конфигом.
5. **R5 (parent R7):** встроенная память Hermes (`MEMORY.md`) не засоряется: факты идут в KM, локальный файл остаётся для правил; поведение подтверждается до/после.
6. **R6 (parent R7):** при недоступности KM запись не теряется: она ставится в durable очередь (или bounded fallback в Hindsight с тегом `km-fallback`) и сверяется по ID, без слепого ретрая.
7. **R7 (parent R2):** Manager-граница read-only для Hermes снята минимально (ingest+preview разрешены под теми же гейтами, что у ChatGPT), с тестами и бэкапом.
8. **R8 (parent R4):** E2E: один ход Hermes -> KM ingest -> terminal operation -> readback -> recall через KM search; негативный контроль: нативный retain НЕ сработал; проект не перепутан.
9. **R9 (parent R7):** откат: вернуть прежний `memory.provider` и образ Manager одной командой; после откатa memory-путь снова нативный.
10. **R10 (parent R2):** ни один секрет (KM token, tenant key) не печатается в логи/артефакты; доступы ограничены ACL.

## Done when

- [ ] `memory.provider=km` активен, E2E-трасса показывает KM ingest с terminal receipt и readback, а нативный retain отсутствует.
- [ ] Гостевой/субагентский вызов не может писать: read-only проверен реальным вызовом.
- [ ] При остановленном KM факт не теряется (очередь/fallback с записью ID и последующей сверкой).
- [ ] Откат на прежний провайдер выполнен и проверен в одном прогоне.

## Boundaries

- Что не входит: смена банков/миграция данных, мульти-пользовательский доступ, tenant-схемы, изменение модели Hermes.
- Не трогать: Kanban-воркеры retain-политику, cron-retain, чужие профили.
- Touch point: Hermes plugin API (`/opt/data/plugins/`) — owner: epic-hermes-km-provider.
- Touch point: Manager MCP write-boundary (VM) — owner: epic-hermes-km-provider.
- Touch point: Hermes config (`memory.provider`, auto_retain) — owner: epic-hermes-km-provider.

## References

- parent — _bmad-output/initiative-hindsight-trust/initiative-hindsight-trust.md, section Requirements
- research — .opencode/teamwork/20261217-135145-f28f/artifacts/km-as-provider-research.md
- comparison — NotebookLM answer, notebook 9f4b360b (provider vs MCP, variant 3 recommended)
- existing plan candidate — .opencode/teamwork/20261217-135145-f28f/artifacts/hermes-write-via-km.md (W1, when returned)

## Notes

- Decision: variant 3 (custom MemoryProvider plugin over KM MCP) is the chosen path; MCP-only stays for clients without plugin integration (ChatGPT).
- Assumption: Hermes plugin API supports a third-party provider package (the hindsight plugin is the working example).
- Open question: где Hermes хранит реестр провайдеров (`memory.provider=km` discovery) и нужна ли установка пакета в образ.
- Open question: fallback политика по умолчанию (очередь vs Hindsight fallback) — решается в story 6 по результатам теста.

- Decision 2026-12-30 (owner-directed parallel delivery): separate independent local/read-only work from production and shared-fixture acceptance. Keep original identifiers, all acceptance criteria, owner gates and active workers. Every lane uses its own worktree and fixture; final integration remains a barrier. 8.1 local provider skeleton is independent of production identity deployment. 8.3 and 8.6 retain explicit identity gates; 8.9 full E2E consumes both.
