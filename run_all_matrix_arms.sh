#!/usr/bin/env bash
# Run every arm of the enforcement matrix and leave the output somewhere a
# WSL restart cannot reach. /tmp is cleaned at boot, which has already cost
# one full set of results.
set -uo pipefail

REPO=/home/one/SentinelPath
STAMP=${1:-20261128}
DEST="$REPO/revision_results/$STAMP"
MIRROR="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPath/revision_results/$STAMP"

mkdir -p "$DEST"
mkdir -p "$MIRROR"

mountpoint -q /sys/kernel/security || mount -t securityfs securityfs /sys/kernel/security
mountpoint -q /sys/fs/bpf || mount -t bpf bpf /sys/fs/bpf

{
  echo "run date:      $(date -Iseconds)"
  echo "kernel:        $(uname -r)"
  echo "active LSMs:   $(cat /sys/kernel/security/lsm 2>/dev/null)"
  echo "apparmor:      $(cat /sys/module/apparmor/parameters/enabled 2>/dev/null)"
  echo "landlock ABI:  $(sp_landlock_abi 2>/dev/null)"
  echo "clang:         $(clang --version 2>/dev/null | head -1)"
  echo "gcc:           $(gcc --version 2>/dev/null | head -1)"
  echo "git HEAD:      $(cd "$REPO" && git rev-parse HEAD)"
  echo "filesystem:    $(findmnt -no FSTYPE -T /tmp)"
} > "$DEST/environment.txt"

echo "=== control (no mechanism) ==="
"$REPO/baseline/run_no_mechanism_trials.sh" "$DEST/control.csv" 100 2>&1 | tail -1

echo "=== DAC / chattr +i / read-only bind mount ==="
"$REPO/baseline/run_simple_baselines.sh" "$DEST/simple_baselines.csv" 100 2>&1 | tail -1

echo "=== Landlock ==="
"$REPO/baseline/run_landlock_trials.sh" "$DEST/landlock.csv" 100 2>&1 | tail -1

echo "=== AppArmor ==="
( cd "$REPO/baseline" && ./run_apparmor_trials_v2.sh \
    sentinelpath-apparmor.profile \
    sentinelpath-authorised-writer.profile \
    "$DEST/apparmor.csv" ) 2>&1 | tail -1

echo "=== SentinelPath (BPF-LSM) ==="
( cd "$REPO/bpf" && ./run_bpf_matrix.sh "$DEST/sentinelpath.csv" 100 ) 2>&1 | tail -1

echo
echo "=== combined matrix ==="
python3 "$REPO/baseline/summarise_trials.py" \
  "$DEST/control.csv" "$DEST/simple_baselines.csv" "$DEST/landlock.csv" \
  "$DEST/apparmor.csv" "$DEST/sentinelpath.csv" | tee "$DEST/matrix_summary.txt"

cp -f "$DEST"/*.csv "$DEST"/*.txt "$MIRROR"/ 2>/dev/null
echo
echo "results in $DEST"
echo "mirrored to $MIRROR"
