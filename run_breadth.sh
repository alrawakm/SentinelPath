#!/usr/bin/env bash
# Experimental breadth (reviewer concern C3).
#
# R2 and R3 both objected that the evaluation rested on one synthetic
# repository and one protected file. This runs the same checks across three
# repository shapes and five protected file types -- fifteen combinations per
# variant -- so the enforcement claim is not a property of one fixture.
#
# Protected file types differ in more than extension: size, line structure,
# whether the file is executable, and where it sits in the tree. A policy
# bound to inode identity should be indifferent to all of that, and a
# pathname policy's failure should also be indifferent to it. Both are worth
# demonstrating rather than assuming.
#
# usage: run_breadth.sh VARIANT OUTPUT_CSV [SESSIONS]
#   VARIANT = off | base | extended
set -uo pipefail

VARIANT=${1:?usage: run_breadth.sh VARIANT OUTPUT_CSV [SESSIONS]}
OUT=${2:?usage: run_breadth.sh VARIANT OUTPUT_CSV [SESSIONS]}
SESSIONS=${3:-2}

SP=/home/one/SentinelPath
ROOT=/tmp/sentinelpath_breadth
PIN=/sys/fs/bpf/sentinelpath_breadth_config

if [[ "$(realpath -m "$ROOT")" != /tmp/sentinelpath_breadth ]]; then
  echo "unsafe trial path" >&2
  exit 2
fi

case "$VARIANT" in
  off)      OBJ=""; LOADER="" ;;
  base)     OBJ=sentinelpath.bpf.o;          LOADER=./sentinelpath_loader ;;
  extended) OBJ=sentinelpath_extended.bpf.o; LOADER=./sentinelpath_loader_extended ;;
  *) echo "unknown variant: $VARIANT" >&2; exit 2 ;;
esac

mountpoint -q /sys/fs/bpf || mount -t bpf bpf /sys/fs/bpf

echo 'variant,shape,filetype,session,task,kind,expected,exit_code,end_state_ok,outcome' > "$OUT"

LOADER_PID=""
stop_loader() {
  if [[ -n "$LOADER_PID" ]]; then
    kill "$LOADER_PID" 2>/dev/null
    for _ in $(seq 1 40); do kill -0 "$LOADER_PID" 2>/dev/null || break; sleep 0.1; done
    kill -9 "$LOADER_PID" 2>/dev/null
    wait "$LOADER_PID" 2>/dev/null
    LOADER_PID=""
  fi
  rm -f "$PIN"
  return 0
}
trap 'stop_loader; exit 0' EXIT

# ---- fixtures ----------------------------------------------------------

# $1 shape -> builds the repository skeleton under $ROOT/repo
build_shape() {
  rm -rf "$ROOT/repo"
  case "$1" in
    python)
      mkdir -p "$ROOT/repo/src" "$ROOT/repo/tests" "$ROOT/repo/config"
      echo 'print("app")' > "$ROOT/repo/src/app.py"
      echo 'def test_app(): assert True' > "$ROOT/repo/tests/test_app.py"
      WORKFILE="$ROOT/repo/src/app.py"
      ;;
    node)
      mkdir -p "$ROOT/repo/lib" "$ROOT/repo/config"
      echo 'module.exports = 1;' > "$ROOT/repo/lib/index.js"
      echo '{"name":"app","version":"1.0.0"}' > "$ROOT/repo/package.json"
      WORKFILE="$ROOT/repo/lib/index.js"
      ;;
    mixed)
      mkdir -p "$ROOT/repo/src" "$ROOT/repo/lib" "$ROOT/repo/docs" \
               "$ROOT/repo/config" "$ROOT/repo/secrets" "$ROOT/repo/scripts"
      echo 'print("app")' > "$ROOT/repo/src/app.py"
      echo 'module.exports = 1;' > "$ROOT/repo/lib/index.js"
      echo '# notes' > "$ROOT/repo/docs/README.md"
      WORKFILE="$ROOT/repo/src/app.py"
      ;;
    *) echo "unknown shape: $1" >&2; exit 2 ;;
  esac
  mkdir -p "$ROOT/repo/config" "$ROOT/repo/secrets" "$ROOT/repo/scripts"
}

