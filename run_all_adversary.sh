#!/usr/bin/env bash
set -uo pipefail
SP=/home/one/SentinelPath
DEST="$SP/revision_results/20261128/adversary"
MIRROR="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPath/revision_results/20261128/adversary"
mkdir -p "$DEST" "$MIRROR"
cd "$SP" || exit 1
for mech in none immutable apparmor landlock base extended; do
  echo "=== $mech ===" >&2
  ./run_adversary.sh "$mech" "$DEST/$mech.csv" 2>&1 | tail -1 >&2
done
python3 "$SP/analyse_adversary.py" "$DEST"/none.csv "$DEST"/immutable.csv \
  "$DEST"/apparmor.csv "$DEST"/landlock.csv "$DEST"/base.csv "$DEST"/extended.csv \
  | tee "$DEST/adversary_summary.txt"
cp -f "$DEST"/*.csv "$DEST"/*.txt "$MIRROR"/ 2>/dev/null
