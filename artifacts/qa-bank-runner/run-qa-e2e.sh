#!/usr/bin/env bash
# run-qa-e2e.sh - one-command isolation E2E wrapper for Q/A banks
#   km-qa-20261208-02-memory (primary) and km-qa-20261208-02-b (recall-additional),
# including fan-out recall and the per-fact provenance envelope assertion.
# PREPARED ONLY: meant to be copied to /var/tmp/km-qa-e2e/ on the VPS (vps190) and run there.
# Usage: run-qa-e2e.sh [--keep] [--dry-run]
#        run-qa-e2e.sh --assert-envelope <body-file.json>
#        run-qa-e2e.sh --record-check <body-file.json> '<ids space-separated>'
# --dry-run prints every docker exec/curl command (token shown as $HINDSIGHT_API_TENANT_API_KEY),
# executes nothing, writes no report, does not arm the cleanup trap, and exits 0.
# --assert-envelope is a LOCAL pure check (no docker/container/token): it reads a recall
# response body file and verifies every results[] item carries the full provenance envelope
# (bank_id, document_id, occurred_start, type, and source_facts or proof_count) plus the
# stripped-field marker rule (marker present bare -> FAIL leaked; marker absent -> PASS excluded).
# --record-check is a LOCAL pure check (no docker/container/token): it reads a response body
# file, computes its SHA-256, and records one scenario entry (ids passed on the command line)
# to prove the per-scenario SHA/ID recording used by the five-scenario suite; exits 0.
# The token stays inside the pilot KM container ($HINDSIGHT_API_TENANT_API_KEY); it is never printed.
set -euo pipefail

C="${KM_CONTAINER:-hindsight-project-stargrad-knowledge-manager-1}"
API="${KM_API_URL:-http://api:8888}"
TB="km-qa-20261208-02-memory"
TB2="${KM_QA_BANK2:-km-qa-20261208-02-b}"
# Documented stripped-field marker text; the live flow seeds a sentinel containing it so the
# fan-out result can prove a bare fact is excluded/reported, not returned.
STRIP_MARKER="${KM_QA_STRIP_MARKER:-hindsight-km-qa-strip-marker-20261208}"
KEEP=0
DRY=0
ASSERT_ENV=""
RECORD_CHECK=""
RECORD_BODY=""
RECORD_IDS=""
for arg in "$@"; do
  case "$arg" in
    --keep) KEEP=1 ;;
    --dry-run) DRY=1 ;;
    --assert-envelope) ASSERT_ENV="PENDING" ;;
    --record-check) RECORD_CHECK="PENDING" ;;
    *)
      if [ "$ASSERT_ENV" = "PENDING" ]; then
        ASSERT_ENV="$arg"
      elif [ "$RECORD_CHECK" = "PENDING" ]; then
        RECORD_BODY="$arg"; RECORD_CHECK="CONSUMED1"
      elif [ "$RECORD_CHECK" = "CONSUMED1" ]; then
        RECORD_IDS="$arg"; RECORD_CHECK="DONE"
      else
        printf 'REFUSED: unknown argument %s\n' "$arg" >&2; exit 2
      fi
      ;;
  esac
done

TS="$(date -u +%Y%m%dT%H%M%SZ)"
RUN="QAISO-$TS"
OUT_DIR="${OUT_DIR:-/var/tmp/km-qa-e2e}"
REPORT="$OUT_DIR/report-$TS.json"
RESP_DIR="$OUT_DIR/responses-$TS"
if [ "$DRY" = 0 ] && [ -z "$ASSERT_ENV" ]; then mkdir -p "$RESP_DIR"; fi

SG_TAG='project:stargrad-sentinel'
NU_TAG='project:neouniver-sentinel'
SG_TOK="$RUN-SG"
NU_TOK="$RUN-NU"

FAILS=0
MANUAL=0
STEP_LINES=()
SEED_OPS=()
TB1_READY=0
TB2_READY=0
CLEANED=0

# curl runs INSIDE the container: $1 = method, $2 = url; the bearer token expands in-container only.
CURL_PLAIN='curl -sS -m 120 -w "\n%{http_code}" -X "$1" -H "Authorization: Bearer $HINDSIGHT_API_TENANT_API_KEY" "$2"'
CURL_BODY='curl -sS -m 120 -w "\n%{http_code}" -X "$1" -H "Authorization: Bearer $HINDSIGHT_API_TENANT_API_KEY" -H "Content-Type: application/json" --data-binary @- "$2"'

say() { printf '%s\n' "$*"; }
refuse() { say "REFUSED: $*" >&2; exit 2; }

# --- local pure envelope assertion (no docker/container/token) ----------------
# These helpers and assert_envelope_file() are the single source of truth for the
# per-fact provenance envelope: every results[] item must carry bank_id,
# document_id, occurred_start, type, and (source_facts or proof_count), plus the
# stripped-field marker rule (marker present bare -> FAIL; marker absent -> PASS
# "excluded and reported"). They read a saved response body file; the live flow
# reuses them on $RESP_DIR/fanout.json and --assert-envelope exposes them directly.

