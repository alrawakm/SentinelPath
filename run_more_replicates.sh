#!/usr/bin/env bash
# More replicates of base vs nolog only, to settle whether event logging
# accounts for the authorised-write overhead. Extended is already
# indistinguishable from base, so it is not repeated here.
set -uo pipefail
SP=/home/one/SentinelPath
DEST="$SP/revision_results/20261128/overhead"
cd "$SP/bpf" || exit 1
rep=4
while [[ $rep -le 8 ]]; do
  for variant in base nolog; do
    echo "=== replicate $rep, $variant ===" >&2
    ./run_overhead.sh "$variant" "$DEST/${variant}_r$rep.csv" 30 2>&1 | tail -1 >&2
  done
  rep=$((rep + 1))
done
echo "done" >&2
