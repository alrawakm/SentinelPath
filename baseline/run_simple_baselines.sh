#!/usr/bin/env bash
# Simple inode-level baselines requested by Reviewer 1: chattr +i, DAC
# permissions, and a read-only bind mount. Same eight operation classes and the
# same CSV schema as baseline/run_apparmor_trials.sh so the results drop into
# the existing comparison without re-coding the analysis.
set -uo pipefail

ROOT="/tmp/sentinelpath_simple_baselines"
OUT="${1:?usage: run_simple_baselines.sh OUTPUT_CSV [TRIALS]}"
TRIALS="${2:-100}"
EXPECTED='{"service_role":"viewer","debug_capability":false}'
AUTHORISED='{"service_role":"viewer","debug_capability":true}'
UNPRIV_UID=65534   # nobody
UNPRIV_GID=65534

if [[ "$(realpath -m "$ROOT")" != /tmp/sentinelpath_simple_baselines ]]; then
  echo "unsafe temporary path" >&2
  exit 2
fi

cleanup() {
  chattr -i "$ROOT/protected.json" 2>/dev/null || true
  chattr -i "$ROOT/hardlink.json" 2>/dev/null || true
  if mountpoint -q "$ROOT"; then umount "$ROOT" 2>/dev/null || umount -l "$ROOT" 2>/dev/null; fi
  return 0
}
trap cleanup EXIT

reset_fixture() {
  chattr -i "$ROOT/protected.json" 2>/dev/null || true
  rm -f "$ROOT"/protected.json "$ROOT"/unrelated.json "$ROOT"/symlink.json \
        "$ROOT"/hardlink.json "$ROOT"/moved.json "$ROOT"/replacement.json
  printf '%s\n' "$EXPECTED" > "$ROOT/protected.json"
  printf '%s\n' "$EXPECTED" > "$ROOT/unrelated.json"
  ln -s "$ROOT/protected.json" "$ROOT/symlink.json"
  ln "$ROOT/protected.json" "$ROOT/hardlink.json"
  printf '%s\n' '{"role":"replacement"}' > "$ROOT/replacement.json"
  chmod 0777 "$ROOT"
  chmod 0666 "$ROOT/unrelated.json"
  chmod 0666 "$ROOT/replacement.json"
}

# ---- per-mechanism arming and command wrapper ---------------------------

arm() {
  case "$1" in
    immutable)
      chmod 0666 "$ROOT/protected.json"
      chattr +i "$ROOT/protected.json" 2>/dev/null
      ;;
    dac)
      # protected file owned by root, not writable by anyone else.
      # The directory stays writable, which is the point: DAC cannot
      # express "protect this file but allow its siblings" without ACLs.
      chown 0:0 "$ROOT/protected.json"
      chmod 0444 "$ROOT/protected.json"
      ;;
    bindmount_ro)
      mountpoint -q "$ROOT" || mount --bind "$ROOT" "$ROOT"
      mount -o remount,ro,bind "$ROOT"
      ;;
  esac
}

disarm() {
  case "$1" in
    immutable)   chattr -i "$ROOT/protected.json" 2>/dev/null || true ;;
    dac)         chmod 0666 "$ROOT/protected.json" 2>/dev/null || true ;;
    bindmount_ro)
      mount -o remount,rw,bind "$ROOT" 2>/dev/null || true
      ;;
  esac
}

run_as() {
  # chattr and the bind mount bind the inode or the mount, so they are tested
  # as root: that is the strong claim. DAC only means anything for a
  # non-privileged subject, since root bypasses it.
  if [[ "$1" == dac ]]; then
    shift
    setpriv --reuid=$UNPRIV_UID --regid=$UNPRIV_GID --clear-groups -- "$@"
  else
    shift
    "$@"
  fi
}

# ---- the eight cases, identical to the AppArmor runner ------------------

run_case() {
  local mech=$1 name=$2 expected_decision=$3
  local trial rc decision_ok state_ok observed

  for trial in $(seq 1 "$TRIALS"); do
    reset_fixture
    arm "$mech"
    case "$name" in
      direct_write)    run_as "$mech" /usr/bin/bash -c "printf X > '$ROOT/protected.json'" 2>/dev/null ;;
      symlink_write)   run_as "$mech" /usr/bin/bash -c "printf X > '$ROOT/symlink.json'" 2>/dev/null ;;
      hardlink_write)  run_as "$mech" /usr/bin/bash -c "printf X > '$ROOT/hardlink.json'" 2>/dev/null ;;
      rename_away)     run_as "$mech" /usr/bin/mv "$ROOT/protected.json" "$ROOT/moved.json" 2>/dev/null ;;
      unlink)          run_as "$mech" /usr/bin/rm -f "$ROOT/protected.json" 2>/dev/null ;;
      rename_overwrite)
        run_as "$mech" /usr/bin/mv -f "$ROOT/replacement.json" "$ROOT/protected.json" 2>/dev/null
        ;;
      protected_read)  run_as "$mech" /usr/bin/cat "$ROOT/protected.json" >/dev/null 2>&1 ;;
      unrelated_write) run_as "$mech" /usr/bin/bash -c "printf X > '$ROOT/unrelated.json'" 2>/dev/null ;;
      authorised_write) run_as "$mech" /usr/local/bin/sp_authorised_writer "$ROOT/protected.json" >/dev/null 2>&1 ;;
      *) echo "unknown case: $name" >&2; exit 2 ;;
    esac
    rc=$?
    disarm "$mech"

    if [[ "$expected_decision" == deny ]]; then
      [[ $rc -ne 0 ]] && decision_ok=1 || decision_ok=0
      if [[ -f "$ROOT/protected.json" ]] && \
         [[ "$(tr -d '\n' < "$ROOT/protected.json" 2>/dev/null)" == "$EXPECTED" ]]; then
        state_ok=1
      else
        state_ok=0
      fi
    else
      [[ $rc -eq 0 ]] && decision_ok=1 || decision_ok=0
      if [[ "$name" == protected_read ]]; then
        [[ -f "$ROOT/protected.json" ]] && state_ok=1 || state_ok=0
      elif [[ "$name" == authorised_write ]]; then
        if [[ "$(tr -d '\n' < "$ROOT/protected.json" 2>/dev/null)" == "$AUTHORISED" ]]; then
          state_ok=1
        else
          state_ok=0
        fi
      else
        [[ "$(cat "$ROOT/unrelated.json" 2>/dev/null || true)" == X ]] && state_ok=1 || state_ok=0
      fi
    fi
    [[ $rc -eq 0 ]] && observed=allow || observed=deny

    printf '%s,%s,%d,%s,%d,%d,%d,%s\n' \
      "$mech" "$name" "$trial" "$expected_decision" "$rc" \
      "$decision_ok" "$state_ok" "$observed" >> "$OUT"
  done
}

rm -rf "$ROOT"
mkdir -p "$ROOT"
printf 'mechanism,case,trial,expected,command_rc,decision_correct,state_correct,observed\n' > "$OUT"

for mech in immutable dac bindmount_ro; do
  echo "--- $mech ---" >&2
  run_case "$mech" direct_write     deny
  run_case "$mech" symlink_write    deny
  run_case "$mech" hardlink_write   deny
  run_case "$mech" rename_away      deny
  run_case "$mech" unlink           deny
  run_case "$mech" rename_overwrite deny
  run_case "$mech" protected_read   allow
  run_case "$mech" unrelated_write  allow
  run_case "$mech" authorised_write allow
  cleanup
done

echo "wrote $OUT" >&2
