---
id: 21
type: story
title: "Registry redaction policy for bank ids that embed tenant/user"
parent: epic-km-orchestrator
covers: [R4]
after: [20, 45]
hitl: false
risk: medium
---

# Registry redaction policy for bank ids that embed tenant/user

## Description

knowledge_registry must not leak tenant/user identity embedded in a bank id: a bank id can encode tenant, user and env (for example tenant:acme:user:12345:env:prod), so a guest must never receive it raw. Define a redaction/mapping policy - a display alias or a hash - computed server-side, keep the raw bank id server-side only, and return the redacted display id for the guest's own bank; no tenant, user, schema or path fragment may appear in any registry field.

## Requirements

Verify: A guest sees only its own bank with a redacted display id and no tenant or user substring appears anywhere in the response; a bank id containing tenant and user is not recoverable from the display id or any other registry field.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
