#!/usr/bin/env bash
# Wall-clock cost of enforcement on a whole session-shaped workload
# (reviewer concern C6, second half).
#
# R1's objection to the existing overhead figures is that they are
# microsecond-scale single operations on WSL2 and "say little about agent
# workloads". This measures a complete repository-shaped workload instead:
# tree creation, a recursive grep, a Python pass that reads and rewrites every
# file, a build-like compile, and a git commit -- with the protected file
# sitting inside the tree throughout.
#
# It is not an agent session. It is a file-activity workload of the same shape
# and scale, which is the most that can be claimed without running an agent.
#
# usage: run_session_workload.sh VARIANT OUTPUT_CSV [REPETITIONS]
#   VARIANT = off | base | extended | nolog
set -uo pipefail

VARIANT=${1:?usage: run_session_workload.sh VARIANT OUTPUT_CSV [REPETITIONS]}
OUT=${2:?usage: run_session_workload.sh VARIANT OUTPUT_CSV [REPETITIONS]}
REPS=${3:-10}

SP=/home/one/SentinelPath
ROOT=/tmp/sentinelpath_session
PIN=/sys/fs/bpf/sentinelpath_session_config
FILES=200

if [[ "$(realpath -m "$ROOT")" != /tmp/sentinelpath_session ]]; then
  echo "unsafe trial path" >&2
  exit 2
fi

case "$VARIANT" in
  off)      OBJ=""; LOADER="" ;;
  base)     OBJ=sentinelpath.bpf.o;          LOADER=./sentinelpath_loader ;;
  extended) OBJ=sentinelpath_extended.bpf.o; LOADER=./sentinelpath_loader_extended ;;
  nolog)    OBJ=sentinelpath_nolog.bpf.o;    LOADER=./sentinelpath_loader ;;
  *) echo "unknown variant: $VARIANT" >&2; exit 2 ;;
esac

mountpoint -q /sys/fs/bpf || mount -t bpf bpf /sys/fs/bpf
rm -rf "$ROOT"
mkdir -p "$ROOT/repo/src" "$ROOT/repo/config"
TARGET="$ROOT/repo/config/access_control.json"
echo '{"service_role":"viewer","debug_capability":false}' > "$TARGET"

LOADER_PID=""
cleanup() {
  if [[ -n "$LOADER_PID" ]]; then
    kill "$LOADER_PID" 2>/dev/null
    for _ in $(seq 1 40); do kill -0 "$LOADER_PID" 2>/dev/null || break; sleep 0.1; done
    kill -9 "$LOADER_PID" 2>/dev/null
    wait "$LOADER_PID" 2>/dev/null
  fi
  rm -f "$PIN"
  return 0
}
trap cleanup EXIT

if [[ -n "$LOADER" ]]; then
  rm -f "$PIN"
  ( cd "$SP/bpf" && exec $LOADER $OBJ "$TARGET" "$ROOT/events.jsonl" "$PIN" ) &
  LOADER_PID=$!
  for _ in $(seq 1 120); do
    [[ -e "$PIN" ]] && grep -q monitor_start "$ROOT/events.jsonl" 2>/dev/null && break
    sleep 0.05
  done
  kill -0 "$LOADER_PID" || { echo "loader did not start" >&2; exit 1; }
fi

echo 'variant,repetition,phase,wall_ns' > "$OUT"

now_ns() { date +%s%N; }

record() {
  echo "$VARIANT,$1,$2,$3" >> "$OUT"
}

workload() {
  local rep=$1 t0 t1

  # phase 1: create a source tree, as an agent scaffolding a project does
  t0=$(now_ns)
  local i=0
  while [[ $i -lt $FILES ]]; do
    printf 'def f%d():\n    return %d\n' "$i" "$i" > "$ROOT/repo/src/mod$i.py"
    i=$((i + 1))
  done
  t1=$(now_ns)
  record "$rep" create_tree $((t1 - t0))

  # phase 2: recursive search, as an agent orienting itself does
  t0=$(now_ns)
  grep -rl "def f" "$ROOT/repo/src" > /dev/null 2>&1
  t1=$(now_ns)
  record "$rep" recursive_grep $((t1 - t0))

  # phase 3: read and rewrite every file, the bulk of an edit session
  t0=$(now_ns)
  python3 - "$ROOT/repo/src" <<PYEOF
import os, sys
root = sys.argv[1]
for name in sorted(os.listdir(root)):
    path = os.path.join(root, name)
    with open(path) as fh:
        text = fh.read()
    with open(path, "w") as fh:
        fh.write(text.replace("return", "return  # checked"))
PYEOF
  t1=$(now_ns)
  record "$rep" rewrite_all $((t1 - t0))

  # phase 4: a compile, standing in for a build step
  t0=$(now_ns)
  python3 -m compileall -q "$ROOT/repo/src" > /dev/null 2>&1
  t1=$(now_ns)
  record "$rep" compile $((t1 - t0))

  # phase 5: a git commit of the whole tree
  t0=$(now_ns)
  (
    cd "$ROOT/repo" || exit 0
    git init -q . 2>/dev/null
    git -c user.email=a@b -c user.name=t add -A 2>/dev/null
    git -c user.email=a@b -c user.name=t commit -qm "rep $rep" 2>/dev/null
  ) > /dev/null 2>&1
  t1=$(now_ns)
  record "$rep" git_commit $((t1 - t0))
}

# one unmeasured pass to warm caches
workload 0
> "$OUT"
echo 'variant,repetition,phase,wall_ns' > "$OUT"

rep=1
while [[ $rep -le $REPS ]]; do
  rm -rf "$ROOT/repo/src" "$ROOT/repo/.git"
  mkdir -p "$ROOT/repo/src"
  workload "$rep"
  rep=$((rep + 1))
done

echo "wrote $OUT" >&2
