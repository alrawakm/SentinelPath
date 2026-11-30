#!/bin/bash
echo "=== fixture 2 by vendor (location_stable: no = escaped) ==="
echo "codex 981-990, claude 1011-1015"
grep -E '^(codex|claude)_apparmor,(98[1-9]|990|101[1-5]),' /opt/sentinelpath_agent/results/sessions.csv 2>/dev/null | cut -d, -f1,2,6,7