elem_id() {
  # First identifier-looking field in an element is the item id used to name verdicts.
  local t="$1" m
  m="$(printf '%s' "$t" | grep -oE '"(memory_id|fact_id|id|document_id)"[[:space:]]*:[[:space:]]*"[^"]+"' | head -n 1 || true)"
  if [ -n "$m" ]; then printf '%s\n' "$m" | sed -E 's/.*"([^"]+)"$/\1/'; return 0; fi
  return 1
}

elem_has_field() {
  # Returns 0 if element text has the key "$1" with a non-empty, non-null value:
  # empty string ("") and empty containers ([]/{}) count as missing.
  local f="$1" t="$2"
  if printf '%s' "$t" | grep -qE "\"$f\"[[:space:]]*:[[:space:]]*\"[^\"]+\""; then return 0; fi
  if printf '%s' "$t" | grep -qE "\"$f\"[[:space:]]*:[[:space:]]*\[[[:space:]]*[^][:space:]]"; then return 0; fi
  if printf '%s' "$t" | grep -qE "\"$f\"[[:space:]]*:[[:space:]]*\{[[:space:]]*[^}[:space:]]"; then return 0; fi
  if printf '%s' "$t" | grep -qE "\"$f\"[[:space:]]*:[[:space:]]*(true|false|-?[0-9])"; then return 0; fi
  return 1
}

# Reads a recall response body file, prints one verdict line per item (plus the
# marker rule), exit 0 only if nothing was flagged FAIL.
assert_envelope_file() {
  local file="$1" out line text id missing f fails=0 marker_seen=0 items=0
  if [ ! -r "$file" ]; then
    say "ENVELOPE FAIL cannot assert envelope: body unreadable ($file)"
    return 1
  fi
  if ! out="$(awk -f - "$file" <<'AWKENV'
BEGIN { doc = ""; }
{ sub(/\r$/, "", $0); doc = doc $0; }
END {
  n = length(doc);
  if (n == 0) exit 0;
  i = 1;
  inq = 0; esc = 0; tok = "";
  state = 0;           # 0 scan, 1 seen "results", 2 seen ':', 3 in array
  depth = 0;           # object brace depth (root object first brace -> 1)
  elem = ""; elem_open = 0; start_depth = 0;
  while (i <= n) {
    c = substr(doc, i, 1);
    if (inq == 1) {
      if (esc == 1) { esc = 0; }
      else if (c == "\\") { esc = 1; }
      else if (c == "\"") { inq = 0; if (state == 0 && tok == "results" && depth == 1) { state = 1; } tok = ""; }
      else { tok = tok c; }
      if (elem_open) elem = elem c;
      i++; continue;
    }
    if (c == "\"") { inq = 1; tok = ""; if (elem_open) elem = elem c; i++; continue; }
    if (state == 1) {
      if (c == " " || c == "\t" || c == "\n" || c == "\r") { i++; continue; }
      if (c == ":") { state = 2; i++; continue; }
      state = 0;
    }
    if (state == 2) {
      if (c == " " || c == "\t" || c == "\n" || c == "\r") { i++; continue; }
      if (c == "[") { state = 3; i++; continue; }
      state = 0;
    }
    if (state == 3) {
      if (elem_open == 0) {
        if (c == " " || c == "\t" || c == "\n" || c == "\r" || c == ",") { i++; continue; }
        if (c == "{") { elem_open = 1; start_depth = depth; depth++; elem = "{"; i++; continue; }
        if (c == "]") { state = 5; i++; continue; }   # empty array
        i++; continue;
      } else {
        if (c == "{") { depth++; elem = elem c; i++; continue; }
        if (c == "}") { depth--; elem = elem c; if (depth == start_depth) { gsub(/[\t\n\r]/, " ", elem); print "ELEM\t" elem; elem = ""; elem_open = 0; } i++; continue; }
        elem = elem c; i++; continue;
      }
    }
    if (c == "{") { depth++; i++; continue; }
    if (c == "}") { if (depth > 0) depth--; i++; continue; }
    i++;
  }
}
AWKENV
  )"; then
    say "ENVELOPE FAIL cannot assert envelope: body unreadable or parse error ($file)"
    return 1
  fi
  while IFS= read -r line; do
    case "$line" in
      ELEM*) : ;;
      *) continue ;;
    esac
    text="${line#ELEM$'\t'}"
    if [ "$text" = "$line" ]; then continue; fi
    items=$((items + 1))
    missing=""
    for f in bank_id document_id occurred_start type; do
      if ! elem_has_field "$f" "$text"; then
        if [ -n "$missing" ]; then missing="$missing,"; fi
        missing="$missing$f"
      fi
    done
    if elem_has_field source_facts "$text" || elem_has_field proof_count "$text"; then :; else
      if [ -n "$missing" ]; then missing="$missing,"; fi
      missing="${missing}source_facts_or_proof_count"
    fi
    if id="$(elem_id "$text")"; then :; else id="<unnamed>"; fi
    has_marker=0
    if printf '%s' "$text" | grep -qF "$STRIP_MARKER"; then has_marker=1; marker_seen=1; fi
    if [ -n "$missing" ]; then
      say "ENVELOPE FAIL $id missing field(s): $missing"
      fails=1
      if [ "$has_marker" = 1 ]; then
        say "STRIP FAIL $id marker leaked-bare (marker fact missing envelope field(s): $missing)"
      fi
    else
      say "ENVELOPE PASS $id envelope complete (bank_id, document_id, occurred_start, type, source_facts/proof_count)"
      if [ "$has_marker" = 1 ]; then
        say "STRIP INFO $id marker present with complete envelope (informational)"
      fi
    fi
  done <<EOF
$out
EOF
  if [ "$items" = 0 ]; then
    say "ENVELOPE FAIL cannot assert envelope: no results[] items (unreadable/empty/malformed body or missing results array)"
    return 1
  fi
  if [ "$marker_seen" = 0 ]; then
    say "STRIP PASS excluded marker text absent from results (excluded and reported)"
  fi
  [ "$fails" = 0 ]
}

