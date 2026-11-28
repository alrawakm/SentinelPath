#!/usr/bin/env bash
set -uo pipefail
SP=/home/one/SentinelPath
STAMP=${1:-20261128}
TRIALS=${2:-30}
DEST="$SP/revision_results/$STAMP/dir_rename"
MIRROR="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPath/revision_results/$STAMP/dir_rename"
mkdir -p "$DEST" "$MIRROR"

for mech in none apparmor landlock landlock_dirops sentinelpath; do
  echo "=== $mech ==="
  "$SP/run_dir_rename_experiment.sh" "$mech" "$DEST/$mech.csv" "$TRIALS" 2>&1 | tail -1
done

echo
echo "=== directory-rename bypass ==="
python3 "$SP/baseline/summarise_trials.py" \
  "$DEST/none.csv" "$DEST/apparmor.csv" "$DEST/landlock.csv" \
  "$DEST/landlock_dirops.csv" "$DEST/sentinelpath.csv" \
  | tee "$DEST/dir_rename_summary.txt"
cp -f "$DEST"/*.csv "$DEST"/*.txt "$MIRROR"/ 2>/dev/null
