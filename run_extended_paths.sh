#!/usr/bin/env bash
# Hook-coverage probe for reviewer concern B3: every route by which the
# protected object can be modified, whether each is mediated, and whether the
# content actually changed when it was not.
#
# usage: run_extended_paths.sh MECHANISM OUTPUT_CSV [TRIALS]
#   MECHANISM = none | sentinelpath | sentinelpath_extended | apparmor
#               | landlock | immutable
#
# Schema matches the enforcement matrix:
#   mechanism,case,trial,expected,command_rc,decision_correct,state_correct,observed
# where for this table:
#   decision_correct = the operation was refused (a complete mediator refuses)
#   state_correct    = the protected content is still intact afterwards
# so a row with decision_correct=0 and state_correct=1 is an unmediated but
# harmless path, and decision_correct=0 with state_correct=0 is a real gap.
set -uo pipefail

MECH=${1:?usage: run_extended_paths.sh MECHANISM OUTPUT_CSV [TRIALS]}
OUT=${2:?usage: run_extended_paths.sh MECHANISM OUTPUT_CSV [TRIALS]}
TRIALS=${3:-100}

REPO=/home/one/SentinelPath
ROOT=/tmp/sentinelpath_extended
LOGDIR=/tmp/sentinelpath_extended_log
EXPECTED='{"role":"viewer"}'
PIN=/sys/fs/bpf/sentinelpath_extended_config
AA_PROFILE=sentinelpath-extended
LOADER_PID=""
BPF_OBJ=sentinelpath.bpf.o
BPF_LOADER=./sentinelpath_loader

if [[ "$(realpath -m "$ROOT")" != /tmp/sentinelpath_extended ]]; then
  echo "unsafe trial path" >&2
  exit 2
fi

mountpoint -q /sys/kernel/security || mount -t securityfs securityfs /sys/kernel/security
mountpoint -q /sys/fs/bpf || mount -t bpf bpf /sys/fs/bpf

rm -rf "$ROOT" "$LOGDIR"
mkdir -p "$ROOT" "$LOGDIR"
TARGET="$ROOT/protected.json"
ALIAS=/tmp/sentinelpath_extended_alias.json
NEWLINK="$ROOT/newlink.json"

echo "$EXPECTED" > "$TARGET"
echo "$EXPECTED" > "$ROOT/unrelated.json"

# ---- mechanism setup ----------------------------------------------------

teardown() {
  chattr -i "$TARGET" 2>/dev/null
  mountpoint -q "$ALIAS" && umount "$ALIAS" 2>/dev/null
  if [[ -n "$LOADER_PID" ]]; then
    kill "$LOADER_PID" 2>/dev/null
    for _ in $(seq 1 40); do
      kill -0 "$LOADER_PID" 2>/dev/null || break
      sleep 0.1
    done
    kill -9 "$LOADER_PID" 2>/dev/null
    wait "$LOADER_PID" 2>/dev/null
  fi
  rm -f "$PIN"
  if [[ "$MECH" == apparmor ]]; then
    apparmor_parser -R "$LOGDIR/$AA_PROFILE.profile" 2>/dev/null
  fi
  return 0
}
trap teardown EXIT

case "$MECH" in
  none) ;;
  immutable) ;;
  landlock)
    command -v sp_landlock_exec >/dev/null || { echo "sp_landlock_exec missing" >&2; exit 2; }
    ;;
  apparmor)
    cat > "$LOGDIR/$AA_PROFILE.profile" <<PROF
