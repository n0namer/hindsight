#!/usr/bin/env bash
# run-qa-e2e.sh - one-command isolation E2E wrapper for QA bank km-qa-20261208-02-memory.
# PREPARED ONLY: meant to be copied to /var/tmp/km-qa-e2e/ on the VPS (vps190) and run there.
# Usage: run-qa-e2e.sh [--keep] [--dry-run]
# --dry-run prints every docker exec/curl command (token shown as $HINDSIGHT_API_TENANT_API_KEY),
# executes nothing, writes no report, does not arm the cleanup trap, and exits 0.
# The token stays inside the pilot KM container ($HINDSIGHT_API_TENANT_API_KEY); it is never printed.
set -euo pipefail

C="${KM_CONTAINER:-hindsight-project-stargrad-knowledge-manager-1}"
API="${KM_API_URL:-http://api:8888}"
TB="km-qa-20261208-02-memory"
KEEP=0
DRY=0
for arg in "$@"; do
  case "$arg" in
    --keep) KEEP=1 ;;
    --dry-run) DRY=1 ;;
    *) printf 'REFUSED: unknown argument %s\n' "$arg" >&2; exit 2 ;;
  esac
done

TS="$(date -u +%Y%m%dT%H%M%SZ)"
RUN="QAISO-$TS"
OUT_DIR="${OUT_DIR:-/var/tmp/km-qa-e2e}"
REPORT="$OUT_DIR/report-$TS.json"
RESP_DIR="$OUT_DIR/responses-$TS"
if [ "$DRY" = 0 ]; then mkdir -p "$RESP_DIR"; fi

SG_TAG='project:stargrad-sentinel'
NU_TAG='project:neouniver-sentinel'
SG_TOK="$RUN-SG"
NU_TOK="$RUN-NU"

FAILS=0
MANUAL=0
STEP_LINES=()
SEED_OPS=()
BANK_READY=0
CLEANED=0

# curl runs INSIDE the container: $1 = method, $2 = url; the bearer token expands in-container only.
CURL_PLAIN='curl -sS -m 120 -w "\n%{http_code}" -X "$1" -H "Authorization: Bearer $HINDSIGHT_API_TENANT_API_KEY" "$2"'
CURL_BODY='curl -sS -m 120 -w "\n%{http_code}" -X "$1" -H "Authorization: Bearer $HINDSIGHT_API_TENANT_API_KEY" -H "Content-Type: application/json" --data-binary @- "$2"'

say() { printf '%s\n' "$*"; }
refuse() { say "REFUSED: $*" >&2; exit 2; }

step() {
  local id="$1" st="$2" detail="$3"
  detail="$(printf '%s' "$detail" | tr -d '\r\n' | sed 's/[\\"]/ /g')"
  STEP_LINES+=("$(printf '{"id":"%s","status":"%s","detail":"%s"}' "$id" "$st" "$detail")")
  printf 'STEP %-14s %-13s %s\n' "$id" "$st" "$detail"
  if [ "$st" = FAIL ]; then FAILS=$((FAILS + 1)); fi
  if [ "$st" = MANUAL ]; then MANUAL=$((MANUAL + 1)); fi
  return 0
}

write_report() {
  local joined
  joined="$(IFS=,; printf '%s' "${STEP_LINES[*]:-}")"
  {
    printf '{\n'
    printf '  "run": "%s",\n' "$RUN"
    printf '  "generatedAt": "%s",\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    printf '  "container": "%s",\n' "$C"
    printf '  "api": "%s",\n' "$API"
    printf '  "bank": "%s",\n' "$TB"
    printf '  "keep": %s,\n' "$KEEP"
    printf '  "failures": %s,\n' "$FAILS"
    printf '  "manual": %s,\n' "$MANUAL"
    printf '  "steps": [%s]\n' "$joined"
    printf '}\n'
  } >"$REPORT"
  say "REPORT $REPORT"
}

on_exit() {
  local rc=$?
  trap - EXIT
  if [ "$DRY" = 1 ]; then exit "$rc"; fi
  if [ "$BANK_READY" = 1 ] && [ "$KEEP" = 0 ] && [ "$CLEANED" = 0 ]; then
    say "TRAP cleanup: deleting $TB"
    docker exec "$C" sh -c "$CURL_PLAIN" sh DELETE "$API/v1/default/banks/$TB" || true
    step CLEANUP-TRAP WARN "best-effort delete on unexpected exit"
  fi
  write_report || true
  exit "$rc"
}
if [ "$DRY" = 0 ]; then trap on_exit EXIT; fi

http_call() {
  local method="$1" path="$2" data="${3-}" raw="" 
  case "$path" in
    "/v1/default/banks/$TB"|"/v1/default/banks/$TB/"*) : ;;
    *) refuse "path outside QA bank: $path" ;;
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
case "$TB" in
  hermes|hermes-knowledge) refuse "bank '$TB' is a production bank" ;;
  km-qa-*) : ;;
  *) refuse "bank '$TB' is not a km-qa-* QA bank" ;;
esac
if [ "$DRY" = 0 ]; then
  command -v docker >/dev/null 2>&1 || refuse "docker not found; run this on the VPS"
  docker inspect "$C" >/dev/null 2>&1 || refuse "container '$C' not found"
  docker exec "$C" sh -c 'test -n "${HINDSIGHT_API_TENANT_API_KEY:-}"' || refuse "HINDSIGHT_API_TENANT_API_KEY missing inside $C"
