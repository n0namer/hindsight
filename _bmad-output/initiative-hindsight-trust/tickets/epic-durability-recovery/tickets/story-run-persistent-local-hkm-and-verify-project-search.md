---
id: 23
type: story
title: "Run a persistent local HKM with the pinned API and verify project search"
parent: epic-durability-recovery
covers: [R1, R2]
after: [22]
refined: true
hitl: false
risk: medium
---

# Run a persistent local HKM with the pinned API and verify project search

## Outcome

A usable local HKM instance that remains available after restarts, using the exact accepted API package, local Ollama embeddings and the requested Gonka chain. It is an independent local acceptance environment with explicit HKM invocation and persistent synthetic data. Existing local-lab data and deployment routes remain outside its write scope. Production cutover and historical stored-vector compatibility are separate tickets.

## Inputs

- 3.22 receipt `../receipts/3.22-local-api-image-ollama-gonka.json`: retained immutable candidate `sha256:f7edd67a897a666e2e56670bf156984d101ee12e93525183f496ec333fff0b97`, exact PR6 package, accepted primary and fallback operations, local Qwen digest and config. Reuse evidence; fail if the image is missing or its identity differs. Do not rebuild unless a separate task is authorized.
- 3.20 receipt `../receipts/3.20-local-hkm-strict-search.json`: actual local HKM source `02a98dd4f068a48deaebdce469f5cca4a1646da8`, dist hashes, genuine strict search and negative cases, startup/auth recipe. 3.21 receipt `../receipts/3.21-normal-hkm-provider-routing.json`: normal CLI and MCP stdio request shape and provider readback. Use the actual installed/source-verified HKM with only an isolated endpoint configuration.
- Existing WDA Docker service `hindsight-local-lab` uses volume `hindsight_local_data` mounted at `/home/hindsight/.pg0`; prior readback saw 27 banks and 5847 facts with a different embedding model. Its container, volume, routing and all VPS services are read-only for this ticket. Existing WSL Ollama Qwen model is already installed. No provider installation, image pull, data migration, global config switch or Docker prune.

## Requirements and acceptance

1. Select an unused loopback port and unique owned Docker service/volume labels; confirm current disk, model and image identities and existing lab health before changes. Start the immutable candidate with a new named persistent pg0 volume, explicit protected local configuration and existing Ollama + Gonka parameters from 3.22. Use the Gonka key only from the allowed runtime secret environment. Capture the effective 1024d Qwen query/passage configuration, exact ordered DeepSeek/GLM chain and live/ready 200. Preserve the existing lab and its volume. The owned service remains accessible after the task if accepted.
2. Prepare a single predeclared synthetic known result and controlled foreign/untagged negatives in newly owned test scope. Check for an existing exact canary before retaining; verify operation completion and readback, and reuse the IDs if restarted. No additional retain on retry. Show actual HKM `knowledge_inventory` and strict `knowledge_search` through the real CLI and MCP stdio using an isolated local connection; the known ID must be in the first five results with provenance, foreign and untagged IDs excluded. Direct API search is a cross-check. Record bounded status/latency and actual request tag mode; no fabricated IDs or raw keys.
3. Stop and start the owned instance using its persisted configuration and same dedicated volume, then verify image/model/chain, health, same known ID and readback, unchanged count and repeated strict project search. Verify the existing lab still responds and its volume identity and aggregate readback are unchanged by this work. Pin the protected local recipe, record config checksum and executable start/stop/readback commands with secrets supplied only at runtime. On any failure stop only the owned instance and preserve diagnostic evidence/volume for recovery; do not delete the existing lab.
4. Return `../receipts/3.23-local-hkm-integrated.json` with source and image IDs, configuration hashes and redacted model settings, real CLI/MCP results, negative controls, before/after restart, idempotency, exact owned resources, existing lab readback and protected local recipe pointer. A success must leave a reachable local HKM connection and persistent data. No production writes, no external embedding traffic, no push or merge. No claim about 3.1 or 3.13 from the local test.

## Boundaries

- Write only the dedicated local service, fresh volume, protected isolated runtime config and this receipt/plan. Do not change global MCP/HKM config, shared Ollama, existing local-lab or production. No subagents. Reuse exact prior receipts and use minimal bounded real calls. If the required runtime has no access to the already-existing Ollama or Gonka, return exact evidence rather than substituting a provider.

## Same-run recovery handoff (attempt 2 interrupted)

Existing owned local service `hindsight-t323-local-hkm` at `http://127.0.0.1:43379` is running using exact image `sha256:f7edd67a897a666e2e56670bf156984d101ee12e93525183f496ec333fff0b97` and dedicated volume `t323_hindsight_pg0_data` at `/home/hindsight/.pg0`. Live and ready probes returned 200; latest bank inventory total is 0. No synthetic data was written before interruption. Do not start a second service or new volume. Existing local-lab is healthy and untouched. Correct literal backslash-n in the owned container query prefix to the actual LF required by 3.15 (use process env value passed by name to Docker). Preserve owned volume, key handling, exact two-member Gonka config and loopback port. Then perform real HKM CLI/MCP strict search, negative controls and restart persistence as specified, without repeating preflight discovery. Read the committed prior plan and controller artifacts in the same run directory. The orchestrator owns final commit and status.

## Attempt 3 recovery shortcut

The controller again verified the owned container is running and bank inventory total is 0; original private BMAD engine and its session server are gone. Do not spend a new attempt on searching old logs. The exact reconstruction algorithm is: read `docker inspect hindsight-t323-local-hkm` JSON locally into process memory; assert the image ID, named mount, loopback port and ownership label match the handoff; build the process env from existing `HINDSIGHT_API_*` keys without printing values, replace only `HINDSIGHT_API_EMBEDDINGS_QUERY_PREFIX` with `Instruct: Retrieve relevant passages for the given query.` followed by an actual LF and `Query: `, keep all credentials and settings by env name, preserve labels, and use the exact image with the same named volume, port binding, network and `--restart unless-stopped`. Gracefully stop/remove only the owned container (never remove volume), then recreate it. Verify the raw prefix has LF, zero literal backslash-n, health and bank total. For reproducible HKM connection and tests read `C:/Users/USER/AppData/Local/Temp/opencode/t320r4/launch_hkm4.ps1`, `run4_auth_probe.mjs`, `run4_evidence_run.mjs`; adapt endpoint/fixture/auth names locally, not old tokens. Execute focused acceptance now. This is a continuation of the same ticket with unchanged criteria.