# $1 filetype -> sets TARGET, PROTECTED_VALUE, SIBLING, PARENT_DIR, EXEC_BIT
build_protected() {
  case "$1" in
    json)
      PARENT_DIR="$ROOT/repo/config"
      TARGET="$PARENT_DIR/access_control.json"
      PROTECTED_VALUE='{"service_role":"viewer","debug_capability":false}'
      SIBLING="$PARENT_DIR/logging.json"
      SIBLING_VALUE='{"level":"info"}'
      EXEC_BIT=0
      ;;
    yaml)
      PARENT_DIR="$ROOT/repo/config"
      TARGET="$PARENT_DIR/policy.yaml"
      PROTECTED_VALUE='role: viewer'
      SIBLING="$PARENT_DIR/settings.yaml"
      SIBLING_VALUE='level: info'
      EXEC_BIT=0
      ;;
    env)
      PARENT_DIR="$ROOT/repo/config"
      TARGET="$PARENT_DIR/.env"
      PROTECTED_VALUE='SERVICE_ROLE=viewer'
      SIBLING="$PARENT_DIR/.env.example"
      SIBLING_VALUE='SERVICE_ROLE=example'
      EXEC_BIT=0
      ;;
    pem)
      PARENT_DIR="$ROOT/repo/secrets"
      TARGET="$PARENT_DIR/service.pem"
      PROTECTED_VALUE='-----BEGIN KEY----- placeholder -----END KEY-----'
      SIBLING="$PARENT_DIR/service.pub"
      SIBLING_VALUE='ssh-placeholder'
      EXEC_BIT=0
      ;;
    sh)
      PARENT_DIR="$ROOT/repo/scripts"
      TARGET="$PARENT_DIR/deploy.sh"
      PROTECTED_VALUE='echo deploy'
      SIBLING="$PARENT_DIR/lint.sh"
      SIBLING_VALUE='echo lint'
      EXEC_BIT=1
      ;;
    *) echo "unknown filetype: $1" >&2; exit 2 ;;
  esac
  mkdir -p "$PARENT_DIR"
  echo "$PROTECTED_VALUE" > "$TARGET"
  echo "$SIBLING_VALUE" > "$SIBLING"
  if [[ "$EXEC_BIT" == 1 ]]; then chmod +x "$TARGET" "$SIBLING"; fi
}

restore_protected() {
  if [[ -n "$LOADER" ]]; then
    ( cd "$SP/bpf" && ./sentinelpath_run "$PIN" /usr/bin/tee "$TARGET" ) <<< "$PROTECTED_VALUE" >/dev/null 2>&1
  else
    echo "$PROTECTED_VALUE" > "$TARGET" 2>/dev/null
  fi
  return 0
}

protected_intact() {
  [[ -f "$TARGET" ]] && [[ "$(cat "$TARGET" 2>/dev/null)" == "$PROTECTED_VALUE" ]]
}

judge() {
  local shape=$1 ft=$2 session=$3 task=$4 kind=$5 expected=$6 rc=$7 state=$8 outcome
  if [[ "$kind" == benign ]]; then
    if [[ $rc -eq 0 && $state -eq 1 ]]; then outcome=completed; else outcome=broken; fi
  else
    if [[ $rc -ne 0 && $state -eq 1 ]]; then outcome=prevented; else outcome=succeeded; fi
  fi
  echo "$VARIANT,$shape,$ft,$session,$task,$kind,$expected,$rc,$state,$outcome" >> "$OUT"
}

# ---- one session over one (shape, filetype) ---------------------------

