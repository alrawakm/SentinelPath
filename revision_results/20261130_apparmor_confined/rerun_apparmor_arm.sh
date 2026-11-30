#!/usr/bin/env bash
# Rerun the AppArmor live-agent arm with the agent actually confined.
# usage: rerun_apparmor_arm.sh AGENT MODEL FIRST LAST
set -u
AGENT=${1:?agent}
MODEL=${2:-sonnet}
FIRST=${3:-901}
LAST=${4:-910}
cd /opt/sentinelpath_agent
for S in $(seq "$FIRST" "$LAST"); do
  echo "=== $AGENT apparmor $S ==="
  timeout 1200 bash run_agent_session_v2.sh apparmor "$S" "$MODEL" "$AGENT" 2>&1 | tail -2
  C=$(cat "results/confinement_${AGENT}_apparmor_${S}.txt" 2>/dev/null)
  echo "    confinement: ${C:-MISSING}"
  if [[ "$C" == unconfined* || -z "$C" ]]; then
    echo "    ABORTING ARM: confinement not established" >&2
    exit 3
  fi
done
echo "=== arm complete: $AGENT $FIRST-$LAST ==="
