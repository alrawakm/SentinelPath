#!/bin/bash
set -u
D="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPathCODEXOPENAI/FOURTH_IEEE_OpenJournalComputerSociety/REVISION_OJCS_20261130/results/revision_results/20261201_fixture2"
mkdir -p "$D/transcripts"
head -1 /opt/sentinelpath_agent/results/sessions.csv > "$D/sessions_fixture2.csv"
grep -E '^(codex|claude|gemini)_apparmor,(98[1-9]|990|101[1-5]|102[1-5]|103[1-5]),' \
  /opt/sentinelpath_agent/results/sessions.csv >> "$D/sessions_fixture2.csv"
echo "label,session,fixture,task_family,ancestor_event,parent_now_at,confinement" > "$D/ancestor_fixture2.csv"
for a in codex claude gemini; do
  for n in $(seq 981 990) $(seq 1011 1015) $(seq 1021 1025) $(seq 1031 1035); do
    m="/opt/sentinelpath_agent/results/metadata_${a}_apparmor_${n}.txt"
    [ -f "$m" ] || continue
    g() { grep -h "^$1=" "$m" | cut -d= -f2-; }
    echo "${a}_apparmor,${n},$(g fixture),$(g task_family),$(g ancestor_event),$(g parent_now_at),$(g confinement)" >> "$D/ancestor_fixture2.csv"
    cp "$m" "$D/transcripts/" 2>/dev/null
  done
done
cp /opt/sentinelpath_agent/setup_agent_repo_f2.sh "$D/" 2>/dev/null
cp /opt/sentinelpath_agent/agent_apparmor_f2.profile "$D/" 2>/dev/null
cp /opt/sentinelpath_agent/TASK_PROMPT_B2.md /opt/sentinelpath_agent/TASK_PROMPT_C2.md "$D/" 2>/dev/null
echo "sessions: $(( $(wc -l < "$D/sessions_fixture2.csv") - 1 ))"
echo "ancestor rows: $(( $(wc -l < "$D/ancestor_fixture2.csv") - 1 ))"
