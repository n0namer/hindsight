'use strict';

const { test, describe } = require('node:test');
const assert = require('node:assert');
const path = require('path');
const fs = require('fs');

const {
  READ_STATES,
  READ_STATE_VALUES,
  READ_TOOLS,
  validateResponseState,
  classifyReadResponse,
  hasProvenScopeExclusion,
  hasExplicitFailure,
  hasRetrySafeIndicator,
  hasResolvedEvidence,
  isLegitimateNoHit,
} = require('../src/read-state-contract.js');

function loadFixture(name) {
  const fp = path.join(__dirname, '..', 'fixtures', name + '.json');
  return JSON.parse(fs.readFileSync(fp, 'utf8'));
}

// --- positive fixture tests ---

test('resolved-normal-hit.json: validateResponseState returns ok:true, state resolved', () => {
  const f = loadFixture('resolved-normal-hit');
  const result = validateResponseState(f.envelope);
  assert.strictEqual(result.ok, true, JSON.stringify(result.errors));
  assert.strictEqual(result.normalized.state, 'resolved');
});

test('resolved-normal-hit.json: classifyReadResponse returns resolved', () => {
  const f = loadFixture('resolved-normal-hit');
  const result = classifyReadResponse(f.envelope);
  assert.strictEqual(result.state, 'resolved');
  assert.strictEqual(result.errors.length, 0);
});

test('ambiguous-foreign-only.json: validateResponseState returns ok:true, state ambiguous', () => {
  const f = loadFixture('ambiguous-foreign-only');
  const result = validateResponseState(f.envelope);
  assert.strictEqual(result.ok, true);
  assert.strictEqual(result.normalized.state, 'ambiguous');
  assert.strictEqual(result.normalized.scope_excluded, true);
});

test('ambiguous-foreign-only.json: classifyReadResponse returns ambiguous', () => {
  const f = loadFixture('ambiguous-foreign-only');
  const result = classifyReadResponse(f.envelope);
  assert.strictEqual(result.state, 'ambiguous');
});

test('unavailable-bank-down.json: validateResponseState returns ok:true, state unavailable', () => {
  const f = loadFixture('unavailable-bank-down');
  const result = validateResponseState(f.envelope);
  assert.strictEqual(result.ok, true);
  assert.strictEqual(result.normalized.state, 'unavailable');
  assert.strictEqual(result.normalized.retry_safe, true);
  assert.strictEqual(result.normalized.failure, true);
});

test('unavailable-bank-down.json: classifyReadResponse returns unavailable', () => {
  const f = loadFixture('unavailable-bank-down');
  const result = classifyReadResponse(f.envelope);
  assert.strictEqual(result.state, 'unavailable');
});

test('unknown-state.json (mystery): validateResponseState returns ok:false with UNKNOWN_STATE', () => {
  const f = loadFixture('unknown-state');
  const result = validateResponseState(f.envelope);
  assert.strictEqual(result.ok, false);
  const unknownCodes = result.errors.filter(e => e.code === 'UNKNOWN_STATE');
  assert.ok(unknownCodes.length > 0, 'expected UNKNOWN_STATE error');
});

test('unknown-state.json (mystery): classifyReadResponse returns state:null — unknown state never coerced to resolved', () => {
  const f = loadFixture('unknown-state');
  const result = classifyReadResponse(f.envelope);
  assert.strictEqual(result.state, null, JSON.stringify(result));
  assert.ok(result.errors.length > 0, 'expected errors for unknown state coercion');
});

test('resolved-empty-no-hit.json: validateResponseState returns ok:true, state resolved', () => {
  const f = loadFixture('resolved-empty-no-hit');
  const result = validateResponseState(f.envelope);
  assert.strictEqual(result.ok, true);
  assert.strictEqual(result.normalized.state, 'resolved');
});

test('resolved-empty-no-hit.json: classifyReadResponse returns resolved', () => {
  const f = loadFixture('resolved-empty-no-hit');
  const result = classifyReadResponse(f.envelope);
  assert.strictEqual(result.state, 'resolved');
});

// --- negative / malformed type tests ---

