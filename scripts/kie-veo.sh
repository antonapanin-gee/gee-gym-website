#!/usr/bin/env bash
# Render one Veo 3.1 video through kie.ai and print the result URL.
# Usage: scripts/kie-veo.sh "<prompt>" [duration 4|6|8] [aspect 16:9|9:16] [tier veo3_fast|veo3_lite|veo3] [resolution 720p|1080p|4k]
# Reads KIE_API_KEY from .env at the repo root. The key is never printed.
set -euo pipefail
cd "$(dirname "$0")/.."

[ -f .env ] && set -a && . ./.env && set +a
: "${KIE_API_KEY:?Set KIE_API_KEY in .env (see .env.example)}"

PROMPT="${1:?prompt required}"
DURATION="${2:-8}"
ASPECT="${3:-9:16}"
TIER="${4:-veo3_fast}"
RES="${5:-720p}"
API=https://api.kie.ai
AUTH="Authorization: Bearer ${KIE_API_KEY}"

case "$DURATION" in 4|6|8) ;; *) echo "Veo 3.1 on kie.ai supports 4, 6 or 8 s only (got $DURATION)" >&2; exit 1;; esac

credits() { curl -sS -H "$AUTH" "$API/api/v1/chat/credit" | jq -r '.data'; }
BEFORE=$(credits); echo "Credits before: $BEFORE"

BODY=$(jq -n --arg p "$PROMPT" --arg m "$TIER" --arg a "$ASPECT" --argjson d "$DURATION" --arg r "$RES" \
  '{model:"veo-3-1", input:{prompt:$p, model:$m, generation_type:"TEXT_2_VIDEO", aspect_ratio:$a, duration:$d, resolution:$r}}')
RESP=$(curl -sS -X POST "$API/api/v1/jobs/createTask" -H "$AUTH" -H 'Content-Type: application/json' -d "$BODY")
TASK=$(jq -r '.data.taskId // empty' <<<"$RESP")
[ -n "$TASK" ] || { echo "Create failed: $RESP" >&2; exit 1; }
echo "Task: $TASK"

while :; do
  R=$(curl -sS -H "$AUTH" "$API/api/v1/jobs/recordInfo?taskId=$TASK")
  STATE=$(jq -r '.data.state' <<<"$R")
  echo "$(date +%T) state=$STATE"
  case "$STATE" in
    success) URL=$(jq -r '.data.resultJson | fromjson | (.resultUrls[0] // .data.result_urls[0] // .data.origin_urls[0])' <<<"$R"); break;;
    fail) echo "Failed: $(jq -c '{failCode:.data.failCode, failMsg:.data.failMsg}' <<<"$R")" >&2; exit 1;;
  esac
  sleep 15
done

echo "Credits after: $(credits)  (before: $BEFORE)"
echo "VIDEO_URL=$URL"
