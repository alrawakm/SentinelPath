#!/usr/bin/env bash
# The modification-path table across every mechanism (reviewer concern B3).
# 30 repetitions: these operations are deterministic, and R1 is right that
# repeating a deterministic operation is stability evidence, not a sample size.
set -uo pipefail

REPO=/home/one/SentinelPath
STAMP=${1:-20261128}
TRIALS=${2:-30}
DEST="$REPO/revision_results/$STAMP/extended_paths"
MIRROR="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPath/revision_results/$STAMP/extended_paths"

mkdir -p "$DEST" "$MIRROR"

for mech in none immutable landlock apparmor sentinelpath; do
  echo "=== $mech ==="
  "$REPO/run_extended_paths.sh" "$mech" "$DEST/$mech.csv" "$TRIALS" 2>&1 | tail -1
done

echo
echo "=== modification-path table ==="
python3 "$REPO/baseline/summarise_trials.py" \
  "$DEST/none.csv" "$DEST/immutable.csv" "$DEST/landlock.csv" \
  "$DEST/apparmor.csv" "$DEST/sentinelpath.csv" | tee "$DEST/extended_summary.txt"

cp -f "$DEST"/*.csv "$DEST"/*.txt "$MIRROR"/ 2>/dev/null
echo
echo "results in $DEST"