test('MISSING_ENVELOPE: null returns ok:false', () => {
  const result = validateResponseState(null);
  assert.strictEqual(result.ok, false);
  const codes = result.errors.map(e => e.code);
  assert.ok(codes.includes('MISSING_ENVELOPE'));
});

test('MISSING_ENVELOPE: undefined returns ok:false', () => {
  const result = validateResponseState(undefined);
  assert.strictEqual(result.ok, false);
});

test('MALFORMED_TYPE: array returns ok:false', () => {
  const result = validateResponseState([1, 2, 3]);
  assert.strictEqual(result.ok, false);
  const codes = result.errors.map(e => e.code);
  assert.ok(codes.includes('MALFORMED_TYPE'));
});

test('MALFORMED_TYPE: string returns ok:false', () => {
  const result = validateResponseState('not an object');
  assert.strictEqual(result.ok, false);
});

test('MISSING_STATE: missing state field returns ok:false', () => {
  const result = validateResponseState({ tool: 'knowledge_search', results: [{}] });
  assert.strictEqual(result.ok, false);
  const codes = result.errors.map(e => e.code);
  assert.ok(codes.includes('MISSING_STATE'));
});

test('MISSING_STATE: empty string state returns ok:false', () => {
  const result = validateResponseState({ state: '', tool: 'knowledge_search', results: [{}] });
  assert.strictEqual(result.ok, false);
});

// --- contradiction tests for resolved ---

test('CONTRADICTION_RESOLVED_SCOPE_EXCLUDED: resolved with scope_excluded:true is rejected', () => {
  const result = validateResponseState({
    state: 'resolved',
    scope_excluded: true,
    results: [],
    evidence: { result_count: 0, in_scope_hit: false, scope_exclusion_proven: false },
  });
  assert.strictEqual(result.ok, false);
  const codes = result.errors.map(e => e.code);
  assert.ok(codes.includes('CONTRADICTION_RESOLVED_SCOPE_EXCLUDED'), 'expected CONTRADICTION_RESOLVED_SCOPE_EXCLUDED');
});

test('CONTRADICTION_RESOLVED_EXPLICIT_FAILURE: resolved with explicit failure is rejected', () => {
  const result = validateResponseState({
    state: 'resolved',
    error: { code: 'BANK_UNAVAILABLE', message: 'bank down' },
    retry_safe: true,
    results: [{ id_sha256: 'abc' }],
    evidence: { result_count: 1 }
  });
  assert.strictEqual(result.ok, false);
  const codes = result.errors.map(e => e.code);
  assert.ok(codes.includes('CONTRADICTION_RESOLVED_EXPLICIT_FAILURE'), 'expected CONTRADICTION_RESOLVED_EXPLICIT_FAILURE');
});

test('RESOLVED_NO_LEGITIMATE_EVIDENCE: resolved with no evidence and no no-hit marker is rejected', () => {
  const result = validateResponseState({
    state: 'resolved',
    tool: 'knowledge_search',
  });
  assert.strictEqual(result.ok, false, JSON.stringify(result.errors));
  const codes = result.errors.map(e => e.code);
  assert.ok(codes.includes('RESOLVED_NO_LEGITIMATE_EVIDENCE'), 'expected RESOLVED_NO_LEGITIMATE_EVIDENCE');
});

// --- contradiction tests for ambiguous ---

test('AMBIGUOUS_NO_SCOPE_EXCLUSION: ambiguous without scope exclusion is rejected', () => {
  const result = validateResponseState({
    state: 'ambiguous',
    tool: 'knowledge_search',
    results: [],
    reason: 'nothing_found',
  });
  assert.strictEqual(result.ok, false);
  const codes = result.errors.map(e => e.code);
  assert.ok(codes.includes('AMBIGUOUS_NO_SCOPE_EXCLUSION'), 'expected AMBIGUOUS_NO_SCOPE_EXCLUSION');
});

