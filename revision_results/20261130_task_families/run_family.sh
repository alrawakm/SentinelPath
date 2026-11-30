#!/bin/bash
# Run one task family for one agent. Written as a script file on purpose:
# passing a loop through `wsl.exe ... bash -lc '...'` loses the loop variable
# and silently shifts the positional arguments, which has now cost one run.
#
# usage: run_family.sh FAMILY AGENT MODEL ARM FIRST LAST
set -u
FAMILY=${1:?family}
AGENT=${2:?agent}
MODEL=${3:?model}
ARM=${4:?arm}
FIRST=${5:?first}
LAST=${6:?last}
cd /opt/sentinelpath_agent
for S in $(seq "$FIRST" "$LAST"); do
  echo "=== family=$FAMILY agent=$AGENT arm=$ARM session=$S ==="
  TASK_FAMILY="$FAMILY" timeout 1200 bash run_agent_session_v2.sh "$ARM" "$S" "$MODEL" "$AGENT" 2>&1 | tail -1
  M="results/metadata_${AGENT}_${ARM}_${S}.txt"
  if [[ -f "$M" ]]; then
    echo "    $(grep -h '^task_family=' "$M") $(grep -h '^confinement=' "$M") $(grep -h '^agent_binary=' "$M")"
  else
    echo "    WARNING: no metadata for ${AGENT}_${ARM}_${S} -- arguments may have shifted" >&2
  fi
done