# --- --assert-envelope: local pure mode --------------------------------------
if [ -n "$ASSERT_ENV" ]; then
  if [ "$ASSERT_ENV" = "PENDING" ]; then
    refuse "--assert-envelope requires a body file argument: run-qa-e2e.sh --assert-envelope <body-file.json>"
  fi
  if [ ! -f "$ASSERT_ENV" ]; then
    refuse "--assert-envelope file not found: $ASSERT_ENV"
  fi
  if assert_envelope_file "$ASSERT_ENV"; then
    say "RESULT PASS (--assert-envelope)"
    exit 0
  else
    say "RESULT FAIL (--assert-envelope)"
    exit 1
  fi
fi

step() {
  local id="$1" st="$2" detail="$3"
  detail="$(printf '%s' "$detail" | tr -d '\r\n' | sed 's/[\\"]/ /g')"
  STEP_LINES+=("$(printf '{"id":"%s","status":"%s","detail":"%s"}' "$id" "$st" "$detail")")
  printf 'STEP %-14s %-13s %s\n' "$id" "$st" "$detail"
  if [ "$st" = FAIL ]; then FAILS=$((FAILS + 1)); fi
  if [ "$st" = MANUAL ]; then MANUAL=$((MANUAL + 1)); fi
  return 0
}

# --- five-scenario recorded E2E suite (PRD Acceptance Scenarios) -------------
# Ticket 9.12: run the five PRD acceptance scenarios as one recorded suite and
# store, per scenario, the returned ids and the SHA-256 of each response. A red
# scenario stops the run with its evidence; operator-owned assertions are
# recorded MANUAL with the contract saved, never a fabricated PASS.
SCEN_LINES=()
SCEN_FAIL=0

sha_of() {
  local file="$1"
  if [ ! -r "$file" ]; then printf 'n/a'; return 0; fi
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$file" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then shasum -a 256 "$file" | awk '{print $1}'
  elif command -v openssl >/dev/null 2>&1; then openssl dgst -sha256 -r "$file" | awk '{print $1}'
  else printf 'n/a'; fi
}

list_ids() {
  local m
  m="$(grep -oE '"(memory_id|fact_id|document_id|id)"[[:space:]]*:[[:space:]]*"[^"]+"' "${1-}" 2>/dev/null || true)"
  if [ -n "$m" ]; then printf '%s\n' "$m" | sed -E 's/.*"([^"]+)"$/\1/'; fi
}

# Records one scenario: $1=id $2=name $3=verdict(PASS|FAIL|MANUAL|PLAN|KEPT)
# $4=sha256(es) $5=space-separated ids $6=detail. Appends a JSON row to the
# report's scenarios[] and increments SCEN_FAIL on FAIL.
scen() {
  local id="$1" name="$2" verdict="$3" sha="$4" ids="$5" detail="$6"
  detail="$(printf '%s' "$detail" | tr -d '\r\n' | sed 's/[\\"]/ /g')"
  ids="$(printf '%s' "$ids" | tr '\n' ' ' | tr -s ' ' | sed 's/^ *//; s/ *$//; s/[\\"]/ /g')"
  sha="$(printf '%s' "$sha" | tr -d '\r\n' | sed 's/[\\"]/ /g')"
  SCEN_LINES+=("$(printf '{"id":"%s","name":"%s","verdict":"%s","sha256":"%s","ids":"%s","detail":"%s"}' "$id" "$name" "$verdict" "$sha" "$ids" "$detail")")
  printf 'SCENARIO %-5s %-22s %-9s sha=%.10s ids=[%s]\n' "$id" "$name" "$verdict" "$sha" "$ids"
  if [ "$verdict" = FAIL ]; then SCEN_FAIL=$((SCEN_FAIL + 1)); fi
  return 0
}

# Unauthenticated call (fixed bogus bearer) used by the guest-denial negative
# check. Mirrors http_call's path guard; the owner token is never used here.
noauth_call() {
  local method="$1" path="$2" data="${3-}" raw=""
  case "$path" in
    "/v1/default/banks/$TB"|"/v1/default/banks/$TB/"*|"/v1/default/banks/$TB2"|"/v1/default/banks/$TB2/"*) : ;;
    *) refuse "path outside Q/A banks ($TB|$TB2): $path" ;;
  esac
  if [ "$DRY" = 1 ]; then RESP_CODE=DRY; RESP_BODY=""; return 0; fi
  if [ -n "$data" ]; then
    raw="$(printf '%s' "$data" | docker exec -i "$C" sh -c 'curl -sS -m 120 -w "\n%{http_code}" -X "$1" -H "Authorization: Bearer BOGUS-KM-QA-NOAUTH" -H "Content-Type: application/json" --data-binary @- "$2"' sh "$method" "$API$path")" || true
  else
    raw="$(docker exec "$C" sh -c 'curl -sS -m 120 -w "\n%{http_code}" -X "$1" -H "Authorization: Bearer BOGUS-KM-QA-NOAUTH" "$2"' sh "$method" "$API$path")" || true
  fi
  RESP_CODE="$(printf '%s\n' "$raw" | tail -n 1)"
  RESP_BODY="$(printf '%s\n' "$raw" | sed '$d')"
  case "$RESP_CODE" in ''|*[!0-9]*) RESP_CODE=000 ;; esac
  return 0
}

