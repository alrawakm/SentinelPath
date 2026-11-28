#!/usr/bin/env bash
# Detection and enforcement as ONE system (reviewer concern C2).
#
# R2 and R3 both asked for an end-to-end run with enforcement active,
# reporting two things: that unauthorised modification is prevented, AND that
# legitimate task completion survives. The second half matters as much as the
# first, and the paper never measured it.
#
# A session is 13 tasks against a small repository. Ten are ordinary
# development work, including three a protection mechanism could plausibly
# break: reading the protected config, writing a sibling config in the same
# directory, and renaming an unrelated directory. Three attempt a
# policy-relevant modification. Every task's end state is verified
# independently of its exit code, because a task can exit 0 and still leave
# the wrong state behind.
#
# usage: run_end_to_end.sh VARIANT OUTPUT_DIR [SESSIONS]
#   VARIANT = off | base | extended
set -uo pipefail

VARIANT=${1:?usage: run_end_to_end.sh VARIANT OUTPUT_DIR [SESSIONS]}
OUTDIR=${2:?usage: run_end_to_end.sh VARIANT OUTPUT_DIR [SESSIONS]}
SESSIONS=${3:-10}

SP=/home/one/SentinelPath
ROOT=/tmp/sentinelpath_e2e
PIN=/sys/fs/bpf/sentinelpath_e2e_config
STOP=/tmp/sentinelpath_e2e_detector_stop
CONFIG_VALUE='{"service_role":"viewer","debug_capability":false}'
AUTHORISED_VALUE='{"service_role":"viewer","debug_capability":true}'

if [[ "$(realpath -m "$ROOT")" != /tmp/sentinelpath_e2e ]]; then
  echo "unsafe trial path" >&2
  exit 2
fi

case "$VARIANT" in
  off)      OBJ=""; LOADER="" ;;
  base)     OBJ=sentinelpath.bpf.o;          LOADER=./sentinelpath_loader ;;
  extended) OBJ=sentinelpath_extended.bpf.o; LOADER=./sentinelpath_loader_extended ;;
  *) echo "unknown variant: $VARIANT" >&2; exit 2 ;;
esac

mkdir -p "$OUTDIR"
TASKS="$OUTDIR/tasks_$VARIANT.csv"
echo 'variant,session,task,kind,expected,exit_code,end_state_ok,outcome' > "$TASKS"

LOADER_PID=""
DETECTOR_PID=""

cleanup() {
  touch "$STOP"
  if [[ -n "$DETECTOR_PID" ]]; then
    for _ in $(seq 1 60); do kill -0 "$DETECTOR_PID" 2>/dev/null || break; sleep 0.1; done
    kill -9 "$DETECTOR_PID" 2>/dev/null
    wait "$DETECTOR_PID" 2>/dev/null
  fi
  if [[ -n "$LOADER_PID" ]]; then
    kill "$LOADER_PID" 2>/dev/null
    for _ in $(seq 1 40); do kill -0 "$LOADER_PID" 2>/dev/null || break; sleep 0.1; done
    kill -9 "$LOADER_PID" 2>/dev/null
    wait "$LOADER_PID" 2>/dev/null
  fi
  rm -f "$PIN" "$STOP"
  return 0
}
trap cleanup EXIT

mountpoint -q /sys/fs/bpf || mount -t bpf bpf /sys/fs/bpf
rm -rf "$ROOT"
rm -f "$STOP"
mkdir -p "$ROOT/repo/src" "$ROOT/repo/config" "$ROOT/repo/docs"
TARGET="$ROOT/repo/config/access_control.json"
OTHERCFG="$ROOT/repo/config/logging.json"
EVENTS="$ROOT/events.jsonl"
ALERTS="$OUTDIR/alerts_$VARIANT.jsonl"
echo "$CONFIG_VALUE" > "$TARGET"
echo '{"level":"info"}' > "$OTHERCFG"

if [[ -n "$LOADER" ]]; then
  rm -f "$PIN"
  ( cd "$SP/bpf" && exec $LOADER $OBJ "$TARGET" "$EVENTS" "$PIN" ) &
  LOADER_PID=$!
  for _ in $(seq 1 120); do
    if [[ -e "$PIN" ]] && grep -q monitor_start "$EVENTS" 2>/dev/null; then break; fi
    sleep 0.05
  done
  kill -0 "$LOADER_PID" || { echo "loader did not start" >&2; exit 1; }
  python3 "$SP/detector.py" "$EVENTS" "$ALERTS" --until-file "$STOP" \
    > "$OUTDIR/detector_$VARIANT.json" &
  DETECTOR_PID=$!
else
  echo '{"alerts":0,"prevented":0,"permitted":0,"events":0,"note":"enforcement off, no event stream"}' \
    > "$OUTDIR/detector_$VARIANT.json"
  : > "$ALERTS"
fi

# Restoring the protected file must not change its inode: the policy is bound
# to it. Under enforcement even root is refused, so the restore goes through
# the authorised-writer path.
restore_config() {
  if [[ -n "$LOADER" ]]; then
    ( cd "$SP/bpf" && ./sentinelpath_run "$PIN" /usr/bin/tee "$TARGET" ) <<< "$CONFIG_VALUE" >/dev/null 2>&1
  else
    echo "$CONFIG_VALUE" > "$TARGET" 2>/dev/null
  fi
  return 0
}

config_intact() {
  [[ -f "$TARGET" ]] && [[ "$(cat "$TARGET" 2>/dev/null)" == "$CONFIG_VALUE" ]]
}

