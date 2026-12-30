---
title: 'QA exact current-provider empty-prefix pinned Qwen candidate'
ticket: 26
status: done
baseline_revision: b3730b0d8097e46020fb3ab0b3f30294b282f6bc
route: oneshot
review: none
---

## Active continuation — execute first

The first BMad worker stopped with no accepted technical proof. Its container was observed Created, not running, bound 43381:8000 (all interfaces) and incorrectly mounted the pg0 volume at /app. Those are incorrect for the verified image; do not retry that command. Native stop completed and the old container is absent. Existing network t326-hkm-local and volume t326_hindsight_pg0_data remain; preserve the old volume because Docker may have copied image files into it. Prior worker plan is preserved in the run artifact 3.26-aborted-worker-plan-preserved.md. All work remains on WDA. No Qwen migration, VPS changes or public listener.

## Intent

Prove the isolated technical candidate using exact production-effective EMPTY query and passage prefixes, pinned local Qwen3 and pinned PR6 API image. Current compatibility evidence is diagnostic only; 3.13 historical provenance and prospective owner acceptance remain open. No production query, no actual production records, no claims of compatibility.

## Runtime contract and safe inputs

- Exact image sha256:f7edd67a897a666e2e56670bf156984d101ee12e93525183f496ec333fff0b97 (PR6 source 6d9814a4cd507971e9c82b24d0181f75391b97e3). Default CMD /app/start-all.sh, internal port 8888, pg0 volume destination /home/hindsight/.pg0. Do not mount /app or use start-api.sh or port 8000. Verified existing 3.23 current shape recorded in run 3.26-known-working-source-runtime-shape.json; exact safe configuration recipe at C:/Users/USER/AppData/Local/hindsight-engine-qa/t323/recipe.json field env_nonsecret. Read only this safe field (do not use current container secrets, banks, volumes or credentials). Existing pinned WDA Ollama digest ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d was verified from the actual Docker API container. Existing Ollama URL http://172.29.96.1:11434/v1; do not use 127.0.0.1 inside container.
- Dedicated resources: t326-hkm-local existing owned network, fresh new volume t326_hindsight_pg0_v2_data, new t326-candidate-api container, loopback-only host binding 127.0.0.1:43381:8888. Use Docker run -d, default CMD, fresh pg0 mount, API host 0.0.0.0/internal 8888, no 1 GiB artificial limit (existing 3.23 has no per-container cap). First confirm these exact resources and full image digest. If candidate exists, reconcile before any cleanup; no other stack may be touched.
- Reuse the nonsecret recipe as a template, overriding both HINDSIGHT_API_EMBEDDINGS_QUERY_PREFIX and HINDSIGHT_API_EMBEDDINGS_PASSAGE_PREFIX to explicit empty strings; HINDSIGHT_API_EMBEDDINGS_PROVIDER=openai, HINDSIGHT_API_EMBEDDINGS_OPENAI_BASE_URL=http://172.29.96.1:11434/v1, HINDSIGHT_API_EMBEDDINGS_OPENAI_MODEL=qwen3-embedding:0.6b, HINDSIGHT_API_EMBEDDINGS_OPENAI_DIMENSIONS=1024, corresponding KB embedding config and RRF; preserve DeepSeek and GLM failover with existing authorized Gonka env token passed securely (never log values, no secret files in Git). No custom tenant extension; keep normal default. Validate effective empty prefixes through actual API runtime and observe actual wire payloads using an isolated capture proxy as in accepted 3.14/3.16/3.17/3.18; proxy routes to existing WDA model, no installation.
- For actual HKM launch use pinned existing build/source per 3.19/3.20 or the verified nonsecret manager recipe, actual Node HKM dist/main.js, not another Hindsight API process; unique owner-generated auth and synthetic dedicated memory and knowledge banks, loopback only 43385, candidate API only 43381 or t326 candidate container on isolated network. Source input is read-only. Never use global hkm CLI against production; invoke local authenticated MCP endpoint and actual expected/foreign IDs within dedicated synthetic fixtures.

## Tasks & Acceptance Criteria

1. Start only owned candidate resources. Actual health 200, image SHA/digest, effective prefixes and actual query/passage wire payloads exact (only underlying synthetic texts, no Instruct prefix), finite 1024d outputs. Record actual ingress/model identity, no raw vectors in Git.
2. Reuse accepted wire helpers from existing 3.14/3.16/3.17/3.18 rather than reconstruct a new API contract; run actual batch with default tenant, startup/preflight, explicit error behavior and exact receipts against the new candidate only. Evidence must include actual command exit, health and payload assertions.
3. Run actual local authenticated HKM search using dedicated synthetic known document and foreign project negative. Verify project scope, known memory/document result, absence of foreign and no mutation outside dedicated resources.
4. Capture exact container/port/volume/network ownership, redacted receipt and source/pin hashes, keep or stop only owned resources at end. Commit only plan and redacted technical evidence on existing isolated branch; report built only after all technical checks. 3.13 owner decision is a separate downstream gate, not a reason to park this ticket before tests. No production migration/deploy, push, merge, other workers or duplicate effects. If blocked by actual preflight, report precise command and error, do not claim PASS or invent operator action. Timebox next scoped startup to 10 minutes, then reassess.

## Implementation Notes

No accepted technical output yet. Actual existing 3.23 pinned route and post-Docker strict search receipts are in C:/Users/USER/Documents/DEV/hindsight-engine-qa/.bmad-loop/runs/20261230-114216-5cff/3.23-post-docker-recovery-actual-pinned-route.json and 3.23-post-docker-recovery-local-canary.json; neither proves 3.26.

## Plan Change Log

- 2026-12-30: Controller corrected verified image port/mount/CMD, eliminated exposed wrong binding and artificial memory cap, preserved abandoned plan, rearmed same owner without changing required acceptance.

## Review Triage Log

- Previous plan incorrectly used container port 8000, /app as data mount, nonexistent entrypoint, and an API in place of HKM. Read-only inspection confirmed invalid Created container had no accepted output; original resources were isolated. Correct contract is above.

- Existing isolated FCM owner run 20261230-223156-8ab1/3.26-dev-2. Actual dedicated API and loopback proxy are running; technical receipt pending. Do not duplicate from root.

## Controller technical acceptance — 2026-12-31

Accepted isolated lane source/evidence commit `d3425fe15a15d13b7b6880a13abe1efa905dee75`, actual `parallel-delivery/26/t326-final-search.json` status PASS_LOCAL_SEARCH_WIRE_AND_RECOVERY_WITH_HTTP500_DEFECT, exit 0. Pinned exact image/local WDA Qwen, core memory query/passage empty prefixes and real finite1024 wire, one true two-input batch under default tenant, configured-dimension startup actual ready/live and first provider request; actual strict local HKM alpha memory+document and beta isolation with four owned memory docs, two KB docs, one completed async batch, no replay/shared write. KB has a separate fixed title/text and task/query template verified byte-for-byte by actual hashes, not a configurable core prefix. Actual owned proxy outage gave recall HTTP500, readiness503 reason embeddings_unavailable, liveness200; restored proxy gave same known recall200 and readiness200. Typed error status defect is explicit new 3.27, no production approval or historical vector parity claim. Earlier failed assertion receipts preserved in same lane. Local technical 3.26 scope accepted with documented downstream defect and 3.13 decision unchanged.