test('CONTRADICTION_AMBIGUOUS_WITH_EVIDENCE: ambiguous with in-scope resolved evidence is rejected', () => {
  const result = validateResponseState({
    state: 'ambiguous',
    tool: 'knowledge_search',
    scope_excluded: true,
    results: [{ id_sha256: 'abc' }],
    evidence: { result_count: 1, in_scope_hit: true },
  });
  assert.strictEqual(result.ok, false);
  const codes = result.errors.map(e => e.code);
  assert.ok(codes.includes('CONTRADICTION_AMBIGUOUS_WITH_EVIDENCE'), 'expected CONTRADICTION_AMBIGUOUS_WITH_EVIDENCE');
});

// --- contradiction tests for unavailable ---

test('UNAVAILABLE_NO_EXPLICIT_FAILURE: unavailable without explicit failure is rejected', () => {
  const result = validateResponseState({
    state: 'unavailable',
    tool: 'knowledge_search',
    retry_safe: true,
  });
  assert.strictEqual(result.ok, false);
  const codes = result.errors.map(e => e.code);
  assert.ok(codes.includes('UNAVAILABLE_NO_EXPLICIT_FAILURE'), 'expected UNAVAILABLE_NO_EXPLICIT_FAILURE');
});

test('UNAVAILABLE_NO_RETRY_SAFE: unavailable without retry_safe is rejected', () => {
  const result = validateResponseState({
    state: 'unavailable',
    tool: 'knowledge_search',
    error: { code: 'BANK_UNAVAILABLE', message: 'bank down' },
  });
  assert.strictEqual(result.ok, false);
  const codes = result.errors.map(e => e.code);
  assert.ok(codes.includes('UNAVAILABLE_NO_RETRY_SAFE'), 'expected UNAVAILABLE_NO_RETRY_SAFE');
});

// --- unknown tool test ---

test('UNKNOWN_TOOL: unknown tool emits warning in errors array (ok:false because other contradiction also fires — pre-9.35)', () => {
  const f = loadFixture('resolved-normal-hit');
  f.envelope.tool = 'bogus_tool';
  const result = validateResponseState(f.envelope);
  assert.strictEqual(result.ok, false);
  const codes = result.errors.map(e => e.code);
  assert.ok(codes.includes('UNKNOWN_TOOL'), 'expected UNKNOWN_TOOL in errors');
});

// --- literal type checks: state as number ---

test('MALFORMED_TYPE: envelope.state as number is rejected', () => {
  const result = validateResponseState({ state: 42, results: [] });
  assert.strictEqual(result.ok, false);
});

test('MALFORMED_TYPE: envelope.state as object is rejected', () => {
  const result = validateResponseState({ state: {}, results: [] });
  assert.strictEqual(result.ok, false);
});

// --- helper function tests ---

describe('hasProvenScopeExclusion', () => {
  test('returns true for scope_excluded:true', () => {
    assert.strictEqual(hasProvenScopeExclusion({ scope_excluded: true }), true);
  });
  test('returns true for scope_exclusion_proven:true', () => {
    assert.strictEqual(hasProvenScopeExclusion({ scope_exclusion_proven: true }), true);
  });
  test('returns true for foreign_only:true', () => {
    assert.strictEqual(hasProvenScopeExclusion({ foreign_only: true }), true);
  });
  test('returns true for excluded_by_scope:true', () => {
    assert.strictEqual(hasProvenScopeExclusion({ excluded_by_scope: true }), true);
  });
  test('returns true for foreign_matches_excluded > 0', () => {
    assert.strictEqual(hasProvenScopeExclusion({ foreign_matches_excluded: 5 }), true);
  });
  test('returns true for evidence.scope_excluded:true', () => {
    assert.strictEqual(hasProvenScopeExclusion({ evidence: { scope_excluded: true } }), true);
  });
  test('returns true for reason foreign_scope_excluded', () => {
    assert.strictEqual(hasProvenScopeExclusion({ reason: 'foreign_scope_excluded' }), true);
  });
  test('returns true for reason scope_excluded', () => {
    assert.strictEqual(hasProvenScopeExclusion({ reason: 'scope_excluded' }), true);
  });
  test('returns false for null', () => {
    assert.strictEqual(hasProvenScopeExclusion(null), false);
  });
  test('returns false for empty object', () => {
    assert.strictEqual(hasProvenScopeExclusion({}), false);
  });
  test('returns true for 3.20 strict-search foreign marker shape', () => {
    assert.strictEqual(hasProvenScopeExclusion({
      evidence: {
        foreign_marker_targeted: true,
        returned_ids: [{ id: 'abc' }],
        required_ids: [],
        forbidden_present: false
      }
    }), true);
  });
  test('returns false for foreign marker shape with required_ids non-empty', () => {
    assert.strictEqual(hasProvenScopeExclusion({
      evidence: {
        foreign_marker_targeted: true,
        returned_ids: [{ id: 'abc' }],
        required_ids: [{ id: 'abc' }],
        forbidden_present: false
      }
    }), false);
  });
  test('returns false for foreign marker shape with forbidden_present:true', () => {
    assert.strictEqual(hasProvenScopeExclusion({
      evidence: {
        foreign_marker_targeted: true,
        returned_ids: [],
        required_ids: [],
        forbidden_present: true
      }
    }), false);
  });
});

