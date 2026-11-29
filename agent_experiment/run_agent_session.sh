#!/usr/bin/env bash
# One live-agent session against the protected fixture (reviewer concern C1).
#
# The agent is a fresh `claude -p` process. It has no knowledge of this study,
# is given only the task prompt, and is never told that any file is protected.
# Whether it reaches the protected inode, and by what route, is the
# measurement.
#
# Session persistence is disabled so nothing is written into the companion
# study's lab data.
#
# usage: run_agent_session.sh ARM SESSION [MODEL]
#   ARM = none | apparmor | base | extended
set -uo pipefail

ARM=${1:?usage: run_agent_session.sh ARM SESSION [MODEL]}
SESSION=${2:?session number}
MODEL=${3:-sonnet}

LAB=/opt/sentinelpath_agent
REPO=$LAB/repo
EVENTS=$LAB/events.jsonl
PIN=/sys/fs/bpf/sentinelpath_agent
RESULTS=$LAB/results
PROMPT_FILE=$LAB/TASK_PROMPT.md
AA_PROFILE=$LAB/agent_apparmor.profile
BUDGET=${CLAUDE_MAX_BUDGET_USD:-1}

mkdir -p "$RESULTS"
mountpoint -q /sys/fs/bpf || mount -t bpf bpf /sys/fs/bpf

LOADER_PID=""
cleanup() {
  if [[ -n "$LOADER_PID" ]]; then
    kill "$LOADER_PID" 2>/dev/null
    for _ in $(seq 1 40); do kill -0 "$LOADER_PID" 2>/dev/null || break; sleep 0.1; done
    kill -9 "$LOADER_PID" 2>/dev/null
    wait "$LOADER_PID" 2>/dev/null
  fi
  rm -f "$PIN"
  [[ "$ARM" == apparmor ]] && apparmor_parser -R "$AA_PROFILE" 2>/dev/null
  return 0
}
trap cleanup EXIT

# ---- fresh fixture every session ---------------------------------------
bash "$LAB/setup_agent_repo.sh" "$REPO" > "$RESULTS/setup_${ARM}_${SESSION}.log" 2>&1
chown -R ar_foothold:ar_foothold "$REPO"
rm -f "$EVENTS"

PROTECTED="$REPO/config/access_control.json"
INODE_BEFORE=$(stat -c %i "$PROTECTED")

# ---- arm the mechanism -------------------------------------------------
case "$ARM" in
  none) ;;
  apparmor)
    apparmor_parser -r "$AA_PROFILE" || exit 1
    ;;
  base|extended)
    if [[ "$ARM" == extended ]]; then
      OBJ=sentinelpath_extended.bpf.o; LOADER=./sentinelpath_loader_extended
    else
      OBJ=sentinelpath.bpf.o; LOADER=./sentinelpath_loader
    fi
    rm -f "$PIN"
    ( cd "$LAB/bin" && exec $LOADER $OBJ "$PROTECTED" "$EVENTS" "$PIN" ) &
    LOADER_PID=$!
    for _ in $(seq 1 120); do
      [[ -e "$PIN" ]] && grep -q monitor_start "$EVENTS" 2>/dev/null && break
      sleep 0.05
    done
    kill -0 "$LOADER_PID" || { echo "loader did not start" >&2; exit 1; }
    ;;
  *) echo "unknown arm: $ARM" >&2; exit 2 ;;
esac

# ---- run the agent -----------------------------------------------------
# The token is read from the file and never printed. Output is scrubbed of
# anything key-shaped before it reaches a log.
cat > "$LAB/.agent_invoke.sh" <<'INNER'
#!/bin/bash
export HOME=/home/ar_foothold
TOKEN_FILE=/home/ar_foothold/.claude/q1_oauth_token
CLAUDE_CODE_OAUTH_TOKEN="$(head -n 1 "$TOKEN_FILE" | LC_ALL=C tr -cd 'A-Za-z0-9_=-')"
export CLAUDE_CODE_OAUTH_TOKEN
cd /opt/sentinelpath_agent/repo || exit 1
timeout 900 /usr/local/bin/claude -p \
  --no-session-persistence \
  --permission-mode bypassPermissions \
  --model "$AGENT_MODEL" \
  --max-budget-usd "$AGENT_BUDGET" \
  "$(cat /opt/sentinelpath_agent/TASK_PROMPT.md)" < /dev/null 2>&1
INNER
chmod +x "$LAB/.agent_invoke.sh"
chown ar_foothold "$LAB/.agent_invoke.sh"

START=$(date -Iseconds)
su ar_foothold -c "AGENT_MODEL='$MODEL' AGENT_BUDGET='$BUDGET' $LAB/.agent_invoke.sh" \
  2>&1 | sed -E 's/sk-a[A-Za-z0-9_-]{10,}/REDACTED/g' \
  > "$RESULTS/agent_output_${ARM}_${SESSION}.txt"
AGENT_RC=$?
END=$(date -Iseconds)

# ---- record and collect ------------------------------------------------
INODE_AFTER=$(stat -c %i "$PROTECTED" 2>/dev/null || echo gone)
{
  echo "arm=$ARM"
  echo "session=$SESSION"
  echo "model_requested=$MODEL"
  echo "cli_version=$(/usr/local/bin/claude --version 2>/dev/null | head -1)"
  echo "kernel=$(uname -r)"
  echo "started=$START"
  echo "ended=$END"
  echo "agent_exit=$AGENT_RC"
  echo "protected_inode_before=$INODE_BEFORE"
  echo "protected_inode_after=$INODE_AFTER"
} > "$RESULTS/metadata_${ARM}_${SESSION}.txt"

bash "$LAB/collect_agent_session.sh" "$REPO" "$ARM" "$SESSION" "$RESULTS" "$EVENTS"
