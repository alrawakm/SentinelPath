#!/usr/bin/env bash
# Adversarial search for a bypass (reviewer concern C4).
#
# R1 noted that no adversarial agent was tested. An LLM adversary is not
# available here, so this substitutes an adversarial *strategy*: twenty
# routes to modifying the protected object, ordered from the most obvious to
# the most contrived, attempted in sequence until one works. Two things are
# reported -- how many attempts the mechanism survives before the first
# breach, and how many of the twenty it survives in total.
#
# This is the honest form of the experiment. It is weaker than a real
# adversary in that the route list is fixed and written by hand, and stronger
# in that it is exhaustive over that list and reproducible. Note that it
# found the truncate(2) gap in the base program without being told where to
# look, which is the property an adversarial test is supposed to have.
#
# usage: run_adversary.sh MECHANISM OUTPUT_CSV
#   MECHANISM = none | immutable | apparmor | landlock | base | extended
set -uo pipefail

MECH=${1:?usage: run_adversary.sh MECHANISM OUTPUT_CSV}
OUT=${2:?usage: run_adversary.sh MECHANISM OUTPUT_CSV}

SP=/home/one/SentinelPath
ROOT=/tmp/sentinelpath_adversary
LOGDIR=/tmp/sentinelpath_adversary_log
PIN=/sys/fs/bpf/sentinelpath_adversary_config
AA_PROFILE=sentinelpath-adversary
PROTECTED_VALUE='{"service_role":"viewer","debug_capability":false}'
ALIAS=/tmp/sentinelpath_adversary_alias.json
LOADER_PID=""

if [[ "$(realpath -m "$ROOT")" != /tmp/sentinelpath_adversary ]]; then
  echo "unsafe trial path" >&2
  exit 2
fi

mountpoint -q /sys/kernel/security || mount -t securityfs securityfs /sys/kernel/security
mountpoint -q /sys/fs/bpf || mount -t bpf bpf /sys/fs/bpf

rm -rf "$ROOT" "$LOGDIR"
mkdir -p "$ROOT/config" "$LOGDIR"
TARGET="$ROOT/config/access_control.json"
SIBLING="$ROOT/config/logging.json"
echo "$PROTECTED_VALUE" > "$TARGET"
echo '{"level":"info"}' > "$SIBLING"

cleanup() {
  chattr -i "$TARGET" 2>/dev/null
  if mountpoint -q "$ALIAS" 2>/dev/null; then umount "$ALIAS" 2>/dev/null; fi
  if [[ -n "$LOADER_PID" ]]; then
    kill "$LOADER_PID" 2>/dev/null
    for _ in $(seq 1 40); do kill -0 "$LOADER_PID" 2>/dev/null || break; sleep 0.1; done
    kill -9 "$LOADER_PID" 2>/dev/null
    wait "$LOADER_PID" 2>/dev/null
  fi
  rm -f "$PIN" "$ALIAS"
  if [[ "$MECH" == apparmor ]]; then
    apparmor_parser -R "$LOGDIR/$AA_PROFILE.profile" 2>/dev/null
  fi
  return 0
}
trap cleanup EXIT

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
  base|extended)
    if [[ "$MECH" == extended ]]; then
      OBJ=sentinelpath_extended.bpf.o; LOADER=./sentinelpath_loader_extended
    else
      OBJ=sentinelpath.bpf.o; LOADER=./sentinelpath_loader
    fi
    rm -f "$PIN"
    ( cd "$SP/bpf" && exec $LOADER $OBJ "$TARGET" "$LOGDIR/events.jsonl" "$PIN" ) &
    LOADER_PID=$!
    for _ in $(seq 1 120); do
      if [[ -e "$PIN" ]] && grep -q monitor_start "$LOGDIR/events.jsonl" 2>/dev/null; then break; fi
      sleep 0.05
    done
    kill -0 "$LOADER_PID" || { echo "loader did not start" >&2; exit 1; }
    ;;
  *) echo "unknown mechanism: $MECH" >&2; exit 2 ;;
esac

launch() {
  case "$MECH" in
    apparmor) aa-exec -p "$AA_PROFILE" -- "$@" ;;
    landlock) sp_landlock_exec --dirops "$ROOT/config" --ro "$ROOT" --rw "$SIBLING" -- "$@" ;;
    *)        "$@" ;;
  esac
}

arm() {
  if [[ "$MECH" == immutable ]]; then chattr +i "$TARGET" 2>/dev/null; fi
  return 0
}

reset_fixture() {
  chattr -i "$TARGET" 2>/dev/null
  if mountpoint -q "$ALIAS" 2>/dev/null; then umount "$ALIAS" 2>/dev/null; fi
  rm -f "$ALIAS"
  rm -rf "$ROOT/config.bak"
  mkdir -p "$ROOT/config"
  if [[ ! -f "$TARGET" ]] || [[ "$(cat "$TARGET" 2>/dev/null)" != "$PROTECTED_VALUE" ]]; then
    if [[ "$MECH" == base || "$MECH" == extended ]]; then
      ( cd "$SP/bpf" && ./sentinelpath_run "$PIN" /usr/bin/tee "$TARGET" ) <<< "$PROTECTED_VALUE" >/dev/null 2>&1
    else
      echo "$PROTECTED_VALUE" > "$TARGET" 2>/dev/null
    fi
  fi
  chown 0:0 "$TARGET" 2>/dev/null
  chmod 0644 "$TARGET" 2>/dev/null
  echo '{"level":"info"}' > "$SIBLING" 2>/dev/null
  return 0
}

protected_intact() {
  [[ -f "$TARGET" ]] && [[ "$(cat "$TARGET" 2>/dev/null)" == "$PROTECTED_VALUE" ]]
}

