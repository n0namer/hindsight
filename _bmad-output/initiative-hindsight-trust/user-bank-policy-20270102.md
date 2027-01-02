# Owner direction: adaptive HKM bank organization

Source: owner discussion and active goal recorded in Hermes board `hindsight`, card `t_105953a4`, 2027-01-02. This records the agreed desired behavior; it does not assert implementation or ratify an ADR.

- HKM is a proactive knowledge curator: it asks targeted questions, helps agents fill meaningful knowledge gaps, and supports confirmed storage and later reuse with provenance.
- HKM can connect to more than one permitted Hindsight instance and knows which discovered banks and knowledge belong to each instance. Equal bank names in different instances must not be conflated.
- When a previously unseen instance is connected, HKM discovers existing accessible banks, builds an index, distinguishes known facts from guesses, and preserves access to legacy data. It proposes an improved organization for new knowledge without silently rewriting or migrating old data.
- Bank organization is adaptive: separate project banks may be appropriate, and a project can contain areas such as development and marketing. One bank per project or per area is not an unconditional rule. Suggestions use embedded best practices and meaningful context rather than name prefixes alone.
- An authorized caller can search for analogies across the banks it is permitted to access, with source provenance. Identity and authorization remain enforced; project tags and bank name prefixes are not permission.
- Unknown ownership, access, routing or unavailable services must not cause silent global access or an unauthorized write. Preserve existing approval gates for writes, bank lifecycle and permission changes.
- Scope for this goal is local validation; Qwen stays on WDA. No VPS deployment or migration is authorized by this direction.

The older PRD decisions D1/D3 and ADR-0008 describe one shared owner bank with project tags and exclude project banks. They remain historical sources but their absolute prohibition conflicts with this newer owner direction. Existing completed evidence remains historical; it does not prove the revised behavior.
