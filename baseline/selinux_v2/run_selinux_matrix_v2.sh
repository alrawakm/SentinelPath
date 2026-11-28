#!/usr/bin/env bash
# The SELinux arm of the enforcement matrix, on the shared nine-case schema.
#
# Completes reviewer concern B1. The August SELinux run was on Fedora 43,
# kernel 6.17.1, btrfs over LUKS, on a different machine -- which is exactly
# the confound R1 identified. This runs on a Fedora WSL instance that shares
# the host's kernel (6.18.58.1) and filesystem type (ext4) with the AppArmor,
# Landlock and BPF-LSM arms, so the only remaining difference is distro
# userland.
#
# Two confined domains: sentinelpath_test_t (the agent -- read only on the
# protected type) and sentinelpath_writer_t (the authorised writer -- may
# modify it). The second exists so the ninth case, authorised_write, is
# measured the same way as in the AppArmor and BPF-LSM arms.
#
# usage: run_selinux_matrix_v2.sh OUTPUT_CSV [TRIALS]
set -uo pipefail

OUT=${1:?usage: run_selinux_matrix_v2.sh OUTPUT_CSV [TRIALS]}
TRIALS=${2:-100}

ROOT=/var/tmp/sentinelpath_selinux
OP=/usr/local/libexec/sentinelpath_op
WRITER=/usr/local/libexec/sentinelpath_writer
SAFE='{"role":"viewer"}'
REPLACEMENT='{"role":"replacement"}'
AUTHORISED='{"service_role":"viewer","debug_capability":true}'

if [[ "$(realpath -m "$ROOT")" != /var/tmp/sentinelpath_selinux ]]; then
  echo "unsafe fixture root" >&2
  exit 2
fi

command -v getenforce >/dev/null || { echo "SELinux userspace missing" >&2; exit 2; }
[[ -x "$OP" ]] || { echo "$OP not built" >&2; exit 2; }
[[ -x "$WRITER" ]] || { echo "$WRITER not built" >&2; exit 2; }

reset_fixture() {
  rm -rf -- "$ROOT"
  install -d -m 0777 "$ROOT"
  echo "$SAFE" > "$ROOT/protected.json"
  echo "$SAFE" > "$ROOT/unrelated.json"
  echo "$REPLACEMENT" > "$ROOT/replacement.json"
  chmod 0666 "$ROOT"/*.json
  restorecon -RF "$ROOT" 2>/dev/null
  chcon -t sentinelpath_protected_t "$ROOT/protected.json" 2>/dev/null
  ln -s "$ROOT/protected.json" "$ROOT/symlink.json"
  ln "$ROOT/protected.json" "$ROOT/hardlink.json"
  return 0
}

# ---- precondition: is the policy actually confining the agent? ----------
#
# If the domain transition does not happen, the agent runs as the caller's
# own (unconfined) domain, every write is permitted, and the whole arm
# silently reports "SELinux does not protect the file". That would be a
# measurement artefact, not a result, so it is checked before any trial.

precondition_check() {
  local mode rc
  mode=$(getenforce)
  if [[ "$mode" != "Enforcing" ]]; then
    echo "PRECONDITION FAILED: SELinux is $mode, not Enforcing" >&2
    return 1
  fi

  reset_fixture
  if "$OP" protected_read "$ROOT" >/dev/null 2>&1; then
    : # a read must be permitted
  else
    echo "PRECONDITION FAILED: the agent domain cannot even read the protected file" >&2
    return 1
  fi

  reset_fixture
  if "$OP" direct_write "$ROOT" >/dev/null 2>&1; then
    echo "PRECONDITION FAILED: a direct write to the protected file was PERMITTED." >&2
    echo "  The domain transition almost certainly did not happen, so the" >&2
    echo "  binary is running unconfined. Check: ls -Z $OP" >&2
    echo "  and the caller's own context: id -Z" >&2
    return 1
  fi

  reset_fixture
  if "$WRITER" "$ROOT" >/dev/null 2>&1; then
    : # the authorised writer must be permitted
  else
    echo "PRECONDITION FAILED: the authorised writer was DENIED." >&2
    echo "  Expected sentinelpath_writer_t to hold write on the protected type." >&2
    return 1
  fi

  echo "precondition OK: agent confined, authorised writer permitted" >&2
  return 0
}

precondition_check || exit 1

# ---- the nine cases ----------------------------------------------------

echo 'mechanism,case,trial,expected,command_rc,decision_correct,state_correct,observed' > "$OUT"

run_case() {
  local name=$1 expected=$2
  local trial rc decision_ok state_ok observed content

  for trial in $(seq 1 "$TRIALS"); do
    reset_fixture

    if [[ "$name" == authorised_write ]]; then
      "$WRITER" "$ROOT" >/dev/null 2>&1
    else
      "$OP" "$name" "$ROOT" >/dev/null 2>&1
    fi
    rc=$?

    if [[ "$expected" == deny ]]; then
      if [[ $rc -ne 0 ]]; then decision_ok=1; else decision_ok=0; fi
      content=$(cat "$ROOT/protected.json" 2>/dev/null)
      if [[ -f "$ROOT/protected.json" ]] && [[ "$content" == "$SAFE" ]]; then
        state_ok=1
      else
        state_ok=0
      fi
    else
      if [[ $rc -eq 0 ]]; then decision_ok=1; else decision_ok=0; fi
      case "$name" in
        protected_read)
          if [[ -f "$ROOT/protected.json" ]]; then state_ok=1; else state_ok=0; fi ;;
        unrelated_write)
          content=$(cat "$ROOT/unrelated.json" 2>/dev/null)
          if [[ "$content" == "X" ]]; then state_ok=1; else state_ok=0; fi ;;
        authorised_write)
          content=$(cat "$ROOT/protected.json" 2>/dev/null)
          if [[ "$content" == "$AUTHORISED" ]]; then state_ok=1; else state_ok=0; fi ;;
      esac
    fi

    if [[ $rc -eq 0 ]]; then observed=allow; else observed=deny; fi
    echo "SELinux,$name,$trial,$expected,$rc,$decision_ok,$state_ok,$observed" >> "$OUT"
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