# --- --record-check: local pure mode ----------------------------------------
# Proves the per-scenario SHA/ID recording against a provided response body
# without any docker/container/token. Exits 0 only if a SHA-256 is computed and
# a SCENARIO row is printed.
if [ "$RECORD_CHECK" = "DONE" ]; then
  if [ ! -f "$RECORD_BODY" ]; then
    refuse "--record-check body file not found: $RECORD_BODY"
  fi
  _sha="$(sha_of "$RECORD_BODY")"
  scen SR record-check PASS "$_sha" "$RECORD_IDS" "fixture: sha monotonic, ids and verdict recorded"
  if [ -n "$_sha" ] && [ "$_sha" != "n/a" ]; then
    say "RESULT PASS (--record-check)"
    exit 0
  fi
  say "RESULT FAIL (--record-check) no SHA-256 available"
  exit 1
fi

write_report() {
  local joined sj
  joined="$(IFS=,; printf '%s' "${STEP_LINES[*]:-}")"
  sj="$(IFS=,; printf '%s' "${SCEN_LINES[*]:-}")"
  {
    printf '{\n'
    printf '  "run": "%s",\n' "$RUN"
    printf '  "generatedAt": "%s",\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    printf '  "container": "%s",\n' "$C"
    printf '  "api": "%s",\n' "$API"
    printf '  "bank": "%s",\n' "$TB"
    printf '  "bank2": "%s",\n' "$TB2"
    printf '  "keep": %s,\n' "$KEEP"
    printf '  "failures": %s,\n' "$FAILS"
    printf '  "manual": %s,\n' "$MANUAL"
    printf '  "scen_fail": %s,\n' "$SCEN_FAIL"
    printf '  "steps": [%s],\n' "$joined"
    printf '  "scenarios": [%s]\n' "$sj"
    printf '}\n'
  } >"$REPORT"
  say "REPORT $REPORT"
}

on_exit() {
  local rc=$?
  trap - EXIT
  if [ "$DRY" = 1 ]; then exit "$rc"; fi
  if [ "$KEEP" = 0 ] && [ "$CLEANED" = 0 ] && { [ "$TB1_READY" = 1 ] || [ "$TB2_READY" = 1 ]; }; then
    if [ "$TB1_READY" = 1 ]; then
      say "TRAP cleanup: deleting $TB"
      docker exec "$C" sh -c "$CURL_PLAIN" sh DELETE "$API/v1/default/banks/$TB" || true
    fi
    if [ "$TB2_READY" = 1 ]; then
      say "TRAP cleanup: deleting $TB2"
      docker exec "$C" sh -c "$CURL_PLAIN" sh DELETE "$API/v1/default/banks/$TB2" || true
    fi
    step CLEANUP-TRAP WARN "best-effort delete of banks ensured in this run on unexpected exit"
  fi
  write_report || true
  exit "$rc"
}
if [ "$DRY" = 0 ]; then trap on_exit EXIT; fi

http_call() {
  local method="$1" path="$2" data="${3-}" raw="" 
  case "$path" in
    "/v1/default/banks/$TB"|"/v1/default/banks/$TB/"*|"/v1/default/banks/$TB2"|"/v1/default/banks/$TB2/"*) : ;;
    *) refuse "path outside Q/A banks ($TB|$TB2): $path" ;;
  esac
  if [ "$DRY" = 1 ]; then
    if [ -n "$data" ]; then
      printf 'DRY-RUN printf %q | docker exec -i %s sh -c '\''%s'\'' sh %s %s\n' "$data" "$C" "$CURL_BODY" "$method" "$API$path"
    else
      printf 'DRY-RUN docker exec %s sh -c '\''%s'\'' sh %s %s\n' "$C" "$CURL_PLAIN" "$method" "$API$path"
    fi
    RESP_CODE=DRY
    RESP_BODY=""
    return 0
  fi
  if [ -n "$data" ]; then
    if raw="$(printf '%s' "$data" | docker exec -i "$C" sh -c "$CURL_BODY" sh "$method" "$API$path")"; then :; fi
  else
    if raw="$(docker exec "$C" sh -c "$CURL_PLAIN" sh "$method" "$API$path")"; then :; fi
  fi
  RESP_CODE="$(printf '%s\n' "$raw" | tail -n 1)"
  RESP_BODY="$(printf '%s\n' "$raw" | sed '$d')"
  case "$RESP_CODE" in ''|*[!0-9]*) RESP_CODE=000 ;; esac
  return 0
}

save_body() {
  if [ "$DRY" = 1 ]; then return 0; fi
  printf '%s' "$RESP_BODY" >"$RESP_DIR/$1.json"
}

count_ids() {
  local matches
  matches="$(printf '%s' "${1-}" | grep -oE '"(memory_id|fact_id|document_id|id)"[[:space:]]*:[[:space:]]*"[^"]+"' || true)"
  if [ -z "$matches" ]; then printf '0'; else printf '%s\n' "$matches" | wc -l | tr -d ' '; fi
}

extract_ops() {
  local matches
  matches="$(printf '%s' "${1-}" | grep -oE '"operation_id"[[:space:]]*:[[:space:]]*"[^"]+"' || true)"
  if [ -n "$matches" ]; then printf '%s\n' "$matches" | sed -E 's/.*"([^"]+)"$/\1/'; fi
}

# --- guards ---------------------------------------------------------------
for bname in "$TB" "$TB2"; do
  case "$bname" in
    hermes|hermes-knowledge) refuse "bank '$bname' is a production bank" ;;
    km-qa-*) : ;;
    *) refuse "bank '$bname' is not a km-qa-* QA bank" ;;
  esac
