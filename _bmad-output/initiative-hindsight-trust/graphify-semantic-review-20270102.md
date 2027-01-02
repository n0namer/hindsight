# HKM Graphify semantic review — 2027-01-02

- Scope: local HKM documentation, 19 Markdown source paths. Original LLM extraction used local `gemma3:4b`; generated graph is a navigation aid, not current-state evidence.
- Original merged graph SHA-256: `a32886374d15331b43cf9160f738165fa199eb994033d65922e71571b373438a` (72 nodes, 57 edges).
- Reviewed v2 graph SHA-256: `377b35ce301a79826b5af3ef90c329a40b18cd850bca7f330a5a4821f77ffaf1` (72 nodes, 55 edges); local artifact: `hindsight-knowledge-manager/docs/graphify-out/graph-semantic-reviewed-v2.json`.
- Reviewed v2 audit SHA-256: `6d1bd152c6a4e8ebdbb18213b799fcd80af4b8a051153e199f889a43bb9e2967`; local artifact: `hindsight-knowledge-manager/docs/graphify-out/graph-semantic-reviewed-v2-audit.json`. Original and first reviewed files retained. Generated artifacts are local and not included in this commit.
- Corrected the relation between Knowledge Manager and its authoritative Hindsight store, verified against `architecture/KNOWLEDGE_MANAGER.md:5`.
- Corrected the Qwen node: historical source `plans/2026-12-07-chatgpt-export-audit.md:93` identifies an embedding model, not an LLM for fact extraction; the historical source does not establish current deployment. Added source paths to three nodes; removed from the reviewed copy one unsourced relation and one unsupported/reversed import relation, retaining them in the audit and original graph.
- Verification: every node and edge has a source path, all referenced paths exist, 19 unique source paths; `graphify query` successfully read the reviewed graph and source. Five self-loops and other inferred edges remain unreviewed. Coverage is not semantic correctness and this is not a full independent graph audit.
- Kanban: hindsight `t_e980df64`; keep open pending remaining verification.
