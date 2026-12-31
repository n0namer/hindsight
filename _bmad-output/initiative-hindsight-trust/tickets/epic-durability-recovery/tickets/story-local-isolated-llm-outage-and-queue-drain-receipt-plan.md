---
title: 'Local isolated LLM outage and queue drain receipt'
ticket: 25
status: done
e76fbefe7829d336985d9f547b21516cf2247de0_revision: e76fbefe7829d336985d9f547b21516cf2247de0
route: oneshot
review: none
---

## Independent controller acceptance

Actual isolated pinned API with deterministic local LLM HTTP503. Original failed operation preserved, no replay. Distinct parent 3dab4966-da95-532b-8bb6-c9897a352307 and child 9eebea0f-3fcd-4ca9-8138-6555e29f13fa: pending, error 503, retry_count 1, next_retry_at set; restored only stub, same operation completed, exactly one document and fact, one failed and one successful provider call, same API process/config. Separate system test actual PASS 1/1 in 9.44s. All owned fixtures reconciled, no shared or production writes. Earlier failed receipt preserved. Lane commit b15090da732410758962eed40791c9ed2f38cfd5, authoritative lane plan SHA256 1CAA2C9E92047F24153EA032E847AAB585C231FA9E27C13EEA57023855D64186, receipts in parallel-delivery/25/. Local QA only.