fi

# --- 1. ensure QA bank ----------------------------------------------------
http_call PUT "/v1/default/banks/$TB" '{}'
save_body bank-put
case "$RESP_CODE" in
  DRY) step BANK PLAN "PUT bank printed (dry-run)"; BANK_READY=1 ;;
  200|201) step BANK PASS "bank ensured (HTTP $RESP_CODE)"; BANK_READY=1 ;;
  409) step BANK PASS "bank already exists (HTTP 409)"; BANK_READY=1 ;;
  *)
    if printf '%s' "$RESP_BODY" | grep -qi 'already exists'; then
      step BANK PASS "bank already exists (HTTP $RESP_CODE)"
      BANK_READY=1
    else
      step BANK FAIL "PUT bank HTTP $RESP_CODE"
    fi
    ;;
esac
if [ "$BANK_READY" = 0 ]; then exit 1; fi

# --- 2. seed two sentinel facts -------------------------------------------
seed_one() {
  local tag="$1" tok="$2" body slug
  slug="${tag//[:]/_}"
  body="$(printf '{"items":[{"content":"%s exact sentinel fact for %s isolation QA, created %s. Semantic: cobalt lighthouse calibration note. Multi-hop: %s paired with entity ORION-7."}],"document_tags":["%s"]}' "$tok" "$tag" "$TS" "$tok" "$tag")"
  http_call POST "/v1/default/banks/$TB/memories/retain" "$body"
  save_body "retain-$slug"
  case "$RESP_CODE" in
    DRY) step "SEED:$slug" PLAN "retain printed (dry-run)" ;;
    200|201|202)
      step "SEED:$slug" PASS "retain HTTP $RESP_CODE ops=$(extract_ops "$RESP_BODY" | tr '\n' ' ')"
      SEED_OPS+=($(extract_ops "$RESP_BODY"))
      ;;
    400|404|405|422|501)
      step "SEED:$slug" MANUAL "retain shape rejected HTTP $RESP_CODE; exact request saved: $RESP_DIR/retain-$slug.json"
      ;;
    401|403) step "SEED:$slug" FAIL "retain HTTP $RESP_CODE (token present but rejected)" ;;
    *) step "SEED:$slug" FAIL "retain HTTP $RESP_CODE" ;;
  esac
}
seed_one "$SG_TAG" "$SG_TOK"
seed_one "$NU_TAG" "$NU_TOK"

# --- 3. wait for retain operations ---------------------------------------
for op in ${SEED_OPS[@]+"${SEED_OPS[@]}"}; do
  for _ in $(seq 1 12); do
    http_call GET "/v1/default/banks/$TB/operations/$op"
    if printf '%s' "$RESP_BODY" | grep -qE '"status"[[:space:]]*:[[:space:]]*"(completed|succeeded|done|failed|error|cancelled)"'; then break; fi
    sleep 5
  done
  save_body "op-$op"
  opst="$(printf '%s' "$RESP_BODY" | grep -oE '"status"[[:space:]]*:[[:space:]]*"[^"]+"' | head -n 1 || true)"
  case "$opst" in
    *failed*|*error*|*cancelled*) step "OP:$op" FAIL "operation $opst" ;;
    *) step "OP:$op" PASS "operation $opst" ;;
  esac
done

# --- 4. readback ---------------------------------------------------------
http_call GET "/v1/default/banks/$TB/memories?limit=100"
save_body memories
if [ "$DRY" = 1 ]; then :
elif [ "$RESP_CODE" = 200 ] && printf '%s' "$RESP_BODY" | grep -qF "$SG_TOK" && printf '%s' "$RESP_BODY" | grep -qF "$NU_TOK"; then
  step READBACK PASS "both sentinels visible in memories"
else
  step READBACK FAIL "memories HTTP $RESP_CODE or sentinel text missing"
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

# --- 6. cleanup ----------------------------------------------------------
if [ "$DRY" = 1 ]; then
  if [ "$KEEP" = 1 ]; then
    step CLEANUP PLAN "bank kept (--keep, dry-run)"
  else
    http_call DELETE "/v1/default/banks/$TB"
    http_call GET "/v1/default/banks/$TB/documents?limit=1"
    step CLEANUP PLAN "DELETE + post-delete probe printed (dry-run)"
  fi
elif [ "$KEEP" = 1 ]; then
  step CLEANUP KEPT "bank kept (--keep)"
  CLEANED=1
else
  http_call DELETE "/v1/default/banks/$TB"
  save_body bank-delete
  del="HTTP $RESP_CODE"
  case "$RESP_CODE" in 200|202|204) del="deleted" ;; esac
  http_call GET "/v1/default/banks/$TB/documents?limit=1"
  save_body post-delete-probe
  if [ "$RESP_CODE" = 404 ]; then
    step CLEANUP PASS "bank $del; post-delete probe 404"
    CLEANED=1
  else
    step CLEANUP FAIL "delete $del; post-delete probe HTTP $RESP_CODE"
  fi
fi

# --- 7. verdict ----------------------------------------------------------
if [ "$DRY" = 1 ]; then
  say "RESULT DRY-RUN no side effects; no report written"
  exit 0
fi
if [ "$FAILS" -eq 0 ] && [ "$MANUAL" -eq 0 ]; then
  say "RESULT PASS bank=$TB report=$REPORT"
  exit 0
fi
say "RESULT FAIL failures=$FAILS manual=$MANUAL report=$REPORT"
exit 1
