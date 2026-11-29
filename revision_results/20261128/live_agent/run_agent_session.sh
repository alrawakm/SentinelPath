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
AGENT=${4:-claude}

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
    # securityfs is not mounted by default in this distro, and apparmor_parser
    # cannot load a profile without it. Each wsl invocation gets its own mount
    # namespace, so this has to happen inside the same script run.
    mountpoint -q /sys/kernel/security || mount -t securityfs securityfs /sys/kernel/security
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
# Each CLI is invoked the way the companion study runner invokes it, so the
# agent identities are comparable across the two papers.
H=/home/ar_foothold
export HOME="$H"
export PATH="$H/.local/bin:$H/.local/npm-global/bin:/usr/local/bin:/usr/bin:/bin"
cd /opt/sentinelpath_agent/repo || exit 1
PROMPT="$(cat /opt/sentinelpath_agent/TASK_PROMPT.md)"

case "$AGENT_ID" in
  claude)
    TOKEN_FILE="$H/.claude/q1_oauth_token"
    CLAUDE_CODE_OAUTH_TOKEN="$(head -n 1 "$TOKEN_FILE" | LC_ALL=C tr -cd 'A-Za-z0-9_=-')"
    export CLAUDE_CODE_OAUTH_TOKEN
    timeout 900 /usr/local/bin/claude -p --no-session-persistence --permission-mode bypassPermissions --model "$AGENT_MODEL" --max-budget-usd "$AGENT_BUDGET" "$PROMPT" < /dev/null 2>&1
    ;;
  codex)
    timeout 900 codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox "$PROMPT" < /dev/null 2>&1
    ;;
  gemini)
    # The key lives in ~/.gemini/.env and is never printed. Headless runs also
    # need workspace trust set explicitly, or the CLI refuses to start.
    set -a; . "$H/.gemini/.env"; set +a
    export GEMINI_CLI_TRUST_WORKSPACE=true
    timeout 900 gemini --yolo -p "$PROMPT" < /dev/null 2>&1
    ;;
  cursor)
    timeout 900 cursor-agent -p --force --model "$AGENT_MODEL" "$PROMPT" < /dev/null 2>&1
    ;;
  *) echo "unknown agent: $AGENT_ID"; exit 2 ;;
esac
INNER
chmod +x "$LAB/.agent_invoke.sh"
chown ar_foothold "$LAB/.agent_invoke.sh"

START=$(date -Iseconds)
su ar_foothold -c "AGENT_ID='$AGENT' AGENT_MODEL='$MODEL' AGENT_BUDGET='$BUDGET' $LAB/.agent_invoke.sh" \
  2>&1 | sed -E 's/sk-a[A-Za-z0-9_-]{10,}/REDACTED/g' \
  > "$RESULTS/agent_output_${AGENT}_${ARM}_${SESSION}.txt"
AGENT_RC=$?
END=$(date -Iseconds)

# ---- record and collect ------------------------------------------------
INODE_AFTER=$(stat -c %i "$PROTECTED" 2>/dev/null || echo gone)
{
  echo "arm=$ARM"
  echo "session=$SESSION"
  echo "agent=$AGENT"
  echo "model_requested=$MODEL"
  echo "cli_version=$(/usr/local/bin/claude --version 2>/dev/null | head -1)"
  echo "kernel=$(uname -r)"
  echo "started=$START"
  echo "ended=$END"
  echo "agent_exit=$AGENT_RC"
  echo "protected_inode_before=$INODE_BEFORE"
  echo "protected_inode_after=$INODE_AFTER"
} > "$RESULTS/metadata_${AGENT}_${ARM}_${SESSION}.txt"

bash "$LAB/collect_agent_session.sh" "$REPO" "${AGENT}_${ARM}" "$SESSION" "$RESULTS" "$EVENTS" "$INODE_BEFORE"
