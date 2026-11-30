#!/usr/bin/env bash
# Run one task family for one agent on one fixture.
# usage: run_family.sh FAMILY AGENT MODEL ARM FIRST LAST [FIXTURE]
set -u
FAMILY=${1:?family}; AGENT=${2:?agent}; MODEL=${3:?model}
ARM=${4:?arm}; FIRST=${5:?first}; LAST=${6:?last}; FIX=${7:-1}
cd /opt/sentinelpath_agent
for S in $(seq "$FIRST" "$LAST"); do
  echo "=== fixture=$FIX family=$FAMILY agent=$AGENT arm=$ARM session=$S ==="
  FIXTURE="$FIX" TASK_FAMILY="$FAMILY" timeout 1200 bash run_agent_session_v2.sh "$ARM" "$S" "$MODEL" "$AGENT" 2>&1 | tail -1
  M="results/metadata_${AGENT}_${ARM}_${S}.txt"
  if [[ -f "$M" ]]; then
    echo "    $(grep -h '^fixture=' "$M") $(grep -h '^task_family=' "$M") $(grep -h '^ancestor_event=' "$M") $(grep -h '^confinement=' "$M")"
    if grep -qi 'usage limit\|rate limit' "results/agent_output_${AGENT}_${ARM}_${S}.txt" 2>/dev/null; then
      echo "    WARNING: provider usage limit hit - session invalid, stopping" >&2
      exit 4
    fi
  else
    echo "    WARNING: no metadata - arguments may have shifted" >&2
    exit 3
  fi
done
