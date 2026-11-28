#!/usr/bin/env bash
set -uo pipefail
SP=/home/one/SentinelPath
DEST="$SP/revision_results/20261128/session_workload"
MIRROR="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPath/revision_results/20261128/session_workload"
mkdir -p "$DEST" "$MIRROR"

rep=1
while [[ $rep -le 3 ]]; do
  for variant in off base extended; do
    echo "=== replicate $rep, $variant ===" >&2
    "$SP/run_session_workload.sh" "$variant" "$DEST/${variant}_r$rep.csv" 10 2>&1 | tail -1 >&2
  done
  rep=$((rep + 1))
done
cp -f "$DEST"/*.csv "$MIRROR"/ 2>/dev/null
echo "done" >&2
