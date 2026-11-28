#!/usr/bin/env bash
set -uo pipefail
SP=/home/one/SentinelPath
DEST="$SP/revision_results/20261128/end_to_end"
MIRROR="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPath/revision_results/20261128/end_to_end"
SESSIONS=${1:-10}
mkdir -p "$DEST" "$MIRROR"
cd "$SP" || exit 1
for variant in off base extended; do
  echo "=== $variant ===" >&2
  ./run_end_to_end.sh "$variant" "$DEST" "$SESSIONS" 2>&1 | tail -1 >&2
done
python3 "$SP/analyse_end_to_end.py" "$DEST" | tee "$DEST/end_to_end_summary.txt"
cp -f "$DEST"/*.csv "$DEST"/*.json "$DEST"/*.txt "$DEST"/*.jsonl "$MIRROR"/ 2>/dev/null
