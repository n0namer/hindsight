---
title: "Run a persistent local HKM with the pinned API and verify project search"
ticket: 23
status: ready-for-dev
route: oneshot
review: none
baseline_revision: edc760a43faf0550be172d83f5179b7bfb9c1d19
---

## Implementation plan

Execute the acceptance in the adjacent ticket. This is the same BMAD run after attempt 1 was interrupted before any candidate container or records were created. Reuse its resolved preflights below rather than spending another turn rediscovering source and provider identities.

1. The candidate image is already cached and verified: `t322-pr6-overlay:local`, exact ID `sha256:f7edd67a897a666e2e56670bf156984d101ee12e93525183f496ec333fff0b97`. The actual existing lab `hindsight-local-lab` uses `hindsight_local_data:/home/hindsight/.pg0`; leave it alone. Pick a free loopback port and unique new Docker service/volume labels once, record the names before starting. Use the same verified 3.22 environment values and user/entrypoint. Mount the dedicated fresh volume at `/home/hindsight/.pg0`. Protect all secret configuration locally, use existing runtime secret env by name, never print or commit it. The source receipt contains the exact API environment flags. No new image build or download.
2. Existing Ollama is already verified from WDA (not localhost): `http://172.29.96.1:11434`, model `qwen3-embedding:0.6b`, digest `ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d`. Direct host GET and attempt 1 container GET passed; do not retry an impossible `--network none` probe. Candidate uses the exact 3.22 1024d query/passage prefix config and ordered DeepSeek/GLM failover. Proceed to actual candidate startup and real health/readback.
3. HKM source is `C:/Users/USER/Documents/DEV/hindsight-knowledge-manager`, HEAD `02a98dd4f068a48deaebdce469f5cca4a1646da8`; existing dist main/server/client hashes match 3.20 independently. Do not rebuild unless a verified mismatch. Reuse actual isolated local HKM CLI/MCP wiring from 3.20 and normal tool request shape from 3.21. Do not alter global config. Predeclare synthetic known ID via checked retain/operation/readback and foreign/untagged negatives. Retry only after checking existing operation and record IDs. Verify true CLI and MCP `knowledge_search` with strict tag scope and no leakage.
4. Restart the owned service with same named volume, verify the same known ID/count, repeat actual strict search, record existing lab readback and protected recipe pointer. Leave only the accepted local service running. Save complete redacted `3.23-local-hkm-integrated.json` and plan evidence. Let the orchestrator commit and mark done. Do not commit implementation yourself or run external deployment.

Controller preflight evidence in run directory `.bmad-loop/runs/20261229-122532-6dd0/controller-ollama-readback.json` and `controller-hkm-source-readback.json`. Live HKM still requires implementation and runtime verification. Original acceptance criteria unchanged.

Controller runtime readback: the owned container now returns live/ready 200, but docker inspect showed HINDSIGHT_API_EMBEDDINGS_QUERY_PREFIX contains literal backslash-n, while accepted 3.15 verifier evidence measured a real LF and no literal backslash-n. The OpenAI-compatible provider prepends the config value verbatim. Correct this using actual newline in a process environment value passed by name, preserve the same owned pg0 volume, and verify effective prefix before final project search. Do not retain duplicate records. See controller-query-prefix-readback.json in this run.

Attempt 3 handoff: the exact previous 3.20 local launch and MCP test helpers still exist at C:/Users/USER/AppData/Local/Temp/opencode/t320r4/launch_hkm4.ps1, run4_auth_probe.mjs, and run4_evidence_run.mjs. Read/adapt their endpoint and fixture wiring to the existing owned container; never reuse old tokens or old ports blindly. Current API 127.0.0.1:43379 has zero banks, container hindsight-t323-local-hkm is running with dedicated volume t323_hindsight_pg0_data. Do not rediscover or create another service. Correct query-prefix LF before the acceptance search. The source story contains the full recovery handoff.

Controller recipe shortcut: `docker inspect hindsight-t323-local-hkm` is the authoritative live recipe; no historical docker-run reconstruction is required. The exact image, port 127.0.0.1:43379:8888, bridge network, user hindsight, current env and labels, named volume t323_hindsight_pg0_data:/home/hindsight/.pg0 are present. Read env values only inside a local process, pass names and never print credentials. Update actual LF and durable restart policy on the same owned volume; confirm bank total remains zero before seed. See controller-live-container-recipe.json. Use existing 3.20 helpers named above for HKM.
