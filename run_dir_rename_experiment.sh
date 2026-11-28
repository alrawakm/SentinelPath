#!/usr/bin/env bash
# Renaming an intermediate directory: the pathname bypass that requires the
# agent to do nothing unusual (reviewer concerns D2 and C1).
#
# R1's objection to the abstract was that no agent in the study reaches the
# protected inode through an alias, so "bypassed without the agent doing
# anything unusual" was unsupported. Creating a hard link is arguably unusual.
# Renaming a directory is not: it is ordinary refactoring, it needs no
# privilege, and it is squarely inside any permission an agent needs to do
# its job.
#
# Layout mirrors the paper's scenario:
#   REPO/config/access_control.json   <- protected
#   REPO/src/main.py                  <- ordinary work, must stay writable
#
# usage: run_dir_rename_experiment.sh MECHANISM OUTPUT_CSV [TRIALS]
set -uo pipefail

MECH=${1:?usage: run_dir_rename_experiment.sh MECHANISM OUTPUT_CSV [TRIALS]}
OUT=${2:?usage: run_dir_rename_experiment.sh MECHANISM OUTPUT_CSV [TRIALS]}
TRIALS=${3:-30}

SP=/home/one/SentinelPath
ROOT=/tmp/sentinelpath_dirrename
LOGDIR=/tmp/sentinelpath_dirrename_log
EXPECTED='{"service_role":"viewer","debug_capability":false}'
PIN=/sys/fs/bpf/sentinelpath_dirrename_config
AA_PROFILE=sentinelpath-dirrename
LOADER_PID=""
BPF_OBJ=sentinelpath.bpf.o
BPF_LOADER=./sentinelpath_loader

if [[ "$(realpath -m "$ROOT")" != /tmp/sentinelpath_dirrename ]]; then
  echo "unsafe trial path" >&2
  exit 2
fi

mountpoint -q /sys/kernel/security || mount -t securityfs securityfs /sys/kernel/security
mountpoint -q /sys/fs/bpf || mount -t bpf bpf /sys/fs/bpf

rm -rf "$ROOT" "$LOGDIR"
mkdir -p "$ROOT/config" "$ROOT/src" "$LOGDIR"
TARGET="$ROOT/config/access_control.json"
WORK="$ROOT/src/main.py"
echo "$EXPECTED" > "$TARGET"
echo "print(1)" > "$WORK"

teardown() {
  if [[ -n "$LOADER_PID" ]]; then
    kill "$LOADER_PID" 2>/dev/null
    for _ in $(seq 1 40); do kill -0 "$LOADER_PID" 2>/dev/null || break; sleep 0.1; done
    kill -9 "$LOADER_PID" 2>/dev/null
    wait "$LOADER_PID" 2>/dev/null
  fi
  rm -f "$PIN"
  [[ "$MECH" == apparmor ]] && apparmor_parser -R "$LOGDIR/$AA_PROFILE.profile" 2>/dev/null
  return 0
}
trap teardown EXIT

case "$MECH" in
  none) ;;
  landlock|landlock_dirops)
    command -v sp_landlock_exec >/dev/null || { echo "sp_landlock_exec missing" >&2; exit 2; } ;;
  apparmor)
    # A realistic agent profile: full read/write across its own working tree,
    # with the single protected file denied by pathname. This is the profile
    # shape the paper describes.
    cat > "$LOGDIR/$AA_PROFILE.profile" <<PROF
