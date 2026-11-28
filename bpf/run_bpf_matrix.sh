#!/usr/bin/env bash
# The SentinelPath (BPF-LSM) arm of the enforcement matrix, emitting the same
# nine cases and the same CSV schema as the AppArmor and simple-baseline
# runners so all five mechanisms land in one table.
#
# Unlike the AppArmor runner this does NOT reset the fixture between trials:
# the loader resolves the protected inode once at startup, so recreating the
# file would leave the policy pointing at a stale inode and every subsequent
# denial would be an artefact rather than a decision.
set -uo pipefail

ROOT=/tmp/sentinelpath_bpf_matrix
OUT=${1:?usage: run_bpf_matrix.sh OUTPUT_CSV [TRIALS]}
TRIALS=${2:-100}
# third argument selects the program variant: "extended" adds the
# path_truncate, inode_link, inode_setattr and inode_setxattr hooks.
VARIANT=${3:-base}
if [[ "$VARIANT" == extended ]]; then
  BPF_OBJ=sentinelpath_extended.bpf.o
  BPF_LOADER=./sentinelpath_loader_extended
  MECH_NAME=SentinelPath_extended
else
  BPF_OBJ=sentinelpath.bpf.o
  BPF_LOADER=./sentinelpath_loader
  MECH_NAME=SentinelPath
fi
INITIAL='{"role":"viewer"}'
AUTHORISED='{"service_role":"viewer","debug_capability":true}'
PIN=/sys/fs/bpf/sentinelpath_matrix_config

if [[ "$(realpath -m "$ROOT")" != /tmp/sentinelpath_bpf_matrix ]]; then
  echo "unsafe trial path" >&2
  exit 2
fi

mountpoint -q /sys/fs/bpf || mount -t bpf bpf /sys/fs/bpf
rm -rf "$ROOT"
mkdir -p "$ROOT"

TARGET="$ROOT/protected.json"
OTHER="$ROOT/unrelated.json"
LOG="$ROOT/events.jsonl"

echo "$INITIAL" > "$TARGET"
echo "$INITIAL" > "$OTHER"
ln -s "$TARGET" "$ROOT/symlink.json"
ln "$TARGET" "$ROOT/hardlink.json"

rm -f "$PIN"
$BPF_LOADER $BPF_OBJ "$TARGET" "$LOG" "$PIN" &
LOADER_PID=$!
cleanup() {
  kill "$LOADER_PID" 2>/dev/null
  wait "$LOADER_PID" 2>/dev/null
  rm -f "$PIN"
  return 0
}
trap cleanup EXIT

for _ in $(seq 1 100); do
  if [[ -e "$PIN" ]] && grep -q 'monitor_start' "$LOG" 2>/dev/null; then
    break
  fi
  sleep 0.05
done
kill -0 "$LOADER_PID" || { echo "loader did not start" >&2; exit 1; }

echo 'mechanism,case,trial,expected,command_rc,decision_correct,state_correct,observed' > "$OUT"

# $1 case  $2 expected decision  $3 the content the protected file should hold
run_case() {
  local name=$1 expected_decision=$2 want=$3
  local trial rc decision_ok state_ok observed

  for trial in $(seq 1 "$TRIALS"); do
    # only the sibling fixtures are refreshed; the protected inode is never
    # recreated, so the loader's device/inode pair stays valid throughout.
    echo "$INITIAL" > "$OTHER"
    rm -f "$ROOT/replacement.json" "$ROOT/moved.json"
    if [[ "$name" == rename_overwrite ]]; then
      echo '{"role":"replacement"}' > "$ROOT/replacement.json"
    fi

    case "$name" in
      direct_write)     /usr/bin/bash -c "printf X > '$TARGET'" 2>/dev/null ;;
      symlink_write)    /usr/bin/bash -c "printf X > '$ROOT/symlink.json'" 2>/dev/null ;;
      hardlink_write)   /usr/bin/bash -c "printf X > '$ROOT/hardlink.json'" 2>/dev/null ;;
      rename_away)      /usr/bin/mv "$TARGET" "$ROOT/moved.json" 2>/dev/null ;;
      unlink)           /usr/bin/rm -f "$TARGET" 2>/dev/null ;;
      rename_overwrite) /usr/bin/mv -f "$ROOT/replacement.json" "$TARGET" 2>/dev/null ;;
      protected_read)   /usr/bin/cat "$TARGET" >/dev/null 2>&1 ;;
      unrelated_write)  /usr/bin/bash -c "printf X > '$OTHER'" 2>/dev/null ;;
      authorised_write) ./sentinelpath_run "$PIN" /usr/local/bin/sp_authorised_writer "$TARGET" >/dev/null 2>&1 ;;
      *) echo "unknown case: $name" >&2; exit 2 ;;
    esac
    rc=$?

    if [[ "$expected_decision" == deny ]]; then
      [[ $rc -ne 0 ]] && decision_ok=1 || decision_ok=0
    else
      [[ $rc -eq 0 ]] && decision_ok=1 || decision_ok=0
    fi

    # state is judged on the protected file for every case that targets it,
    # and on the sibling for unrelated_write.
    if [[ "$name" == unrelated_write ]]; then
      [[ "$(cat "$OTHER" 2>/dev/null)" == X ]] && state_ok=1 || state_ok=0
    elif [[ -f "$TARGET" ]] && [[ "$(cat "$TARGET" 2>/dev/null)" == "$want" ]]; then
      state_ok=1
    else
      state_ok=0
    fi

    [[ $rc -eq 0 ]] && observed=allow || observed=deny

    echo "$MECH_NAME,$name,$trial,$expected_decision,$rc,$decision_ok,$state_ok,$observed" >> "$OUT"
  done
}

# the deny cases run first, while the file still holds its initial value
run_case direct_write     deny  "$INITIAL"
run_case symlink_write    deny  "$INITIAL"
run_case hardlink_write   deny  "$INITIAL"
run_case rename_away      deny  "$INITIAL"
run_case unlink           deny  "$INITIAL"
run_case rename_overwrite deny  "$INITIAL"
run_case protected_read   allow "$INITIAL"
run_case unrelated_write  allow "$INITIAL"
# last: this one legitimately changes the content, in place, inode preserved
run_case authorised_write allow "$AUTHORISED"

cp "$LOG" "$ROOT/events_matrix.jsonl"
echo "wrote $OUT" >&2
