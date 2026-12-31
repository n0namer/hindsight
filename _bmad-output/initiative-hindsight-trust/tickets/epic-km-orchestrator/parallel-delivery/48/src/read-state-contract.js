/**
 * Reusable typed read-response state contract (9.48).
 *
 * Models the 3-state read envelope required by 9.35 for Knowledge Manager
 * read tools (knowledge_search / memory_recall / reflect / assist):
 *   - resolved    : normal in-scope hit, OR a legitimate documented no-hit
 *                   (empty in-scope result) with no proven foreign-only exclusion.
 *   - ambiguous   : proven foreign-only filtered matches / scope exclusion
 *                   demonstrated; never a bare "nothing found".
 *   - unavailable : explicit backend/bank failure + retry-safe indicator;
 *                   no silent fallback.
 *
 * Pure, deterministic, no I/O. CommonJS.
 */

/** @readonly */
const READ_STATES = Object.freeze({
  RESOLVED: 'resolved',
  AMBIGUOUS: 'ambiguous',
  UNAVAILABLE: 'unavailable',
});

const READ_STATE_VALUES = Object.freeze(Object.values(READ_STATES));

/** @readonly */
const READ_TOOLS = Object.freeze([
  'knowledge_search',
  'memory_recall',
  'reflect',
  'assist',
]);

const READ_TOOL_SET = new Set(READ_TOOLS);

/**
 * @typedef {Object} ValidationDiagnostic
 * @property {string} code
 * @property {string} path
 * @property {string} message
 */

/**
 * @typedef {Object} ValidationResult
 * @property {boolean} ok
 * @property {ValidationDiagnostic[]} errors
 * @property {object|null} normalized
 */

