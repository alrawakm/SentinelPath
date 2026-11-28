#!/bin/bash
# Stage 2: build and install the policy module and the two confined binaries,
# switch to enforcing, and run the nine-case matrix.
#
# Everything that touches SELinux state goes through PID 1's mount namespace,
# because each wsl.exe invocation gets its own and the selinuxfs mount would
# otherwise be invisible.
set -uo pipefail

SRC=/root/sp_policy
OUTDIR=/mnt/c/Users/User/Claude/Publication\ 2026/09_SentinelPath/revision_results/20261128/selinux
TRIALS=${1:-100}

ns() { nsenter -t 1 -m -- "$@"; }

echo "== state before =="
ns /usr/sbin/sestatus 2>&1 | head -6
echo "caller context: $(id -Z 2>/dev/null || echo unknown)"

echo "== building the policy module =="
cd "$SRC" || exit 1
make -f /usr/share/selinux/devel/Makefile sentinelpath_selinux_v2.pp 2>&1 | tail -8
if [[ ! -f sentinelpath_selinux_v2.pp ]]; then
  echo "BUILD FAILED: no .pp produced" >&2
  exit 1
fi

echo "== installing the module =="
ns /usr/sbin/semodule -i "$SRC/sentinelpath_selinux_v2.pp" 2>&1 | tail -5
ns /usr/sbin/semodule -l 2>/dev/null | grep -i sentinelpath || echo "(module not listed)"

echo "== building the confined binaries =="
mkdir -p /usr/local/libexec
gcc -O2 -o /usr/local/libexec/sentinelpath_op "$SRC/sentinelpath_op.c" || exit 1
gcc -O2 -o /usr/local/libexec/sentinelpath_writer "$SRC/sentinelpath_writer.c" || exit 1
echo "built:"
ls -l /usr/local/libexec/sentinelpath_op /usr/local/libexec/sentinelpath_writer

echo "== labelling the binaries =="
ns /usr/sbin/restorecon -Fv /usr/local/libexec/sentinelpath_op \
                            /usr/local/libexec/sentinelpath_writer 2>&1
ns /bin/ls -Z /usr/local/libexec/sentinelpath_op /usr/local/libexec/sentinelpath_writer 2>&1

echo "== switching to enforcing =="
ns /usr/sbin/setenforce 1 2>&1
echo "mode now: $(ns /usr/sbin/getenforce 2>&1)"

echo "== running the nine-case matrix =="
mkdir -p "$OUTDIR"
ns /usr/local/sbin/run_selinux_matrix_v2.sh /var/tmp/selinux_matrix.csv "$TRIALS"
RC=$?

echo "== returning to permissive =="
ns /usr/sbin/setenforce 0 2>&1
echo "mode now: $(ns /usr/sbin/getenforce 2>&1)"

if [[ $RC -ne 0 ]]; then
  echo "matrix run failed (exit $RC)" >&2
  exit $RC
fi

cp /var/tmp/selinux_matrix.csv "$OUTDIR/selinux.csv" 2>/dev/null
{
  echo "run date:      $(date -Iseconds)"
  echo "kernel:        $(uname -r)"
  echo "distro:        $(. /etc/os-release && echo "$PRETTY_NAME")"
  echo "filesystem:    $(findmnt -no FSTYPE -T /)"
  echo "selinux:       $(ns /usr/sbin/sestatus 2>/dev/null | head -1)"
  echo "policy:        $(ns /usr/sbin/sestatus 2>/dev/null | grep -i 'Loaded policy')"
  echo "policy ver:    $(ns /usr/sbin/sestatus 2>/dev/null | grep -i 'Max kernel')"
  echo "mode at run:   Enforcing"
  echo "module:        sentinelpath_selinux_v2 (agent + authorised-writer domains)"
  echo "note:          same kernel and filesystem type as the AppArmor,"
  echo "               Landlock and BPF-LSM arms; WSL instance on the same host"
} > "$OUTDIR/selinux_environment.txt"
cat "$OUTDIR/selinux_environment.txt"
echo "results in $OUTDIR"