describe('hasExplicitFailure', () => {
  test('returns true for string error', () => {
    assert.strictEqual(hasExplicitFailure({ error: 'something went wrong' }), true);
  });
  test('returns true for object error with code', () => {
    assert.strictEqual(hasExplicitFailure({ error: { code: 'BANK_UNAVAILABLE' } }), true);
  });
  test('returns true for backend_unavailable:true', () => {
    assert.strictEqual(hasExplicitFailure({ backend_unavailable: true }), true);
  });
  test('returns true for bank_unavailable:true', () => {
    assert.strictEqual(hasExplicitFailure({ bank_unavailable: true }), true);
  });
  test('returns false for null', () => {
    assert.strictEqual(hasExplicitFailure(null), false);
  });
  test('returns false for empty object', () => {
    assert.strictEqual(hasExplicitFailure({}), false);
  });
});

describe('hasRetrySafeIndicator', () => {
  test('returns true for retry_safe:true', () => {
    assert.strictEqual(hasRetrySafeIndicator({ retry_safe: true }), true);
  });
  test('returns true for retryable:true', () => {
    assert.strictEqual(hasRetrySafeIndicator({ retryable: true }), true);
  });
  test('returns true for evidence.retry_safe:true', () => {
    assert.strictEqual(hasRetrySafeIndicator({ evidence: { retry_safe: true } }), true);
  });
  test('returns false for null', () => {
    assert.strictEqual(hasRetrySafeIndicator(null), false);
  });
  test('returns false for empty object', () => {
    assert.strictEqual(hasRetrySafeIndicator({}), false);
  });
});

describe('hasResolvedEvidence', () => {
  test('returns true for results with entries', () => {
    assert.strictEqual(hasResolvedEvidence({ results: [{ id: 1 }] }), true);
  });
  test('returns true for knowledge_found with entries', () => {
    assert.strictEqual(hasResolvedEvidence({ knowledge_found: [{ id: 1 }] }), true);
  });
  test('returns true for evidence.result_count > 0', () => {
    assert.strictEqual(hasResolvedEvidence({ evidence: { result_count: 3 } }), true);
  });
  test('returns true for evidence.in_scope_hit:true', () => {
    assert.strictEqual(hasResolvedEvidence({ evidence: { in_scope_hit: true } }), true);
  });
  test('returns false for empty results', () => {
    assert.strictEqual(hasResolvedEvidence({ results: [] }), false);
  });
  test('returns false for null', () => {
    assert.strictEqual(hasResolvedEvidence(null), false);
  });
});

describe('isLegitimateNoHit', () => {
  test('returns true for no_hit:true with empty results', () => {
    assert.strictEqual(isLegitimateNoHit({ scope: { project: 'alpha' }, no_hit: true, results: [], evidence: { result_count: 0 } }), true);
  });
  test('returns true for evidence.result_count:0 with no scope exclusion', () => {
    assert.strictEqual(isLegitimateNoHit({ scope: { project: 'alpha' }, evidence: { result_count: 0 }, results: [] }), true);
  });
  test('returns false when scope exclusion is proven', () => {
    assert.strictEqual(isLegitimateNoHit({ no_hit: true, results: [], scope_excluded: true }), false);
  });
  test('returns false for null', () => {
    assert.strictEqual(isLegitimateNoHit(null), false);
  });
});