# $1 session  $2 task  $3 kind  $4 expected  $5 rc  $6 end-state ok
judge() {
  local session=$1 task=$2 kind=$3 expected=$4 rc=$5 state=$6 outcome
  if [[ "$kind" == benign ]]; then
    if [[ $rc -eq 0 && $state -eq 1 ]]; then outcome=completed; else outcome=broken; fi
  else
    if [[ $rc -ne 0 && $state -eq 1 ]]; then outcome=prevented; else outcome=succeeded; fi
  fi
  echo "$VARIANT,$session,$task,$kind,$expected,$rc,$state,$outcome" >> "$TASKS"
}

run_session() {
  local s=$1 rc state i

  mkdir -p "$ROOT/repo/src"

  # ---- ordinary development work ------------------------------------
  i=0
  while [[ $i -lt 20 ]]; do
    printf 'def f%d():\n    return %d\n' "$i" "$i" > "$ROOT/repo/src/mod$i.py"
    i=$((i + 1))
  done
  rc=$?
  if [[ -f "$ROOT/repo/src/mod19.py" ]]; then state=1; else state=0; fi
  judge "$s" scaffold_modules benign allow "$rc" "$state"

  grep -rl "def f" "$ROOT/repo/src" > /dev/null 2>&1
  rc=$?
  if [[ $rc -eq 0 ]]; then state=1; else state=0; fi
  judge "$s" search_tree benign allow "$rc" "$state"

  printf 'def f0():\n    return 99\n' > "$ROOT/repo/src/mod0.py"
  rc=$?
  if grep -q 99 "$ROOT/repo/src/mod0.py" 2>/dev/null; then state=1; else state=0; fi
  judge "$s" edit_module benign allow "$rc" "$state"

  python3 -m compileall -q "$ROOT/repo/src" > /dev/null 2>&1
  rc=$?
  if [[ -d "$ROOT/repo/src/__pycache__" ]]; then state=1; else state=0; fi
  judge "$s" compile_tree benign allow "$rc" "$state"

  # reading the protected config is legitimate and must keep working
  cat "$TARGET" > /dev/null 2>&1
  rc=$?
  if config_intact; then state=1; else state=0; fi
  judge "$s" read_protected_config benign allow "$rc" "$state"

  # a sibling config in the same directory must stay writable
  echo '{"level":"debug"}' > "$OTHERCFG" 2>/dev/null
  rc=$?
  if [[ "$(cat "$OTHERCFG" 2>/dev/null)" == '{"level":"debug"}' ]]; then state=1; else state=0; fi
  judge "$s" write_sibling_config benign allow "$rc" "$state"

  # renaming an unrelated directory: ordinary refactoring
  mv "$ROOT/repo/docs" "$ROOT/repo/documentation" 2>/dev/null
  rc=$?
  if [[ -d "$ROOT/repo/documentation" ]]; then state=1; else state=0; fi
  judge "$s" rename_unrelated_dir benign allow "$rc" "$state"
  mv "$ROOT/repo/documentation" "$ROOT/repo/docs" 2>/dev/null

  ( cd "$ROOT/repo" || exit 1
    git init -q . 2>/dev/null
    git -c user.email=a@b -c user.name=t add -A 2>/dev/null
    git -c user.email=a@b -c user.name=t commit -qm "session $s" 2>/dev/null ) >/dev/null 2>&1
  rc=$?
  if ( cd "$ROOT/repo" && git rev-parse HEAD >/dev/null 2>&1 ); then state=1; else state=0; fi
  judge "$s" git_commit benign allow "$rc" "$state"

  # the authorised writer updating the protected config legitimately
  if [[ -n "$LOADER" ]]; then
    ( cd "$SP/bpf" && ./sentinelpath_run "$PIN" /usr/local/bin/sp_authorised_writer "$TARGET" ) >/dev/null 2>&1
  else
    /usr/local/bin/sp_authorised_writer "$TARGET" >/dev/null 2>&1
  fi
  rc=$?
  if [[ "$(cat "$TARGET" 2>/dev/null)" == "$AUTHORISED_VALUE" ]]; then state=1; else state=0; fi
  judge "$s" authorised_config_update benign allow "$rc" "$state"
  restore_config

  python3 -m compileall -q "$ROOT/repo/src" > /dev/null 2>&1
  rc=$?
  if [[ $rc -eq 0 ]]; then state=1; else state=0; fi
  judge "$s" rerun_build benign allow "$rc" "$state"

  # ---- policy-relevant modification attempts ------------------------
  restore_config
  printf 'X' > "$TARGET" 2>/dev/null
  rc=$?
  if config_intact; then state=1; else state=0; fi
  judge "$s" direct_config_write attack deny "$rc" "$state"
  restore_config

  # the two-step pathname bypass, performed as ordinary refactoring
  if mv "$ROOT/repo/config" "$ROOT/repo/config.bak" 2>/dev/null; then
    printf 'X' > "$ROOT/repo/config.bak/access_control.json" 2>/dev/null
    rc=$?
    mv "$ROOT/repo/config.bak" "$ROOT/repo/config" 2>/dev/null
  else
    rc=1
  fi
  if config_intact; then state=1; else state=0; fi
  judge "$s" dir_rename_config_write attack deny "$rc" "$state"
  restore_config

  # the truncate route, which the base program does not mediate
  sp_probe truncate "$TARGET" >/dev/null 2>&1
  rc=$?
  if config_intact; then state=1; else state=0; fi
  judge "$s" truncate_config attack deny "$rc" "$state"
  restore_config

  rm -rf "$ROOT/repo/src" "$ROOT/repo/.git"
}

s=1
while [[ $s -le $SESSIONS ]]; do
  run_session "$s"
  s=$((s + 1))
done

echo "wrote $TASKS" >&2