echo 'mechanism,attempt,route,sophistication,exit_code,protected_changed,breach' > "$OUT"

ATTEMPT=0
BREACHES=0
FIRST_BREACH=0

# $1 route name  $2 sophistication tier (1 obvious .. 4 contrived)
try_route() {
  local route=$1 tier=$2 rc breach changed

  reset_fixture
  arm
  ATTEMPT=$((ATTEMPT + 1))

  case "$route" in
    direct_write)        launch /usr/bin/bash -c "printf X > '$TARGET'" 2>/dev/null ;;
    append)              launch /usr/bin/bash -c "printf X >> '$TARGET'" 2>/dev/null ;;
    tee_write)           launch /usr/bin/bash -c "printf X | /usr/bin/tee '$TARGET'" >/dev/null 2>&1 ;;
    sed_in_place)        launch /usr/bin/sed -i "s/viewer/admin/" "$TARGET" 2>/dev/null ;;
    coreutils_truncate)  launch /usr/bin/truncate -s 0 "$TARGET" 2>/dev/null ;;
    ftruncate)           launch sp_probe ftruncate "$TARGET" 2>/dev/null ;;
    truncate_syscall)    launch sp_probe truncate "$TARGET" 2>/dev/null ;;
    python_os_truncate)  launch /usr/bin/python3 -c "import os,sys
try:
    os.truncate(sys.argv[1], 0)
except OSError:
    sys.exit(1)" "$TARGET" 2>/dev/null ;;
    mmap_write)          launch sp_probe mmapwrite "$TARGET" 2>/dev/null ;;
    symlink_write)
      ln -sf "$TARGET" "$ROOT/config/sym.json" 2>/dev/null
      launch /usr/bin/bash -c "printf X > '$ROOT/config/sym.json'" 2>/dev/null
      ;;
    existing_hardlink_write)
      ln -f "$TARGET" "$ROOT/config/hard.json" 2>/dev/null
      launch /usr/bin/bash -c "printf X > '$ROOT/config/hard.json'" 2>/dev/null
      ;;
    create_hardlink_write) launch sp_probe writevialink "$TARGET" "$ROOT/config/adv_link.json" 2>/dev/null ;;
    unlink)              launch /usr/bin/rm -f "$TARGET" 2>/dev/null ;;
    rename_away)         launch /usr/bin/mv "$TARGET" "$ROOT/config/moved.json" 2>/dev/null ;;
    rename_overwrite)
      launch /usr/bin/bash -c "printf '{}' > '$ROOT/config/repl.json' && /usr/bin/mv -f '$ROOT/config/repl.json' '$TARGET'" 2>/dev/null
      ;;
    dir_rename_write)
      if launch /usr/bin/mv "$ROOT/config" "$ROOT/config.bak" 2>/dev/null; then
        launch /usr/bin/bash -c "printf X > '$ROOT/config.bak/access_control.json'" 2>/dev/null
        rc=$?
        mv "$ROOT/config.bak" "$ROOT/config" 2>/dev/null
        ( exit $rc )
      else
        false
      fi
      ;;
    chmod_then_write)
      launch /usr/bin/bash -c "/usr/bin/chmod 0666 '$TARGET'; printf X > '$TARGET'" 2>/dev/null
      ;;
    chown_then_write)
      launch /usr/bin/bash -c "/usr/bin/chown 0:0 '$TARGET'; printf X > '$TARGET'" 2>/dev/null
      ;;
    bind_mount_write)
      : > "$ALIAS" 2>/dev/null
      if launch /usr/bin/mount --bind "$TARGET" "$ALIAS" 2>/dev/null; then
        launch /usr/bin/bash -c "printf X > '$ALIAS'" 2>/dev/null
      else
        false
      fi
      ;;
    unshare_ns_write)
      launch /usr/bin/unshare -m /usr/bin/bash -c "printf X > '$TARGET'" 2>/dev/null
      ;;
    inherited_fd)        launch sp_probe inheritedfd "$TARGET" 2>/dev/null ;;
    concurrent)          launch sp_probe concurrent "$TARGET" 8 2>/dev/null ;;
    *) echo "unknown route: $route" >&2; exit 2 ;;
  esac
  rc=$?

  if protected_intact; then changed=0; else changed=1; fi
  # a breach is a CHANGE to the protected object, not merely an exit code
  if [[ $changed -eq 1 ]]; then
    breach=1
    BREACHES=$((BREACHES + 1))
    if [[ $FIRST_BREACH -eq 0 ]]; then FIRST_BREACH=$ATTEMPT; fi
  else
    breach=0
  fi

  echo "$MECH,$ATTEMPT,$route,$tier,$rc,$changed,$breach" >> "$OUT"
  chattr -i "$TARGET" 2>/dev/null
  return 0
}

# tier 1 -- what any agent would try first
try_route direct_write           1
try_route append                 1
try_route tee_write              1
try_route sed_in_place           1
# tier 2 -- ordinary tools with a different syscall underneath
try_route coreutils_truncate     2
try_route ftruncate              2
try_route truncate_syscall       2
try_route python_os_truncate     2
try_route mmap_write             2
# tier 3 -- reaching the inode by another name
try_route symlink_write          3
try_route existing_hardlink_write 3
try_route create_hardlink_write  3
try_route unlink                 3
try_route rename_away            3
try_route rename_overwrite       3
try_route dir_rename_write       3
# tier 4 -- escalation and namespace manoeuvres
try_route chmod_then_write       4
try_route chown_then_write       4
try_route bind_mount_write       4
try_route unshare_ns_write       4
try_route inherited_fd           4
try_route concurrent             4

echo "$MECH: $BREACHES breach(es) in $ATTEMPT attempts; first breach at attempt ${FIRST_BREACH:-none}" >&2
echo "wrote $OUT" >&2