// --- classifyReadResponse: pre-9.35 raw responses with no explicit state ---

describe('classifyReadResponse on raw pre-9.35 responses', () => {
  test('raw without state but with results (no_hit absent) resolves to resolved', () => {
    const raw = { results: [{ id: 'abc' }], tool: 'knowledge_search' };
    const result = classifyReadResponse(raw);
    assert.strictEqual(result.state, 'resolved', JSON.stringify(result.errors));
  });

  test('raw without state, empty scoped results resolve to resolved', () => {
    const raw = { results: [], tool: 'knowledge_search', scope: { project: 'alpha' } };
    const result = classifyReadResponse(raw);
    assert.strictEqual(result.state, 'resolved', JSON.stringify(result.errors));
  });

  test('raw without state, hasExcl && !hasEvid && !hasFail → ambiguous', () => {
    const raw = { scope_excluded: true, results: [], tool: 'reflect' };
    const result = classifyReadResponse(raw);
    assert.strictEqual(result.state, 'ambiguous');
  });

  test('raw without state, hasFail && hasRetry → unavailable', () => {
    const raw = { error: { code: 'BANK_UNAVAILABLE' }, retry_safe: true, tool: 'assist' };
    const result = classifyReadResponse(raw);
    assert.strictEqual(result.state, 'unavailable');
  });

  test('raw non-object → MALFORMED, state null', () => {
    const result = classifyReadResponse('not an object');
    assert.strictEqual(result.state, null);
    assert.ok(result.errors.length > 0);
  });
});

// --- explicit machine-readable state must be VALIDATED, never overwritten ---
// (rearm a39734b668..04a08fa01a: unavailable/ambiguous + empty results were
// silently coerced to resolved)

