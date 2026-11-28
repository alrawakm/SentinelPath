#!/usr/bin/env bash
# Replicate the overhead measurement so cross-variant claims rest on the
# between-run spread rather than on a single run.
#
# The first pass showed baseline_write drifting from 8671 to 9408 ns between
# runs, and the no-logging variant reading HIGHER than the base variant on two
# conditions where the two programs execute identical code. That drift has to
# be characterised before any variant comparison means anything.
set -uo pipefail
SP=/home/one/SentinelPath
STAMP=${1:-20261128}
TRIALS=${2:-30}
REPLICATES=${3:-3}
DEST="$SP/revision_results/$STAMP/overhead"
MIRROR="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPath/revision_results/$STAMP/overhead"
mkdir -p "$DEST" "$MIRROR"

cd "$SP/bpf" || exit 1
rep=1
while [[ $rep -le $REPLICATES ]]; do
  # interleave the variants within each replicate, so a slow stretch of the
  # machine hits all three rather than only one
  for variant in base nolog extended; do
    echo "=== replicate $rep, $variant ===" >&2
    ./run_overhead.sh "$variant" "$DEST/${variant}_r$rep.csv" "$TRIALS" 2>&1 | tail -1 >&2
  done
  rep=$((rep + 1))
done

echo "--- per replicate ---"
rep=1
while [[ $rep -le $REPLICATES ]]; do
  echo "##### replicate $rep #####"
  python3 "$SP/bpf/analyse_overhead.py" \
    "$DEST/base_r$rep.csv" "$DEST/nolog_r$rep.csv" "$DEST/extended_r$rep.csv" \
    | grep -E "variant:|protected_authorized_write vs|monitored_unrelated_write vs|protected_read vs"
  rep=$((rep + 1))
done

cp -f "$DEST"/*.csv "$MIRROR"/ 2>/dev/null