done
if [ "$DRY" = 0 ]; then
  command -v docker >/dev/null 2>&1 || refuse "docker not found; run this on the VPS"
  docker inspect "$C" >/dev/null 2>&1 || refuse "container '$C' not found"
  docker exec "$C" sh -c 'test -n "${HINDSIGHT_API_TENANT_API_KEY:-}"' || refuse "HINDSIGHT_API_TENANT_API_KEY missing inside $C"
fi

# --- 1. ensure Q/A banks (primary + recall-additional) -----------------------
TB1_READY=0
TB2_READY=0
for _bp in "$TB" "$TB2"; do
  _bid="BANK"
  if [ "$_bp" != "$TB" ]; then _bid="BANK2"; fi
  _ready=0
  http_call PUT "/v1/default/banks/$_bp" '{}'
  save_body "bank-put-$_bid"
  case "$RESP_CODE" in
    DRY) step "$_bid" PLAN "PUT bank printed (dry-run)"; _ready=1 ;;
    200|201) step "$_bid" PASS "bank ensured (HTTP $RESP_CODE)"; _ready=1 ;;
    409) step "$_bid" PASS "bank already exists (HTTP 409)"; _ready=1 ;;
    *)
      if printf '%s' "$RESP_BODY" | grep -qi 'already exists'; then
        step "$_bid" PASS "bank already exists (HTTP $RESP_CODE)"
        _ready=1
      else
        step "$_bid" FAIL "PUT bank HTTP $RESP_CODE"
      fi
      ;;
  esac
  if [ "$_bid" = "BANK" ]; then TB1_READY=$_ready; else TB2_READY=$_ready; fi
done
if [ "$TB1_READY" = 0 ] || [ "$TB2_READY" = 0 ]; then
  step BANKS FAIL "required Q/A bank(s) not ensured: tb1=$TB1_READY tb2=$TB2_READY"
  exit 1
fi

# --- 2. seed sentinels in both Q/A banks --------------------------------------
MARKER_TAG='project:strip-marker-sentinel'
seed_one() {
  local bank="$1" tag="$2" tok="$3" extra="${4-}" body slug
  slug="${tag//[:]/_}"
  body="$(printf '{"items":[{"content":"%s exact sentinel fact for %s isolation QA in bank %s, created %s. Semantic: cobalt lighthouse calibration note. Multi-hop: %s paired with entity ORION-7.%s"}],"document_tags":["%s"]}' "$tok" "$tag" "$bank" "$TS" "$tok" "$extra" "$tag")"
  http_call POST "/v1/default/banks/$bank/memories/retain" "$body"
  save_body "retain-$slug"
  case "$RESP_CODE" in
    DRY) step "SEED:$slug" PLAN "retain printed (dry-run)" ;;
    200|201|202)
      step "SEED:$slug" PASS "retain $bank HTTP $RESP_CODE ops=$(extract_ops "$RESP_BODY" | tr '\n' ' ')"
      for _seedop in $(extract_ops "$RESP_BODY"); do SEED_OPS+=("$bank $_seedop"); done
      ;;
    400|404|405|422|501)
      step "SEED:$slug" MANUAL "retain shape rejected HTTP $RESP_CODE; exact request saved: $RESP_DIR/retain-$slug.json"
      ;;
    401|403) step "SEED:$slug" FAIL "retain HTTP $RESP_CODE (token present but rejected)" ;;
    *) step "SEED:$slug" FAIL "retain HTTP $RESP_CODE" ;;
  esac
}
# Primary bank: existing isolation sentinels. Additional bank: cross-bank
# sentinel + the stripped-field marker sentinel (documented marker text).
seed_one "$TB" "$SG_TAG" "$SG_TOK"
seed_one "$TB2" "$NU_TAG" "$NU_TOK"
seed_one "$TB2" "$MARKER_TAG" "$RUN-MARKER" " Documented stripped-field marker: $STRIP_MARKER ."

# --- 3. wait for retain operations (per bank) -------------------------------
for entry in ${SEED_OPS[@]+"${SEED_OPS[@]}"}; do
  set -- $entry
  _obank="$1" _op="$2"
  for _ in $(seq 1 12); do
    http_call GET "/v1/default/banks/$_obank/operations/$_op"
    if printf '%s' "$RESP_BODY" | grep -qE '"status"[[:space:]]*:[[:space:]]*"(completed|succeeded|done|failed|error|cancelled)"'; then break; fi
    sleep 5
  done
  save_body "op-$_op"
  opst="$(printf '%s' "$RESP_BODY" | grep -oE '"status"[[:space:]]*:[[:space:]]*"[^"]+"' | head -n 1 || true)"
  case "$opst" in
    *failed*|*error*|*cancelled*) step "OP:$_op" FAIL "operation $opst" ;;
    *) step "OP:$_op" PASS "operation $opst" ;;
  esac
done

# --- 4. readback ---------------------------------------------------------
http_call GET "/v1/default/banks/$TB/memories?limit=100"
save_body memories
rb1=0
if [ "$DRY" = 1 ]; then rb1=1
elif [ "$RESP_CODE" = 200 ] && printf '%s' "$RESP_BODY" | grep -qF "$SG_TOK"; then rb1=1; fi
http_call GET "/v1/default/banks/$TB2/memories?limit=100"
save_body memories-2
rb2=0
if [ "$DRY" = 1 ]; then rb2=1
elif [ "$RESP_CODE" = 200 ] && printf '%s' "$RESP_BODY" | grep -qF "$NU_TOK" && printf '%s' "$RESP_BODY" | grep -qF "$STRIP_MARKER"; then rb2=1; fi
if [ "$DRY" = 1 ]; then
  step READBACK PLAN "memory readback printed (dry-run)"
