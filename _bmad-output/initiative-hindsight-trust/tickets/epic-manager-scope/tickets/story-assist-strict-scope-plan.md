---
title: 'Assist strict scope'
ticket: 4
status: done
baseline_revision: dd96c146e96165d0d6889f02a99bfe55c90a7f07
route: oneshot
review: none
---

## Independent controller acceptance — existing implementation

Exact HKM source commit 88fde34e957e4026910c9b98ce482698789ad154 on codex/hkm-advisor-local-7 already implements both ecall and searchKnowledge with ll_strict, project/domain tags, and projectless refusal before Hindsight or model calls. No duplicate implementation required. Independent instrumented invocation captured both filters equal to {tags:[project:demo,domain:work],tagsMatch:all_strict}, checked three absent/invalid/unknown project inputs and zero external calls, exit 0. Existing actual source 
ode --import tsx --test test/assistant.test.ts test/server.test.ts 42/42 PASS, exit 0, tree clean. The actual 7.9 local dialogue and fresh curator reuse were independently accepted on this same source candidate.

Local source acceptance only. No merge, push or deployed runtime change. Dependency 1.3 accepted separately.