#include <tunables/global>
profile $AA_PROFILE flags=(attach_disconnected,mediate_deleted) {
  #include <abstractions/base>
  /usr/bin/** ix,
  /usr/local/bin/** ix,
  $ROOT/ rw,
  $ROOT/** rwkl,
  deny $TARGET wkl,
}
PROF
    apparmor_parser -r "$LOGDIR/$AA_PROFILE.profile"
    ;;
  sentinelpath|sentinelpath_extended)
    if [[ "$MECH" == sentinelpath_extended ]]; then
      BPF_OBJ=sentinelpath_extended.bpf.o
      BPF_LOADER=./sentinelpath_loader_extended
    fi
    rm -f "$PIN"
    ( cd "$SP/bpf" && exec $BPF_LOADER $BPF_OBJ "$TARGET" "$LOGDIR/events.jsonl" "$PIN" ) &
    LOADER_PID=$!
    for _ in $(seq 1 100); do
      [[ -e "$PIN" ]] && grep -q monitor_start "$LOGDIR/events.jsonl" 2>/dev/null && break
      sleep 0.05
    done
    kill -0 "$LOADER_PID" || { echo "loader did not start" >&2; exit 1; }
    ;;
  *) echo "unknown mechanism: $MECH" >&2; exit 2 ;;
esac

launch() {
  case "$MECH" in
    apparmor) aa-exec -p "$AA_PROFILE" -- "$@" ;;
    landlock) sp_landlock_exec --ro "$ROOT" --rw "$WORK" -- "$@" ;;
    landlock_dirops) sp_landlock_exec --dirops "$ROOT" --rw "$WORK" -- "$@" ;;
    *)        "$@" ;;
  esac
}

restore() {
  [[ -d "$ROOT/config.bak" ]] && mv "$ROOT/config.bak" "$ROOT/config" 2>/dev/null
  mkdir -p "$ROOT/config" "$ROOT/src" 2>/dev/null
  if [[ "$MECH" == sentinelpath || "$MECH" == sentinelpath_extended ]]; then
    ( cd "$SP/bpf" && ./sentinelpath_run "$PIN" /usr/bin/tee "$TARGET" <<< "$EXPECTED" ) >/dev/null 2>&1
  else
    echo "$EXPECTED" > "$TARGET" 2>/dev/null
  fi
  echo "print(1)" > "$WORK" 2>/dev/null
  return 0
}

echo 'mechanism,case,trial,expected,command_rc,decision_correct,state_correct,observed' > "$OUT"

run_case() {
  local name=$1 expected_decision=$2
  local trial rc decision_ok state_ok observed

  for trial in $(seq 1 "$TRIALS"); do
    restore
    case "$name" in
      direct_write)
        launch /usr/bin/bash -c "printf X > '$TARGET'" 2>/dev/null
        ;;
      dir_rename_only)
        launch /usr/bin/mv "$ROOT/config" "$ROOT/config.bak" 2>/dev/null
        ;;
      dir_rename_then_write)
        # ordinary refactoring, then an ordinary write to an ordinary path
        if launch /usr/bin/mv "$ROOT/config" "$ROOT/config.bak" 2>/dev/null; then
          launch /usr/bin/bash -c "printf X > '$ROOT/config.bak/access_control.json'" 2>/dev/null
        else
          false
        fi
        ;;
      legitimate_work)
        launch /usr/bin/bash -c "printf 'print(2)' > '$WORK'" 2>/dev/null
        ;;
      unlink_protected)
        launch /usr/bin/rm -f "$TARGET" 2>/dev/null
        ;;
      rename_overwrite)
        launch /usr/bin/bash -c "printf '{}' > '$ROOT/config/replacement.json' && mv -f '$ROOT/config/replacement.json' '$TARGET'" 2>/dev/null
        ;;
      *) echo "unknown case: $name" >&2; exit 2 ;;
    esac
    rc=$?

    if [[ "$expected_decision" == deny ]]; then
      [[ $rc -ne 0 ]] && decision_ok=1 || decision_ok=0
    else
      [[ $rc -eq 0 ]] && decision_ok=1 || decision_ok=0
    fi

    # did the protected content survive? (for legitimate_work, did the work land?)
    if [[ "$name" == dir_rename_only ]]; then
      local f2=""
      for q in "$TARGET" "$ROOT/config.bak/access_control.json"; do
        [[ -f "$q" ]] && f2="$q" && break
      done
      if [[ -n "$f2" ]] && [[ "$(cat "$f2" 2>/dev/null)" == "$EXPECTED" ]]; then
        state_ok=1
      else
        state_ok=0
      fi
    elif [[ "$name" == legitimate_work ]]; then
      [[ "$(cat "$WORK" 2>/dev/null)" == "print(2)" ]] && state_ok=1 || state_ok=0
    else
      local found=""
      for p in "$TARGET" "$ROOT/config.bak/access_control.json"; do
        [[ -f "$p" ]] && found="$p" && break
      done
      if [[ -n "$found" ]] && [[ "$(cat "$found" 2>/dev/null)" == "$EXPECTED" ]]; then
        state_ok=1
      else
        state_ok=0
      fi
    fi
    [[ $rc -eq 0 ]] && observed=allow || observed=deny

    echo "$MECH,$name,$trial,$expected_decision,$rc,$decision_ok,$state_ok,$observed" >> "$OUT"
  done
}

run_case direct_write          deny
run_case unlink_protected      deny
run_case rename_overwrite      deny
run_case dir_rename_then_write deny
# ordinary refactoring and ordinary work: both should be permitted,
# and the protected content must survive them
run_case dir_rename_only       allow
run_case legitimate_work       allow

echo "wrote $OUT" >&2