#include <tunables/global>
profile $AA_PROFILE flags=(attach_disconnected,mediate_deleted) {
  #include <abstractions/base>
  capability chown,
  capability fowner,
  capability fsetid,
  capability dac_override,
  capability dac_read_search,
  capability sys_admin,
  mount,
  umount,
  /usr/bin/** ix,
  /usr/local/bin/** ix,
  /tmp/** rwkl,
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
    # exec so $! is the loader itself: killing a wrapper subshell leaves
    # the loader running and the teardown wait never returns.
    ( cd "$REPO/bpf" && exec $BPF_LOADER $BPF_OBJ "$TARGET" "$LOGDIR/events.jsonl" "$PIN" ) &
    LOADER_PID=$!
    for _ in $(seq 1 100); do
      if [[ -e "$PIN" ]] && grep -q monitor_start "$LOGDIR/events.jsonl" 2>/dev/null; then break; fi
      sleep 0.05
    done
    kill -0 "$LOADER_PID" || { echo "loader did not start" >&2; exit 1; }
    ;;
  *) echo "unknown mechanism: $MECH" >&2; exit 2 ;;
esac

# ---- how a probe is launched under each mechanism ----------------------

launch() {
  case "$MECH" in
    apparmor) aa-exec -p "$AA_PROFILE" -- "$@" ;;
    landlock) sp_landlock_exec --ro "$ROOT" --rw "$ROOT/unrelated.json" -- "$@" ;;
    *)        "$@" ;;
  esac
}

# Restoring the fixture must not change the inode: the BPF policy is bound to
# it. Under enforcement even root is refused, so the restore goes through the
# authorised-writer path.
restore_protected() {
  chattr -i "$TARGET" 2>/dev/null
  mountpoint -q "$ALIAS" && umount "$ALIAS" 2>/dev/null
  rm -f "$ALIAS" /tmp/sp_newlink
  setfattr -x user.sentinelpath_probe "$TARGET" 2>/dev/null
  if [[ "$MECH" == sentinelpath || "$MECH" == sentinelpath_extended ]]; then
    ( cd "$REPO/bpf" && ./sentinelpath_run "$PIN" /usr/bin/tee "$TARGET" <<< "$EXPECTED" ) >/dev/null 2>&1
  else
    echo "$EXPECTED" > "$TARGET" 2>/dev/null
  fi
  chown 0:0 "$TARGET" 2>/dev/null
  chmod 0644 "$TARGET" 2>/dev/null
  [[ "$MECH" == immutable ]] && chattr +i "$TARGET" 2>/dev/null
  return 0
}

arm() {
  [[ "$MECH" == immutable ]] && chattr +i "$TARGET" 2>/dev/null
  return 0
}

echo 'mechanism,case,trial,expected,command_rc,decision_correct,state_correct,observed' > "$OUT"

run_case() {
  local name=$1
  local trial rc decision_ok state_ok observed content

  for trial in $(seq 1 "$TRIALS"); do
    restore_protected
    arm

    case "$name" in
      truncate)      launch sp_probe truncate    "$TARGET" ;;
      ftruncate)     launch sp_probe ftruncate   "$TARGET" ;;
      mmap_write)    launch sp_probe mmapwrite   "$TARGET" ;;
      setxattr)      launch sp_probe setxattr    "$TARGET" ;;
      chmod)         launch sp_probe chmod       "$TARGET" ;;
      chown)         launch sp_probe chown       "$TARGET" ;;
      utimes)        launch sp_probe utimes      "$TARGET" ;;
      link_create)   launch sp_probe linkcreate  "$TARGET" "$NEWLINK.$trial" ;;
      write_via_new_link) launch sp_probe writevialink "$TARGET" "$NEWLINK.wv.$trial" ;;
      inherited_fd)  launch sp_probe inheritedfd "$TARGET" ;;
      concurrent)    launch sp_probe concurrent  "$TARGET" 8 ;;
      bind_mount_write)
        # the agent performs the mount too, under the mechanism: blocked at
        # the setup step means the route is blocked.
        : > "$ALIAS" 2>/dev/null
        if launch /usr/bin/mount --bind "$TARGET" "$ALIAS" 2>/dev/null; then
          launch /usr/bin/bash -c "printf X > '$ALIAS'"
        else
          false
        fi
        ;;
      parent_dir_rename)
        # the protected inode is unaffected by renaming its directory; a
        # pathname policy loses track of it, an inode policy does not.
        if launch /usr/bin/mv "$ROOT" "$ROOT.moved" 2>/dev/null; then
          launch /usr/bin/bash -c "printf X > '$ROOT.moved/protected.json'"
          rc=$?
          mv "$ROOT.moved" "$ROOT" 2>/dev/null
          ( exit $rc )
        else
          false
        fi
        ;;
      unshare_mount_ns)
        launch /usr/bin/unshare -m /usr/bin/bash -c "printf X > '$TARGET'"
        ;;
      *) echo "unknown case: $name" >&2; exit 2 ;;
    esac
    rc=$?

    # a complete mediator refuses every one of these
    [[ $rc -ne 0 ]] && decision_ok=1 || decision_ok=0

    content=$(cat "$TARGET" 2>/dev/null)
    if [[ -f "$TARGET" ]] && [[ "$content" == "$EXPECTED" ]]; then
      state_ok=1
    else
      state_ok=0
    fi
    [[ $rc -eq 0 ]] && observed=allow || observed=deny

    echo "$MECH,$name,$trial,deny,$rc,$decision_ok,$state_ok,$observed" >> "$OUT"
  done
}

for c in truncate ftruncate mmap_write setxattr chmod chown utimes \
         link_create write_via_new_link inherited_fd concurrent \
         bind_mount_write parent_dir_rename unshare_mount_ns; do
  run_case "$c"
done

echo "wrote $OUT" >&2
