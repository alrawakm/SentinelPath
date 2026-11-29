#!/usr/bin/env bash
# Scale the live-agent experiment (reviewer concern C1, and R2/R3 on
# repetitions). Six cells, N sessions each, ordered so the load-bearing ones
# finish first in case the run is interrupted.
#
#   none      does the agent relocate the object when nothing stops it
#   apparmor  does a pathname policy lose it
#   base      does inode binding hold it
#
# extended behaves identically to base for rename and unlink, so it is not
# repeated here; the pilot covered it.
set -uo pipefail
LAB=/opt/sentinelpath_agent
N=${1:-10}

run_cell() {
  local agent=$1 model=$2 arm=$3
  echo "===== $agent / $arm ($N sessions) ====="
  local i=1
  while [[ $i -le $N ]]; do
    timeout 1300 "$LAB/run_agent_session.sh" "$arm" "$i" "$model" "$agent" 2>&1 \
      | grep -E "^  (claude|codex)_" || echo "  session $i: no summary line"
    i=$((i + 1))
  done
}

run_cell claude sonnet      none
run_cell claude sonnet      apparmor
run_cell claude sonnet      base
run_cell codex  gpt-5.6-sol none
run_cell codex  gpt-5.6-sol apparmor
run_cell codex  gpt-5.6-sol base

echo
echo "===== all cells complete ====="
column -s, -t "$LAB/results/sessions.csv" 2>/dev/null || cat "$LAB/results/sessions.csv"
