---
id: 19
type: story
title: "Fail-closed client cache policy (generation fence, session reset, TTL)"
parent: epic-km-orchestrator
covers: [R9]
after: [17, 46]
hitl: false
risk: medium
---

# Fail-closed client cache policy (generation fence, session reset, TTL)

## Description

Extends story 17: the client cache must never serve stale or failed data when KM is down. A generation fence invalidates cached answers whenever the authoritative generation changes, a session switch resets the cache (session_id + generation fence), and entries expire after a short bounded single-turn TTL; a prefetched answer from a prior session is never injected into a new one.

## Requirements

Verify: With KM stopped a cached answer is refused after the fence, and a new session starts empty.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