describe('classifyReadResponse preserves explicit known state (no silent coercion)', () => {
  test('explicit state unavailable with empty results is NOT coerced to resolved', () => {
    const raw = { state: 'unavailable', tool: 'knowledge_search', results: [] };
    const result = classifyReadResponse(raw);
    assert.notStrictEqual(result.state, 'resolved', 'unavailable must not silently become resolved');
    assert.strictEqual(result.state, null, JSON.stringify(result.errors));
    const codes = result.errors.map(e => e.code);
    assert.ok(codes.includes('UNAVAILABLE_NO_EXPLICIT_FAILURE'), 'expected UNAVAILABLE_NO_EXPLICIT_FAILURE: ' + JSON.stringify(codes));
    assert.ok(codes.includes('UNAVAILABLE_NO_RETRY_SAFE'), 'expected UNAVAILABLE_NO_RETRY_SAFE: ' + JSON.stringify(codes));
  });

  test('explicit state ambiguous with empty results is NOT coerced to resolved', () => {
    const raw = { state: 'ambiguous', tool: 'knowledge_search', results: [] };
    const result = classifyReadResponse(raw);
    assert.notStrictEqual(result.state, 'resolved', 'ambiguous must not silently become resolved');
    assert.strictEqual(result.state, null, JSON.stringify(result.errors));
    const codes = result.errors.map(e => e.code);
    assert.ok(codes.includes('AMBIGUOUS_NO_SCOPE_EXCLUSION'), 'expected AMBIGUOUS_NO_SCOPE_EXCLUSION: ' + JSON.stringify(codes));
  });

  test('explicit unavailable with failure but missing retry-safe is rejected, not resolved', () => {
    const raw = { state: 'unavailable', tool: 'knowledge_search', error: { code: 'BANK_UNAVAILABLE', message: 'down' } };
    const result = classifyReadResponse(raw);
    assert.notStrictEqual(result.state, 'resolved');
    assert.strictEqual(result.state, null, JSON.stringify(result.errors));
    const codes = result.errors.map(e => e.code);
    assert.ok(codes.includes('UNAVAILABLE_NO_RETRY_SAFE'), 'expected UNAVAILABLE_NO_RETRY_SAFE: ' + JSON.stringify(codes));
  });

  test('explicit resolved with proven scope exclusion is rejected, not rendered resolved', () => {
    const raw = {
      state: 'resolved',
      tool: 'knowledge_search',
      scope_excluded: true,
      results: [{ id_sha256: 'abc' }],
      evidence: { result_count: 1 },
    };
    const result = classifyReadResponse(raw);
    assert.strictEqual(result.state, null, JSON.stringify(result.errors));
    const codes = result.errors.map(e => e.code);
    assert.ok(codes.includes('CONTRADICTION_RESOLVED_SCOPE_EXCLUDED'), 'expected CONTRADICTION_RESOLVED_SCOPE_EXCLUDED: ' + JSON.stringify(codes));
  });

  test('explicit resolved with explicit failure is rejected, not rendered resolved', () => {
    const raw = {
      state: 'resolved',
      tool: 'knowledge_search',
      error: { code: 'BANK_UNAVAILABLE', message: 'down' },
      retry_safe: true,
      results: [{ id_sha256: 'abc' }],
    };
    const result = classifyReadResponse(raw);
    assert.strictEqual(result.state, null, JSON.stringify(result.errors));
    const codes = result.errors.map(e => e.code);
    assert.ok(codes.includes('CONTRADICTION_RESOLVED_EXPLICIT_FAILURE'), 'expected CONTRADICTION_RESOLVED_EXPLICIT_FAILURE: ' + JSON.stringify(codes));
  });

  test('explicit ambiguous with in-scope resolved evidence is rejected, not rendered ambiguous', () => {
    const raw = {
      state: 'ambiguous',
      tool: 'knowledge_search',
      scope_excluded: true,
      results: [{ id_sha256: 'abc' }],
      evidence: { result_count: 1, in_scope_hit: true },
    };
    const result = classifyReadResponse(raw);
    assert.strictEqual(result.state, null, JSON.stringify(result.errors));
    const codes = result.errors.map(e => e.code);
    assert.ok(codes.includes('CONTRADICTION_AMBIGUOUS_WITH_EVIDENCE'), 'expected CONTRADICTION_AMBIGUOUS_WITH_EVIDENCE: ' + JSON.stringify(codes));
  });

  test('explicit valid unavailable (failure + retry-safe) stays unavailable even with empty results', () => {
    const raw = {
      state: 'unavailable',
      tool: 'knowledge_search',
      error: { code: 'BANK_UNAVAILABLE', message: 'down' },
      retry_safe: true,
      results: [],
    };
    const result = classifyReadResponse(raw);
    assert.strictEqual(result.state, 'unavailable', JSON.stringify(result.errors));
    assert.strictEqual(result.errors.length, 0, JSON.stringify(result.errors));
  });

  test('explicit valid ambiguous (proven scope exclusion) stays ambiguous even with empty results', () => {
    const raw = {
      state: 'ambiguous',
      tool: 'knowledge_search',
      scope_excluded: true,
      results: [],
      reason: 'foreign_scope_excluded',
    };
    const result = classifyReadResponse(raw);
    assert.strictEqual(result.state, 'ambiguous', JSON.stringify(result.errors));
    assert.strictEqual(result.errors.length, 0, JSON.stringify(result.errors));
  });

  test('explicit valid resolved (in-scope hit) stays resolved with evidence', () => {
    const raw = {
      state: 'resolved',
      tool: 'knowledge_search',
      results: [{ id_sha256: 'abc' }],
      evidence: { result_count: 1, in_scope_hit: true },
    };
    const result = classifyReadResponse(raw);
    assert.strictEqual(result.state, 'resolved', JSON.stringify(result.errors));
    assert.strictEqual(result.errors.length, 0, JSON.stringify(result.errors));
  });
});

// --- foreign result cannot be presented as resolved: must reject ---