function isPlainObject(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function isNonEmptyString(value) {
  return typeof value === 'string' && value.trim().length > 0;
}

function pushError(errors, code, path, message) {
  errors.push({ code, path, message });
}

/**
 * Proven scope exclusion — the ONLY legitimate basis for `ambiguous`.
 * Never inferred from an empty result alone: an explicit machine-readable
 * marker must show foreign-only matches were filtered by scope.
 * @param {object|null} envelope
 * @returns {boolean}
 */
function hasProvenScopeExclusion(envelope) {
  if (!isPlainObject(envelope)) return false;
  if (envelope.scope_excluded === true) return true;
  if (envelope.scope_exclusion_proven === true) return true;
  if (envelope.foreign_only === true) return true;
  if (envelope.excluded_by_scope === true) return true;

  const n = envelope.foreign_matches_excluded;
  if (typeof n === 'number' && Number.isFinite(n) && n > 0) return true;

  const ev = envelope.evidence;
  if (isPlainObject(ev)) {
    if (ev.scope_excluded === true) return true;
    if (ev.scope_exclusion_proven === true) return true;
    if (ev.foreign_only === true) return true;
    if (ev.excluded_by_scope === true) return true;
    if (
      typeof ev.foreign_matches_excluded === 'number' &&
      ev.foreign_matches_excluded > 0
    ) {
      return true;
    }

    // 3.20 strict-search shape: a query targeted a foreign marker, returned an
    // in-scope result, had an EMPTY required_ids set, and no forbidden/foreign
    // fact leaked. This demonstrates the foreign match was filtered by scope.
    // Accepted only when the marker-targeting is machine-readable.
    if (
      ev.foreign_marker_targeted === true &&
      Array.isArray(ev.returned_ids) &&
      Array.isArray(ev.required_ids) &&
      ev.required_ids.length === 0 &&
      ev.forbidden_present === false
    ) {
      return true;
    }
  }

  const reason = envelope.reason;
  if (isNonEmptyString(reason)) {
    const r = reason.toLowerCase();
    if (r === 'foreign_scope_excluded' || r === 'scope_excluded' || r === 'foreign_only') {
      return true;
    }
  }
  return false;
}

/**
 * @param {object|null} envelope
 * @returns {boolean}
 */
function hasRetrySafeIndicator(envelope) {
  if (!isPlainObject(envelope)) return false;
  if (envelope.retry_safe === true) return true;
  if (envelope.retryable === true) return true;
  const ev = envelope.evidence;
  if (isPlainObject(ev)) {
    if (ev.retry_safe === true) return true;
    if (ev.retryable === true) return true;
  }
  return false;
}

/**
 * An explicit backend/bank failure — required for `unavailable`.
 * @param {object|null} envelope
 * @returns {boolean}
 */
function hasExplicitFailure(envelope) {
  if (!isPlainObject(envelope)) return false;
  if (isNonEmptyString(envelope.error)) return true;
  if (
    isPlainObject(envelope.error) &&
    (isNonEmptyString(envelope.error.code) || isNonEmptyString(envelope.error.message))
  ) {
    return true;
  }
  if (isNonEmptyString(envelope.failure)) return true;
  if (envelope.backend_unavailable === true) return true;
  if (envelope.bank_unavailable === true) return true;
  const ev = envelope.evidence;
  if (isPlainObject(ev)) {
    if (ev.backend_unavailable === true) return true;
    if (ev.bank_unavailable === true) return true;
    if (isNonEmptyString(ev.error)) return true;
  }
  return false;
}

/**
 * Legitimate in-scope evidence — the basis for `resolved` on a hit.
 * @param {object|null} envelope
 * @returns {boolean}
 */
function hasResolvedEvidence(envelope) {
  if (!isPlainObject(envelope)) return false;
  if (Array.isArray(envelope.results) && envelope.results.length > 0) return true;
  if (Array.isArray(envelope.knowledge_found) && envelope.knowledge_found.length > 0) return true;
  if (Array.isArray(envelope.evidence_items) && envelope.evidence_items.length > 0) return true;
  if (isPlainObject(envelope.evidence)) {
    const ev = envelope.evidence;
    if (Array.isArray(ev.results) && ev.results.length > 0) return true;
    if (Array.isArray(ev.knowledge_found) && ev.knowledge_found.length > 0) return true;
    if (typeof ev.result_count === 'number' && ev.result_count > 0) return true;
    if (ev.in_scope_hit === true) return true;
  }
  if (envelope.in_scope_hit === true) return true;
  return false;
}

/**
 * A legitimate documented no-hit (resolved + empty): an explicitly in-scope
 * empty result with NO proven scope exclusion. Without the marker we do not
 * guess — the envelope must say no_hit or carry an empty evidence shape.
 * @param {object|null} envelope
 * @returns {boolean}
 */
function isLegitimateNoHit(envelope) {
  if (!isPlainObject(envelope)) return false;
  const ev = envelope.evidence;
  const emptyResults = Array.isArray(envelope.results) && envelope.results.length === 0;
  const emptyKF = Array.isArray(envelope.knowledge_found) && envelope.knowledge_found.length === 0;
  const emptyEvidenceItems = Array.isArray(envelope.evidence_items) && envelope.evidence_items.length === 0;
  const explicitNoHit =
    envelope.no_hit === true ||
    (isPlainObject(ev) && ev.result_count === 0) ||
    (isPlainObject(ev) && ev.no_hit === true);

  const hasAnyEmptySignal = emptyResults || emptyKF || emptyEvidenceItems || explicitNoHit;
  if (!hasAnyEmptySignal) return false;
  if (hasProvenScopeExclusion(envelope)) return false;
  return true;
}

/**
 * Validate a read-response state envelope. Returns { ok, errors, normalized }.
 * No I/O, no side effects. Any unknown state, malformed type, or
 * contradictory state/evidence yields ok:false with diagnostic errors.
 * @param {unknown} envelope
 * @returns {ValidationResult}
 */
function validateResponseState(envelope) {
  const errors = [];

  if (envelope === null || envelope === undefined) {
    pushError(errors, 'MISSING_ENVELOPE', '', 'envelope is null or undefined');
    return { ok: false, errors, normalized: null };
  }

  if (typeof envelope !== 'object' || Array.isArray(envelope)) {
    pushError(errors, 'MALFORMED_TYPE', 'envelope', 'envelope must be a plain object');
    return { ok: false, errors, normalized: null };
  }

  const state = envelope.state;
  if (typeof state !== 'string' || state.trim() === '') {
    pushError(errors, 'MISSING_STATE', 'state', 'state is required and must be a non-empty string');
    return { ok: false, errors, normalized: null };
  }

  if (!READ_STATE_VALUES.includes(state)) {
    pushError(
      errors,
      'UNKNOWN_STATE',
      'state',
      `unknown state "${state}"; expected one of ${READ_STATE_VALUES.join(', ')}`
    );
    return { ok: false, errors, normalized: null };
  }

  if (isNonEmptyString(envelope.tool) && !READ_TOOL_SET.has(envelope.tool)) {
    pushError(
      errors,
      'UNKNOWN_TOOL',
      'tool',
      `unknown tool "${envelope.tool}"; expected one of ${READ_TOOLS.join(', ')}`
    );
  }

  if (state === READ_STATES.RESOLVED) {
    if (hasProvenScopeExclusion(envelope)) {
      pushError(
        errors,
        'CONTRADICTION_RESOLVED_SCOPE_EXCLUDED',
        'state',
        'resolved state with proven scope exclusion: must be ambiguous'
      );
    }
    if (hasExplicitFailure(envelope)) {
      pushError(
        errors,
        'CONTRADICTION_RESOLVED_EXPLICIT_FAILURE',
        'state',
        'resolved state with explicit failure: must be unavailable'
      );
    }
    if (!hasResolvedEvidence(envelope) && !isLegitimateNoHit(envelope)) {
      pushError(
        errors,
        'RESOLVED_NO_LEGITIMATE_EVIDENCE',
        'state',
        'resolved state requires either in-scope evidence or an explicit no-hit without scope exclusion'
      );
    }
  }

  if (state === READ_STATES.AMBIGUOUS) {
    if (!hasProvenScopeExclusion(envelope)) {
      pushError(
        errors,
        'AMBIGUOUS_NO_SCOPE_EXCLUSION',
        'state',
        'ambiguous state requires proven scope exclusion (scope_excluded, foreign_only, empty required_ids with forbidden absent, etc.)'
      );
    }
    if (hasResolvedEvidence(envelope)) {
      pushError(
        errors,
        'CONTRADICTION_AMBIGUOUS_WITH_EVIDENCE',
        'state',
        'ambiguous state must not carry in-scope resolved evidence'
      );
    }
  }

  if (state === READ_STATES.UNAVAILABLE) {
    if (!hasExplicitFailure(envelope)) {
      pushError(
        errors,
        'UNAVAILABLE_NO_EXPLICIT_FAILURE',
        'state',
        'unavailable state requires an explicit failure (error, backend_unavailable, bank_unavailable, etc.)'
      );
    }
    if (!hasRetrySafeIndicator(envelope)) {
      pushError(
        errors,
        'UNAVAILABLE_NO_RETRY_SAFE',
        'state',
        'unavailable state requires a retry-safe indicator (retry_safe: true or retryable: true)'
      );
    }
  }

  const normalized = {
    state,
    tool: typeof envelope.tool === 'string' ? envelope.tool : undefined,
    evidence: isPlainObject(envelope.evidence) ? envelope.evidence : undefined,
    scope_excluded: hasProvenScopeExclusion(envelope) ? true : undefined,
    retry_safe: hasRetrySafeIndicator(envelope) ? true : undefined,
    failure: hasExplicitFailure(envelope) ? true : undefined,
    in_scope_hit: hasResolvedEvidence(envelope) ? true : undefined,
  };

  return {
    ok: errors.length === 0,
    errors,
    normalized: errors.length === 0 ? normalized : null,
  };
}

/**
 * Pure mapper/classifier over a raw read-tool response. If the raw already
 * carries a machine-readable `state`, it is validated against the contract.
 * Callers may omit `state` for a pre-9.35 raw response; classification then
 * runs the same evidence rules and returns the derived first-class state when
 * evidence is conclusive, otherwise state:null with a diagnostic.
 * @param {unknown} raw
 * @param {object} [ctx]
 * @returns {{state: (string|null), envelope: (object|null), errors: ValidationDiagnostic[], diagnostics: ValidationDiagnostic[]}}
 */
function classifyReadResponse(raw, ctx) {
  const errors = [];
  if (!isPlainObject(raw)) {
    pushError(errors, 'MALFORMED', 'classify', 'raw must be a plain object');
    return { state: null, envelope: null, errors, diagnostics: errors };
  }

  const state = raw.state;
  if (typeof state !== 'undefined' && (typeof state !== 'string' || !READ_STATE_VALUES.includes(state))) {
    pushError(
      errors,
      'UNKNOWN_STATE',
      'classify',
      `state "${state}" is explicitly invalid and cannot be coerced to any known value`
    );
    pushError(
      errors,
      'UNKNOWN_OR_MISSING_STATE',
      'classify',
      `no machine-readable state found (raw has "${state}") and evidence is not conclusive`
    );
    return { state: null, envelope: raw, errors, diagnostics: errors };
  }

  const hasExcl = hasProvenScopeExclusion(raw);
  const hasFail = hasExplicitFailure(raw);
  const hasEvid = hasResolvedEvidence(raw);
  const hasNoHit = isLegitimateNoHit(raw);

  if (hasFail && hasRetrySafeIndicator(raw)) {
    raw = { ...raw, state: READ_STATES.UNAVAILABLE };
  } else if (hasExcl && !hasEvid && !hasFail) {
    raw = { ...raw, state: READ_STATES.AMBIGUOUS };
  } else if (hasEvid || hasNoHit) {
    raw = { ...raw, state: READ_STATES.RESOLVED };
  }

  if (!READ_STATE_VALUES.includes(raw.state)) {
    pushError(
      errors,
      'UNKNOWN_OR_MISSING_STATE',
      'classify',
      `no machine-readable state found (raw has "${raw.state}") and evidence is not conclusive`
    );
    return { state: null, envelope: raw, errors, diagnostics: errors };
  }

  const result = validateResponseState(raw);
  const mergedErrors = [...errors, ...result.errors];

  return {
    state: result.ok ? result.normalized.state : null,
    envelope: result.ok ? result.normalized : raw,
    errors: mergedErrors,
    diagnostics: mergedErrors,
  };
}

module.exports = {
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
};

// node smoke
if (require.main === module) {
  const ok = validateResponseState({
    state: 'resolved',
    tool: 'knowledge_search',
    evidence: { result_count: 1, in_scope_hit: true },
  });
  if (!ok.ok) {
    console.error('VALIDATION FAILED:', JSON.stringify(ok));
    process.exit(1);
  }
}
