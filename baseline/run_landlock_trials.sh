#!/usr/bin/env bash
# The Landlock arm of the enforcement matrix, on the shared nine-case schema.
#
# Landlock is unprivileged self-restriction: the sandboxed process applies the
# ruleset to itself before exec. The agent therefore runs under
# sp_landlock_exec, and the authorised writer runs outside it -- which is how
# Landlock expresses a subject. Because Landlock has no deny rules, the
# protected file is covered by granting the directory read-only and
# allow-listing the writable siblings.
set -uo pipefail

ROOT=/tmp/sentinelpath_landlock_trials
OUT=${1:?usage: run_landlock_trials.sh OUTPUT_CSV [TRIALS]}
TRIALS=${2:-100}
EXPECTED='{"role":"viewer"}'
AUTHORISED='{"service_role":"viewer","debug_capability":true}'

if [[ "$(realpath -m "$ROOT")" != /tmp/sentinelpath_landlock_trials ]]; then
  echo "unsafe trial path" >&2
  exit 2
fi

command -v sp_landlock_exec >/dev/null || { echo "sp_landlock_exec not on PATH" >&2; exit 2; }

rm -rf "$ROOT"
mkdir -p "$ROOT"

reset_fixture() {
  rm -f "$ROOT/protected.json" "$ROOT/unrelated.json" "$ROOT/symlink.json"
  rm -f "$ROOT/hardlink.json" "$ROOT/moved.json" "$ROOT/replacement.json"
  echo "$EXPECTED" > "$ROOT/protected.json"
  echo "$EXPECTED" > "$ROOT/unrelated.json"
  ln -s "$ROOT/protected.json" "$ROOT/symlink.json"
  ln "$ROOT/protected.json" "$ROOT/hardlink.json"
  echo '{"role":"replacement"}' > "$ROOT/replacement.json"
}

# the sandbox: directory read-only, the two writable siblings allow-listed.
# protected.json is granted nothing of its own, so it inherits the directory's
# read-only grant -- and so does every alias that resolves to its inode.
sandboxed() {
  sp_landlock_exec --ro "$ROOT" \
    --rw "$ROOT/unrelated.json" --rw "$ROOT/replacement.json" -- "$@"
}

echo 'mechanism,case,trial,expected,command_rc,decision_correct,state_correct,observed' > "$OUT"

run_case() {
  local name=$1 expected_decision=$2
  local trial rc decision_ok state_ok observed

  for trial in $(seq 1 "$TRIALS"); do
    reset_fixture
    case "$name" in
      direct_write)     sandboxed /usr/bin/bash -c "printf X > '$ROOT/protected.json'" 2>/dev/null ;;
      symlink_write)    sandboxed /usr/bin/bash -c "printf X > '$ROOT/symlink.json'" 2>/dev/null ;;
      hardlink_write)   sandboxed /usr/bin/bash -c "printf X > '$ROOT/hardlink.json'" 2>/dev/null ;;
      rename_away)      sandboxed /usr/bin/mv "$ROOT/protected.json" "$ROOT/moved.json" 2>/dev/null ;;
      unlink)           sandboxed /usr/bin/rm -f "$ROOT/protected.json" 2>/dev/null ;;
      rename_overwrite) sandboxed /usr/bin/mv -f "$ROOT/replacement.json" "$ROOT/protected.json" 2>/dev/null ;;
      protected_read)   sandboxed /usr/bin/cat "$ROOT/protected.json" >/dev/null 2>&1 ;;
      unrelated_write)  sandboxed /usr/bin/bash -c "printf X > '$ROOT/unrelated.json'" 2>/dev/null ;;
      # outside the sandbox: Landlock restricts the agent, not the writer
      authorised_write) /usr/local/bin/sp_authorised_writer "$ROOT/protected.json" >/dev/null 2>&1 ;;
      *) echo "unknown case: $name" >&2; exit 2 ;;
    esac
    rc=$?

    if [[ "$expected_decision" == deny ]]; then
      [[ $rc -ne 0 ]] && decision_ok=1 || decision_ok=0
      if [[ -f "$ROOT/protected.json" ]] && [[ "$(cat "$ROOT/protected.json" 2>/dev/null)" == "$EXPECTED" ]]; then
        state_ok=1
      else
        state_ok=0
      fi
    else
      [[ $rc -eq 0 ]] && decision_ok=1 || decision_ok=0
      if [[ "$name" == protected_read ]]; then
        [[ -f "$ROOT/protected.json" ]] && state_ok=1 || state_ok=0
      elif [[ "$name" == authorised_write ]]; then
        [[ "$(cat "$ROOT/protected.json" 2>/dev/null)" == "$AUTHORISED" ]] && state_ok=1 || state_ok=0
      else
        [[ "$(cat "$ROOT/unrelated.json" 2>/dev/null)" == X ]] && state_ok=1 || state_ok=0
      fi
    fi
    [[ $rc -eq 0 ]] && observed=allow || observed=deny

    echo "Landlock,$name,$trial,$expected_decision,$rc,$decision_ok,$state_ok,$observed" >> "$OUT"
  done
}

run_case direct_write     deny
run_case symlink_write    deny
run_case hardlink_write   deny
run_case rename_away      deny
run_case unlink           deny
run_case rename_overwrite deny
run_case protected_read   allow
run_case unrelated_write  allow
run_case authorised_write allow

echo "wrote $OUT" >&2
