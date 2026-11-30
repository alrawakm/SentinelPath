#!/bin/bash
echo "now: $(date +%H:%M:%S)"
echo "=== fixture 2, new vendor/family coverage ==="
grep -E '^(gemini|claude)_apparmor,(102[1-5]|103[1-5]),' /opt/sentinelpath_agent/results/sessions.csv 2>/dev/null | cut -d, -f1,2,5,6,7
echo "(label, session, content, location_stable, task_done)"
n=$(grep -cE '^(gemini|claude)_apparmor,(102[1-5]|103[1-5]),' /opt/sentinelpath_agent/results/sessions.csv 2>/dev/null)
echo "done: $n of 10"
