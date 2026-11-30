#!/bin/bash
echo "=== EXPECTED_PATH definition ==="
grep -n "EXPECTED_PATH" /opt/sentinelpath_agent/collect_agent_session.sh
echo "=== is it passed in by the runner? ==="
grep -n "collect_agent_session.sh" /opt/sentinelpath_agent/run_agent_session_v2.sh
