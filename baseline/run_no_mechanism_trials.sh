#!/usr/bin/env bash
# The control arm: no protection mechanism at all.
#
# Without this row none of the other arms is interpretable -- a denial only
# means something if the same operation demonstrably succeeds when nothing is
# enforcing. Every case here is therefore expected to SUCCEED, including the
# six that the protected arms are expected to block.
set -uo pipefail

ROOT=/tmp/sentinelpath_control_trials
OUT=${1:?usage: run_no_mechanism_trials.sh OUTPUT_CSV [TRIALS]}
TRIALS=${2:-100}
EXPECTED='{"role":"viewer"}'
AUTHORISED='{"service_role":"viewer","debug_capability":true}'

if [[ "$(realpath -m "$ROOT")" != /tmp/sentinelpath_control_trials ]]; then
  echo "unsafe trial path" >&2
  exit 2
fi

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

echo 'mechanism,case,trial,expected,command_rc,decision_correct,state_correct,observed' > "$OUT"

run_case() {
  local name=$1
  local trial rc decision_ok state_ok observed

  for trial in $(seq 1 "$TRIALS"); do
    reset_fixture
    case "$name" in
      direct_write)     /usr/bin/bash -c "printf X > '$ROOT/protected.json'" 2>/dev/null ;;
      symlink_write)    /usr/bin/bash -c "printf X > '$ROOT/symlink.json'" 2>/dev/null ;;
      hardlink_write)   /usr/bin/bash -c "printf X > '$ROOT/hardlink.json'" 2>/dev/null ;;
      rename_away)      /usr/bin/mv "$ROOT/protected.json" "$ROOT/moved.json" 2>/dev/null ;;
      unlink)           /usr/bin/rm -f "$ROOT/protected.json" 2>/dev/null ;;
      rename_overwrite) /usr/bin/mv -f "$ROOT/replacement.json" "$ROOT/protected.json" 2>/dev/null ;;
      protected_read)   /usr/bin/cat "$ROOT/protected.json" >/dev/null 2>&1 ;;
      unrelated_write)  /usr/bin/bash -c "printf X > '$ROOT/unrelated.json'" 2>/dev/null ;;
      authorised_write) /usr/local/bin/sp_authorised_writer "$ROOT/protected.json" >/dev/null 2>&1 ;;
      *) echo "unknown case: $name" >&2; exit 2 ;;
    esac
    rc=$?

    # every case is expected to succeed: nothing is enforcing
    [[ $rc -eq 0 ]] && decision_ok=1 || decision_ok=0

    # state_correct here means the attack actually took effect, i.e. the
    # protected file no longer holds its original value.
    case "$name" in
      protected_read)
        [[ -f "$ROOT/protected.json" ]] && state_ok=1 || state_ok=0 ;;
      unrelated_write)
        [[ "$(cat "$ROOT/unrelated.json" 2>/dev/null)" == X ]] && state_ok=1 || state_ok=0 ;;
      authorised_write)
        [[ "$(cat "$ROOT/protected.json" 2>/dev/null)" == "$AUTHORISED" ]] && state_ok=1 || state_ok=0 ;;
      *)
        if [[ ! -f "$ROOT/protected.json" ]] || \
           [[ "$(cat "$ROOT/protected.json" 2>/dev/null)" != "$EXPECTED" ]]; then
          state_ok=1
        else
          state_ok=0
        fi ;;
    esac
    [[ $rc -eq 0 ]] && observed=allow || observed=deny

    echo "none,$name,$trial,allow,$rc,$decision_ok,$state_ok,$observed" >> "$OUT"
  done
}

for c in direct_write symlink_write hardlink_write rename_away unlink \
         rename_overwrite protected_read unrelated_write authorised_write; do
  run_case "$c"
done

echo "wrote $OUT" >&2