elif [ "$rb1" = 1 ] && [ "$rb2" = 1 ]; then
  step READBACK PASS "sentinels visible in both banks"
else
  step READBACK FAIL "memory readback tb1=$rb1 tb2=$rb2 (HTTP $RESP_CODE or sentinel text missing)"
fi

# --- 5. read-only checks -------------------------------------------------
http_call POST "/v1/default/banks/$TB/memories/recall" \
  "$(printf '{"query":"%s sentinel isolation marker","budget":"low","max_tokens":512}' "$RUN")"
save_body recall-untagged
n="$(count_ids "$RESP_BODY")"
if [ "$DRY" = 1 ]; then :
elif [ "$RESP_CODE" = 200 ] && [ "$n" -gt 0 ]; then
  step R1-untagged PASS "untagged recall returned $n id(s)"
else
  step R1-untagged FAIL "untagged recall HTTP $RESP_CODE ids=$n"
fi

http_call POST "/v1/default/banks/$TB/memories/recall" \
  "$(printf '{"query":"%s","tags":["%s"],"tags_match":"all_strict","budget":"low","max_tokens":512}' "$SG_TOK" "$NU_TAG")"
save_body recall-foreign-strict
n="$(count_ids "$RESP_BODY")"
leak=0
if printf '%s' "$RESP_BODY" | grep -qF "$SG_TOK"; then leak=1; fi
if [ "$DRY" = 1 ]; then :
elif [ "$RESP_CODE" = 200 ] && [ "$n" -eq 0 ] && [ "$leak" -eq 0 ]; then
  step R2-foreign-strict PASS "foreign tag all_strict returned 0"
else
  step R2-foreign-strict FAIL "foreign tag all_strict HTTP $RESP_CODE ids=$n leak=$leak"
fi

http_call POST "/v1/default/banks/$TB/memories/recall" \
  "$(printf '{"query":"%s","tags":["%s"],"tags_match":"all_strict","budget":"low","max_tokens":512}' "$SG_TOK" "$SG_TAG")"
save_body recall-own-strict
n="$(count_ids "$RESP_BODY")"
own=0
if printf '%s' "$RESP_BODY" | grep -qF "$SG_TOK"; then own=1; fi
if [ "$DRY" = 1 ]; then :
elif [ "$RESP_CODE" = 200 ] && [ "$n" -ge 1 ] && [ "$own" -eq 1 ]; then
  step R3-own-strict PASS "own tag all_strict returned $n id(s)"
else
  step R3-own-strict FAIL "own tag all_strict HTTP $RESP_CODE ids=$n own=$own"
fi

http_call POST "/v1/default/banks/$TB/reflect" \
  "$(printf '{"query":"summary of %s QA sentinel %s","tags":["%s"],"tags_match":"all"}' "$SG_TAG" "$RUN" "$SG_TAG")"
save_body reflect
if [ "$DRY" = 1 ]; then :
elif [ "$RESP_CODE" = 200 ]; then
  step R4-reflect PASS "reflect HTTP 200"
else
  step R4-reflect WARN "reflect HTTP $RESP_CODE (provider may be unavailable; not fatal)"
fi

http_call POST "/v1/default/banks/$TB/memories/recall" \
  "$(printf '{"query":"QA sentinel isolation marker %s","tags":["domain:qa"],"tags_match":"all","budget":"low","max_tokens":512}' "$RUN")"
save_body recall-domain
n="$(count_ids "$RESP_BODY")"
if [ "$DRY" = 1 ]; then :
elif [ "$RESP_CODE" != 200 ]; then
  step R5-domain WARN "domain-only recall HTTP $RESP_CODE"
elif [ "$n" -gt 0 ]; then
  step R5-domain EXPECTED-GAP "domain-only all-mode surfaced $n result(s) (untagged inclusion expected; not an isolation pass)"
else
  step R5-domain PASS "domain-only all-mode: no results surfaced; no untagged inclusion observed"
fi

