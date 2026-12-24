---
id: 38
type: story
title: "Archive takes the verified export that delete later requires"
parent: epic-km-orchestrator
covers: [R8]
after: [9, 15]
hitl: false
risk: high
---

# Archive takes the verified export that delete later requires

## Description

Extends stories 9 and 15: because Hindsight has no archive state, archiving a bank is the export step - it writes a verified export artifact (manifest, document/fact counts, per-item SHA-256) and a registry readback before the bank is marked inactive. A delete is refused unless the bank is archived with a verified export, and the export restores into a scratch bank with matching counts and digests. Archive never deletes data.

## Requirements

Verify: Archiving a populated bank leaves it active in Hindsight but inactive in the registry with an export manifest whose per-item digests match; a delete without that verified export is refused; restoring the export into a scratch bank reproduces the document count and digests.

## References

- parent — _bmad-output/initiative-hindsight-trust/tickets/epic-km-orchestrator/epic-km-orchestrator.md
