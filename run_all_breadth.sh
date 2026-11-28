#!/usr/bin/env bash
set -uo pipefail
SP=/home/one/SentinelPath
DEST="$SP/revision_results/20261128/breadth"
MIRROR="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPath/revision_results/20261128/breadth"
SESSIONS=${1:-3}
mkdir -p "$DEST" "$MIRROR"
cd "$SP" || exit 1
for variant in off base extended; do
  echo "=== $variant ===" >&2
  ./run_breadth.sh "$variant" "$DEST/$variant.csv" "$SESSIONS" 2>&1 | tail -1 >&2
done
python3 "$SP/analyse_breadth.py" "$DEST/off.csv" "$DEST/base.csv" "$DEST/extended.csv" \
  | tee "$DEST/breadth_summary.txt"
cp -f "$DEST"/*.csv "$DEST"/*.txt "$MIRROR"/ 2>/dev/null