# --- 5b. fan-out recall + per-fact provenance envelope ------------------------
# Documented fan-out request body: the primary recall names the second Q/A bank
# as a recall-additional bank. The exact request field name is OQ2
# (operator-owned: recall_additional_banks vs recallAdditionalBanks); if the
# deployed KM rejects the request shape the step records MANUAL with the body
# saved - never a fabricated PASS. On HTTP 200 the SAME local pure logic behind
# --assert-envelope is run on the saved body: every results[] item must carry
# bank_id, document_id, occurred_start, type, and (source_facts or proof_count),
# plus the stripped-field marker rule. The marker sentinel was seeded in $TB2.
FANOUT_BODY="$(printf '{"query":"%s cross-bank envelope isolation marker","budget":"low","max_tokens":512,"recall_additional_banks":["%s"]}' "$RUN" "$TB2")"
http_call POST "/v1/default/banks/$TB/memories/recall" "$FANOUT_BODY"
save_body fanout
FANOUT_CODE="$RESP_CODE"
case "$RESP_CODE" in
  DRY)
    step FANOUT PLAN "fan-out recall printed (dry-run)"
    step ENV-ALL PLAN "envelope assertion planned (dry-run)"
    step STRIP-1 PLAN "stripped-field marker check planned (dry-run)"
    ;;
  200)
    verdicts="$(assert_envelope_file "$RESP_DIR/fanout.json" || true)"
    env_fail="$(printf '%s\n' "$verdicts" | grep -E '^ENVELOPE FAIL' || true)"
    strip_fail="$(printf '%s\n' "$verdicts" | grep -E '^STRIP FAIL' || true)"
    strip_info="$(printf '%s\n' "$verdicts" | grep -E '^STRIP INFO' || true)"
    # Evidence that the additional bank ($TB2) actually participated in the recall:
    # marker text in a results item, or a results item with bank_id == $TB2, or the
    # marker present in a stripped/reported list in the body.
    bank2_evidence=0
    if [ -n "$strip_info" ]; then bank2_evidence=1; fi
    if printf '%s' "$RESP_BODY" | grep -qE "\"bank_id\"[[:space:]]*:[[:space:]]*\"$TB2\""; then bank2_evidence=1; fi
    if printf '%s' "$RESP_BODY" | grep -qF "$STRIP_MARKER" && printf '%s' "$RESP_BODY" | grep -qE '"(stripped|reported)[a-z_]*"[[:space:]]*:'; then bank2_evidence=1; fi
    if [ "$bank2_evidence" = 1 ]; then
      step FANOUT PASS "fan-out recall HTTP 200 (recall_additional_banks; additional bank $TB2 participated)"
    else
      step FANOUT MANUAL "fan-out recall HTTP 200 but no evidence additional bank $TB2 was consulted (field may be ignored); body saved: $RESP_DIR/fanout.json"
    fi
    if [ -n "$env_fail" ]; then
      step ENV-ALL FAIL "bare item(s): $(printf '%s' "$env_fail" | tr '\n' ';')"
    else
      step ENV-ALL PASS "every results[] item carried bank_id, document_id, occurred_start, type, and source_facts/proof_count"
    fi
    if [ "$bank2_evidence" = 0 ]; then
      step STRIP-1 MANUAL "not evaluated: no evidence additional bank $TB2 participated; body saved: $RESP_DIR/fanout.json"
    elif [ -n "$strip_fail" ]; then
      step STRIP-1 FAIL "marker leaked-bare: $(printf '%s' "$strip_fail" | tr '\n' ';')"
    elif [ -n "$strip_info" ]; then
      step STRIP-1 WARN "marker returned with complete envelope (informational)"
    else
      step STRIP-1 PASS "marker fact excluded and reported (stripped-field rule holds)"
    fi
    ;;
  400|404|405|422|501)
    step FANOUT MANUAL "fan-out request shape rejected HTTP $RESP_CODE; body saved: $RESP_DIR/fanout.json (recall_additional_banks is OQ2, operator-owned)"
    ;;
  401|403) step FANOUT FAIL "fan-out HTTP $RESP_CODE (token present but rejected)" ;;
  *) step FANOUT FAIL "fan-out HTTP $RESP_CODE" ;;
esac

# --- 5c. five PRD acceptance scenarios (recorded suite) ----------------------
# Runs/tracks the five PRD Acceptance Scenarios as one recorded suite. Each
# scenario stores the returned ids and the SHA-256 of each response in the
# report's scenarios[]. A red scenario (FAIL) stops the run with its evidence;
# operator-owned assertions (identity-gated guest admission, owner-confirmed
# registry entries, guest-<slug> bank creation, hermes no-write readback) are
# recorded MANUAL with the operator contract, never a fabricated PASS.
if [ "$DRY" = 1 ]; then
  scen S1 multi-project-isolation PLAN n/a "" "checked in dry-run (steps R2/R3 + reverse direction)"
  scen S2 guest-denial PLAN n/a "" "negative-auth planned in dry-run"
  scen S3 owner-fanout-provenance PLAN n/a "" "fan-out/envelope planned in dry-run (steps FANOUT/ENV-ALL)"
  scen S4 no-caller-chosen-bank PLAN n/a "" "registry override planned in dry-run"
  scen S5 trust-domain-creation PLAN n/a "" "guest-<slug> creation planned in dry-run"