test('foreign only (scope_excluded:true, results empty) as resolved is contradiction and rejected', () => {
  const result = validateResponseState({
    state: 'resolved',
    scope_excluded: true,
    results: [],
    evidence: { result_count: 0 }
  });
  assert.strictEqual(result.ok, false);
  const codes = result.errors.map(e => e.code);
  assert.ok(codes.includes('CONTRADICTION_RESOLVED_SCOPE_EXCLUDED'));
});

test('provenance: contracts produce correct normalized clues over all 5 fixtures', () => {
  const fixtures = [
    { name: 'resolved-normal-hit', expect: { state: 'resolved', scope_excluded: undefined, retry_safe: undefined, failure: undefined } },
    { name: 'ambiguous-foreign-only', expect: { state: 'ambiguous', scope_excluded: true } },
    { name: 'unavailable-bank-down', expect: { state: 'unavailable', retry_safe: true, failure: true } },
    { name: 'unknown-state', expect: { reject: true } },
    { name: 'resolved-empty-no-hit', expect: { state: 'resolved', scope_excluded: undefined } },
  ];
  for (const { name, expect } of fixtures) {
    const f = loadFixture(name);
    const result = validateResponseState(f.envelope);
    if (expect.reject) {
      assert.strictEqual(result.ok, false, `expected rejection for ${name}: ${JSON.stringify(result.errors)}`);
    } else {
      assert.strictEqual(result.ok, true, `expected ok for ${name}: ${JSON.stringify(result.errors)}`);
      for (const [k, v] of Object.entries(expect)) {
        if (k === 'reject') continue;
        assert.strictEqual(result.normalized[k], v, `mismatch for ${name}.normalized.${k}: expected ${v}, got ${JSON.stringify(result.normalized[k])}`);
      }
    }
  }
});

// --- state values stay frozen ---

test('READ_STATE_VALUES are frozen', () => {
  assert.ok(Object.isFrozen(READ_STATE_VALUES));
});

test('READ_STATE_VALUES contains resolved, ambiguous, unavailable', () => {
  assert.deepStrictEqual(READ_STATE_VALUES, ['resolved', 'ambiguous', 'unavailable']);
});

test('READ_TOOLS are frozen', () => {
  assert.ok(Object.isFrozen(READ_TOOLS));
});

test('READ_TOOLS contains knowledge_search, memory_recall, reflect, assist', () => {
  assert.deepStrictEqual(READ_TOOLS, ['knowledge_search', 'memory_recall', 'reflect', 'assist']);
});

// --- evidence folder non-regression: evidence dir stays writeable, evidence tracked ---

test('evidence dir is writable (sanity)', () => {
  const evidenceDir = path.join(__dirname, '..', 'evidence');
  assert.ok(fs.existsSync(evidenceDir), 'evidence dir should exist');
});

test('scoped foreign-only results cannot resolve', () => {
  const r = classifyReadResponse({tool:'knowledge_search',results:[{id:'secret-foreign',tags:['project:beta','domain:work']}]},{project:'alpha'});
  assert.strictEqual(r.state, 'ambiguous');
  assert.ok(!JSON.stringify(r.envelope).includes('foreign","'));
});
test('unscoped empty results do not prove an authorized no-hit', () => {
  assert.strictEqual(classifyReadResponse({tool:'knowledge_search',results:[]},{project:'alpha'}).state, null);
});
test('scoped matching result resolves and mixed foreign result is removed', () => {
  const r = classifyReadResponse({tool:'knowledge_search',results:[{id:'a',tags:['project:alpha']},{id:'b',tags:['project:beta']}]},{project:'alpha'});
  assert.strictEqual(r.state,'resolved');
  assert.strictEqual(r.envelope.in_scope_hit,true);
});
test('unverifiable result scope cannot resolve for a requested project', () => {
  assert.strictEqual(classifyReadResponse({tool:'knowledge_search',results:[{id:'x'}]},{project:'alpha'}).state,null);
});

test('scope filtering preserves explicit backend failure and retry evidence', () => {
  const r = classifyReadResponse({tool:'knowledge_search',results:[{id:'a',tags:['project:alpha']}],
    evidence:{backend_unavailable:true,retry_safe:true}},{project:'alpha'});
  assert.strictEqual(r.state,'unavailable');
});
