#!/usr/bin/env bash
# Overhead across the three program variants, with the measurement written
# somewhere a WSL restart cannot reach.
set -uo pipefail
SP=/home/one/SentinelPath
STAMP=${1:-20261128}
TRIALS=${2:-30}
DEST="$SP/revision_results/$STAMP/overhead"
MIRROR="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPath/revision_results/$STAMP/overhead"
mkdir -p "$DEST" "$MIRROR"

cd "$SP/bpf" || exit 1
for variant in base extended nolog; do
  echo "=== $variant ===" >&2
  ./run_overhead.sh "$variant" "$DEST/$variant.csv" "$TRIALS" 2>&1 | tail -1 >&2
done

python3 "$SP/bpf/analyse_overhead.py" \
  "$DEST/base.csv" "$DEST/extended.csv" "$DEST/nolog.csv" \
  | tee "$DEST/overhead_summary.txt"

cp -f "$DEST"/*.csv "$DEST"/*.txt "$MIRROR"/ 2>/dev/null
echo "results in $DEST" >&2