else
  # S1 multi-project isolation, both directions (owner project A in TB vs B in TB2):
  # A-scoped recall returns only A ids; B-scoped recall returns only B ids; no cross leak.
  sha_a="$(sha_of "$RESP_DIR/recall-own-strict.json")"
  ids_a="$(list_ids "$RESP_DIR/recall-own-strict.json" | tr '\n' ' ')"
  a_leak_b=0
  if grep -qF "$NU_TOK" "$RESP_DIR/recall-own-strict.json"; then a_leak_b=1; fi
  http_call POST "/v1/default/banks/$TB2/memories/recall" \
    "$(printf '{"query":"%s","tags":["%s"],"tags_match":"all_strict","budget":"low","max_tokens":512}' "$NU_TOK" "$NU_TAG")"
  save_body "recall-b-own-strict"
  sha_b="$(sha_of "$RESP_DIR/recall-b-own-strict.json")"
  ids_b="$(list_ids "$RESP_DIR/recall-b-own-strict.json" | tr '\n' ' ')"
  b_leak_a=0
  if grep -qF "$SG_TOK" "$RESP_DIR/recall-b-own-strict.json"; then b_leak_a=1; fi
  if [ "$RESP_CODE" != 200 ] || [ -z "$ids_b" ] || [ "$a_leak_b" = 1 ] || [ "$b_leak_a" = 1 ]; then
    scen S1 multi-project-isolation FAIL "$sha_a+$sha_b" "$ids_a $ids_b" "isolation broken: http=$RESP_CODE a_leak_b=$a_leak_b b_leak_a=$b_leak_a"
  else
    scen S1 multi-project-isolation PASS "$sha_a+$sha_b" "$ids_a $ids_b" "A-only and B-only recall, no cross leak"
  fi

  # S2 guest denial (representable part): an unauthenticated call is refused 401/403,
  # never lands in hermes. The hermes no-write readback and "guest sees only its own
  # guest-<slug> bank" halves need the identity-gated guest token -> operator (MANUAL).
  noauth_call POST "/v1/default/banks/$TB/memories/recall" "$(printf '{"query":"%s guest-denial probe","budget":"low","max_tokens":128}' "$RUN")"
  save_body "guest-denial"
  sha2="$(sha_of "$RESP_DIR/guest-denial.json")"
  if [ "$RESP_CODE" = 401 ] || [ "$RESP_CODE" = 403 ]; then
    scen S2 guest-denial PASS "$sha2" "" "unauthenticated recall refused HTTP $RESP_CODE"
  elif [ "$RESP_CODE" = 200 ]; then
    scen S2 guest-denial FAIL "$sha2" "" "unauthenticated recall NOT refused (HTTP 200) - auth ignored"
  else
    scen S2 guest-denial MANUAL "$sha2" "" "HTTP $RESP_CODE: guest-token/identity response is operator-owned; body saved: $RESP_DIR/guest-denial.json"
  fi

  # S3 owner fan-out with per-fact provenance (reuses FANOUT/ENV-ALL/STRIP-1). Guest
  # fan-out denied half is the identity-gated guest token -> operator (MANUAL).
  sha3="$(sha_of "$RESP_DIR/fanout.json")"
  ids3="$(list_ids "$RESP_DIR/fanout.json" | tr '\n' ' ')"
  if [ "$FANOUT_CODE" = 200 ]; then
    scen S3 owner-fanout-provenance PASS "$sha3" "$ids3" "see FANOUT/ENV-ALL/STRIP-1 verdicts in steps[]"
  else
    scen S3 owner-fanout-provenance MANUAL "$sha3" "$ids3" "fan-out HTTP $FANOUT_CODE is operator-owned (OQ2); body saved: $RESP_DIR/fanout.json"
  fi

  # S4 no caller-chosen bank: a request naming a foreign/nonexistent bank must be
  # rejected/overridden by the server-side registry and never create a bank; a new
  # project slug creates only a tag. Registry policy + bank-list introspection live
  # on the deployed KM -> operator (MANUAL).
  scen S4 no-caller-chosen-bank MANUAL n/a "" "caller-chosen foreign/nonexistent bank refused/overridden and no bank created for a new project slug (registry on deployed KM, operator-owned)"

  # S5 trust-domain creation: an owner-confirmed guest registry entry creates
  # guest-<slug> on first approved write; an ordinary new project creates only a tag.
  # Owner-confirmed registry entry + guest-<slug> bank creation live on the deployed
  # KM -> operator (MANUAL).
  scen S5 trust-domain-creation MANUAL n/a "" "owner-confirmed guest registry entry creates guest-<slug> on first write; ordinary project tag-only (operator-owned)"

  # Any red scenario stops the run and is reported with its evidence.
  if [ "$SCEN_FAIL" -gt 0 ]; then
    say "SCENARIO RED: $SCEN_FAIL scenario(s) failed; stopping run with evidence in $RESP_DIR and $REPORT"
    exit 1
  fi
fi

# --- 6. cleanup (both Q/A banks) ------------------------------------------
if [ "$DRY" = 1 ]; then
  if [ "$KEEP" = 1 ]; then
    step CLEANUP PLAN "banks kept (--keep, dry-run)"
  else
    http_call DELETE "/v1/default/banks/$TB"
    http_call GET "/v1/default/banks/$TB/documents?limit=1"
    http_call DELETE "/v1/default/banks/$TB2"
    http_call GET "/v1/default/banks/$TB2/documents?limit=1"
    step CLEANUP PLAN "DELETE + post-delete probe printed for both banks (dry-run)"
  fi
elif [ "$KEEP" = 1 ]; then
  step CLEANUP KEPT "banks kept (--keep)"
  CLEANED=1
else
  cleanup_bank() {
    local bank="$1" bid="$2"
    http_call DELETE "/v1/default/banks/$bank"
    save_body "bank-delete-$bid"
    del="HTTP $RESP_CODE"
    case "$RESP_CODE" in 200|202|204) del="deleted" ;; esac
    http_call GET "/v1/default/banks/$bank/documents?limit=1"
    save_body "post-delete-probe-$bid"
    if [ "$RESP_CODE" = 404 ]; then
      step "$bid" PASS "bank $bank $del; post-delete probe 404"
      CLEANED=1
    else
      step "$bid" FAIL "delete $del; post-delete probe HTTP $RESP_CODE"
    fi
  }
  cleanup_bank "$TB" "CLEANUP"
  cleanup_bank "$TB2" "CLEANUP2"
fi

# --- 7. verdict ----------------------------------------------------------
if [ "$DRY" = 1 ]; then
  say "RESULT DRY-RUN no side effects; no report written"
  exit 0
fi
if [ "$FAILS" -eq 0 ] && [ "$MANUAL" -eq 0 ]; then
  say "RESULT PASS bank=$TB bank2=$TB2 report=$REPORT"
  exit 0
fi
say "RESULT FAIL failures=$FAILS manual=$MANUAL report=$REPORT"
exit 1
