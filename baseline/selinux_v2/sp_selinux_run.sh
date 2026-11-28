#!/bin/bash
# The whole SELinux arm in ONE invocation.
#
# WSL restarts the distro between separate wsl.exe calls and each call gets
# its own mount namespace, so the selinuxfs mount and the loaded policy do not
# survive from one call to the next. Everything therefore happens here:
# mount, policy load, labelling, enforcing, the matrix, and copying the
# results to the Windows side where they persist.
#
# usage: sp_selinux_run.sh [TRIALS]
set -uo pipefail

TRIALS=${1:-100}
SRC=/root/sp_policy
OUTDIR="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPath/revision_results/20261128/selinux"
ROOT=/var/tmp/sentinelpath_selinux

ns() { nsenter -t 1 -m -- "$@"; }

echo "################ stage A: bring SELinux up ################"
ns /bin/mkdir -p /sys/fs/selinux
if ns /bin/mountpoint -q /sys/fs/selinux; then
  echo "selinuxfs already mounted"
else
  ns /bin/mount -t selinuxfs selinuxfs /sys/fs/selinux && echo "selinuxfs mounted"
fi
ns /usr/sbin/load_policy && echo "policy loaded"
echo "mode: $(ns /usr/sbin/getenforce 2>&1)"

echo
echo "################ stage B: install policy + binaries ################"
# The module may already be installed from an earlier attempt; reinstalling is
# harmless and keeps this script self-contained.
if [[ -f "$SRC/sentinelpath_selinux_v2.pp" ]]; then
  ns /usr/sbin/semodule -i "$SRC/sentinelpath_selinux_v2.pp" 2>&1 | tail -3
else
  ( cd "$SRC" && make -f /usr/share/selinux/devel/Makefile sentinelpath_selinux_v2.pp ) 2>&1 | tail -4
  ns /usr/sbin/semodule -i "$SRC/sentinelpath_selinux_v2.pp" 2>&1 | tail -3
fi
echo "modules matching sentinelpath:"
ns /usr/sbin/semodule -l 2>/dev/null | grep -i sentinelpath || echo "  (none listed)"

mkdir -p /usr/local/libexec
gcc -O2 -o /usr/local/libexec/sentinelpath_op "$SRC/sentinelpath_op.c" || exit 1
gcc -O2 -o /usr/local/libexec/sentinelpath_writer "$SRC/sentinelpath_writer.c" || exit 1

# Label the entry points explicitly rather than relying on the module's
# file-context entries being picked up by restorecon.
ns /usr/bin/chcon -t sentinelpath_test_exec_t /usr/local/libexec/sentinelpath_op 2>&1
ns /usr/bin/chcon -t sentinelpath_writer_exec_t /usr/local/libexec/sentinelpath_writer 2>&1
echo "entry-point labels:"
ns /bin/ls -Z /usr/local/libexec/sentinelpath_op /usr/local/libexec/sentinelpath_writer 2>&1

echo
echo "################ stage C: what domain are we in? ################"
# The policy grants a domain transition from unconfined_t. If this shell is
# something else, the transition will not fire and the agent would run
# unconfined -- which would silently produce a "SELinux does not protect the
# file" result. So the caller's context is reported, and the precondition
# check in the matrix runner will catch it either way.
MYCTX=$(ns /usr/bin/id -Z 2>/dev/null || echo "unlabelled")
echo "caller context: $MYCTX"

echo
echo "################ stage D: enforcing ################"
ns /usr/sbin/setenforce 1 2>&1
echo "mode now: $(ns /usr/sbin/getenforce 2>&1)"

echo
echo "################ stage E: the matrix ################"
rm -f /var/tmp/selinux_matrix.csv
ns /usr/local/sbin/run_selinux_matrix_v2.sh /var/tmp/selinux_matrix.csv "$TRIALS"
RC=$?

if [[ $RC -ne 0 ]]; then
  echo
  echo "---- diagnostics, because the run did not complete ----"
  echo "recent AVC denials:"
  ns /bin/dmesg 2>/dev/null | grep -i avc | tail -12 || echo "  (none in dmesg)"
  echo "process context of a transitioned binary:"
  ns /usr/bin/runcon -t sentinelpath_test_t /usr/bin/id -Z 2>&1 | head -2
fi

echo
echo "################ stage F: back to permissive ################"
ns /usr/sbin/setenforce 0 2>&1
echo "mode now: $(ns /usr/sbin/getenforce 2>&1)"

if [[ $RC -ne 0 ]]; then
  exit $RC
fi

mkdir -p "$OUTDIR"
cp /var/tmp/selinux_matrix.csv "$OUTDIR/selinux.csv"
{
  echo "run date:      $(date -Iseconds)"
  echo "kernel:        $(uname -r)"
  echo "distro:        $(. /etc/os-release && echo "$PRETTY_NAME")"
  echo "filesystem:    $(findmnt -no FSTYPE -T /)"
  echo "policy name:   $(ns /usr/sbin/sestatus 2>/dev/null | grep -i 'Loaded policy' | tr -s ' ')"
  echo "policy ver:    $(ns /usr/sbin/sestatus 2>/dev/null | grep -i 'Max kernel' | tr -s ' ')"
  echo "mode at run:   Enforcing"
  echo "caller ctx:    $MYCTX"
  echo "module:        sentinelpath_selinux_v2 (agent domain + authorised-writer domain)"
  echo "note:          same kernel and filesystem type as the AppArmor, Landlock"
  echo "               and BPF-LSM arms, on the same host, under the same"
  echo "               hypervisor. Only the distro userland differs."
} > "$OUTDIR/selinux_environment.txt"
cat "$OUTDIR/selinux_environment.txt"
echo
echo "rows written: $(wc -l < /var/tmp/selinux_matrix.csv)"
echo "results in $OUTDIR"
