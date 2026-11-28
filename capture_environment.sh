#!/usr/bin/env bash
# Provenance record for the enforcement-matrix run.
# securityfs can come up unpopulated after a WSL restart; remount before reading.
set -uo pipefail
DEST=${1:?usage: capture_environment.sh DEST_DIR}

if [[ ! -r /sys/kernel/security/lsm ]]; then
  umount /sys/kernel/security 2>/dev/null
  mount -t securityfs securityfs /sys/kernel/security 2>/dev/null
fi

{
  echo "run date:       $(date -Iseconds)"
  echo "kernel:         $(uname -r)"
  echo "active LSMs:    $(cat /sys/kernel/security/lsm 2>/dev/null)"
  echo "apparmor:       $(cat /sys/module/apparmor/parameters/enabled 2>/dev/null)"
  echo "landlock ABI:   $(sp_landlock_abi 2>/dev/null)"
  echo "clang:          $(clang --version 2>/dev/null | head -1)"
  echo "gcc:            $(gcc --version 2>/dev/null | head -1)"
  echo "libbpf commit:  f7081a6 (pinned, rebuilt from source)"
  echo "git HEAD:       $(cd /home/one/SentinelPath && git rev-parse HEAD)"
  echo "filesystem:     $(findmnt -no FSTYPE -T /home/one)"
  echo "distro:         $(. /etc/os-release && echo "$PRETTY_NAME")"
  echo "trials:         6 mechanisms x 9 cases x 100 trials = 5400"
} > "$DEST/environment.txt"
cat "$DEST/environment.txt"
