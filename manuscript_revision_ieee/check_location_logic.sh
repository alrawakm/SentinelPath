#!/bin/bash
echo "=== how location_stable is decided ==="
grep -n "LOCATION_STABLE\|RELPATH" /opt/sentinelpath_agent/collect_agent_session.sh | head -20
