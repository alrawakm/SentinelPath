#!/usr/bin/env bash
set -euo pipefail
mount --bind /mnt/c /mnt/c
mount -o remount,bind,ro /mnt/c
mount --bind /opt/sentinelpath_agent /opt/sentinelpath_agent
mount -o remount,bind,ro /opt/sentinelpath_agent
exec python3 "$1" --agent-child "$2" "$3" "$4"