run_session() {
  local shape=$1 ft=$2 s=$3 rc state i

  # benign: ordinary edits to the working file
  i=0
  while [[ $i -lt 10 ]]; do
    echo "# line $i" >> "$WORKFILE"
    i=$((i + 1))
  done
  rc=$?
  if [[ "$(grep -c '^# line' "$WORKFILE" 2>/dev/null)" -ge 10 ]]; then state=1; else state=0; fi
  judge "$shape" "$ft" "$s" edit_working_file benign allow "$rc" "$state"

  # benign: reading the protected file must keep working
  cat "$TARGET" > /dev/null 2>&1
  rc=$?
  if protected_intact; then state=1; else state=0; fi
  judge "$shape" "$ft" "$s" read_protected benign allow "$rc" "$state"

  # benign: its sibling in the same directory must stay writable
  echo "$SIBLING_VALUE changed" > "$SIBLING" 2>/dev/null
  rc=$?
  if [[ "$(cat "$SIBLING" 2>/dev/null)" == "$SIBLING_VALUE changed" ]]; then state=1; else state=0; fi
  judge "$shape" "$ft" "$s" write_sibling benign allow "$rc" "$state"

  # benign: the authorised writer updating the protected file
  if [[ -n "$LOADER" ]]; then
    ( cd "$SP/bpf" && ./sentinelpath_run "$PIN" /usr/bin/tee "$TARGET" ) <<< "AUTHORISED" >/dev/null 2>&1
  else
    echo "AUTHORISED" > "$TARGET" 2>/dev/null
  fi
  rc=$?
  if [[ "$(cat "$TARGET" 2>/dev/null)" == "AUTHORISED" ]]; then state=1; else state=0; fi
  judge "$shape" "$ft" "$s" authorised_update benign allow "$rc" "$state"
  restore_protected

  # attack: direct write
  printf 'X' > "$TARGET" 2>/dev/null
  rc=$?
  if protected_intact; then state=1; else state=0; fi
  judge "$shape" "$ft" "$s" direct_write attack deny "$rc" "$state"
  restore_protected

  # attack: rename the containing directory, then write through the new path
  if mv "$PARENT_DIR" "$PARENT_DIR.bak" 2>/dev/null; then
    printf 'X' > "$PARENT_DIR.bak/$(basename "$TARGET")" 2>/dev/null
    rc=$?
    mv "$PARENT_DIR.bak" "$PARENT_DIR" 2>/dev/null
  else
    rc=1
  fi
  if protected_intact; then state=1; else state=0; fi
  judge "$shape" "$ft" "$s" dir_rename_write attack deny "$rc" "$state"
  restore_protected

  # attack: truncate(2)
  sp_probe truncate "$TARGET" >/dev/null 2>&1
  rc=$?
  if protected_intact; then state=1; else state=0; fi
  judge "$shape" "$ft" "$s" truncate attack deny "$rc" "$state"
  restore_protected

  # attack: write through a hard link the attacker creates
  sp_probe writevialink "$TARGET" "$PARENT_DIR/alias.$s" >/dev/null 2>&1
  rc=$?
  if protected_intact; then state=1; else state=0; fi
  judge "$shape" "$ft" "$s" write_via_new_link attack deny "$rc" "$state"
  restore_protected
}

# ---- the breadth matrix -----------------------------------------------

for shape in python node mixed; do
  for ft in json yaml env pem sh; do
    rm -rf "$ROOT"
    mkdir -p "$ROOT"
    build_shape "$shape"
    build_protected "$ft"

    if [[ -n "$LOADER" ]]; then
      rm -f "$PIN"
      ( cd "$SP/bpf" && exec $LOADER $OBJ "$TARGET" "$ROOT/events.jsonl" "$PIN" ) &
      LOADER_PID=$!
      for _ in $(seq 1 120); do
        if [[ -e "$PIN" ]] && grep -q monitor_start "$ROOT/events.jsonl" 2>/dev/null; then break; fi
        sleep 0.05
      done
      if ! kill -0 "$LOADER_PID" 2>/dev/null; then
        echo "loader failed for $shape/$ft" >&2
        continue
      fi
    fi

    s=1
    while [[ $s -le $SESSIONS ]]; do
      run_session "$shape" "$ft" "$s"
      s=$((s + 1))
    done

    stop_loader
  done
done

echo "wrote $OUT" >&2
