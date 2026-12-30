---
title: 'Warm recovery after a failed embeddings init'
ticket: 3
status: done
baseline_revision: 7397382713f448fca5b0f94ee192b1f51bd76c1f
route: oneshot
review: none
---

## Independent controller acceptance

Actual disposable offline Docker with exact patched source and loopback HTTP provider initially unavailable (OpenAI SDK connection refused), then restored in same process. Ten concurrent calls triggered exactly one reinit, actual dimension probe and ping, down flag cleared only after successful ping; first actual operation succeeded. Focused exact-source container suite 26/26 pass, exit 0. Lane source/evidence commit c19f8180cfc4fd73d1a0cda97462e9e976c74b7e. Plan: C:/Users/USER/Documents/DEV/hindsight-engine-qa-parallel/ticket-3-3/_bmad-output/initiative-hindsight-trust/tickets/epic-durability-recovery/tickets/story-warm-recovery-after-a-failed-embeddings-init-plan.md (SHA256 df361fe22b0eae3df7adaac0f7408efa48f348ba5dcb2d2b51de1ed7c1aa84b8). Local provider-stub acceptance; actual production/deployed 3.2 fault remains separate.
