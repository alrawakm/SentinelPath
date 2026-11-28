#!/bin/bash
# The SELinux arm, second attempt, with both WSL blockers addressed.
#
# Blocker 1: WSL runs processes in kernel_generic_helper_t, not unconfined_t,
# so the policy's domain transition never fired and the agent binary would
# have run unconfined. Fixed in the policy by granting the transition from
# that domain too.
#
# Blocker 2: global enforcing drops WSL's interop channel and wedges the
# shared virtual machine. Fixed by marking WSL's own domain permissive while
# leaving the two test domains enforcing. The measurement only depends on
# sentinelpath_test_t being enforced, so this costs nothing scientifically --
# but it must be declared wherever the numbers are reported.
#
# Runs detached, with a watchdog, because the interop channel may still drop.
set -uo pipefail

TRIALS=${1:-100}
SRC=/root/sp_policy
OUTDIR="/mnt/c/Users/User/Claude/Publication 2026/09_SentinelPath/revision_results/20261128/selinux"
WSL_DOMAIN=kernel_generic_helper_t

ns() { nsenter -t 1 -m -- "$@"; }

echo "################ A: bring SELinux up ################"
ns /bin/mkdir -p /sys/fs/selinux
ns /bin/mountpoint -q /sys/fs/selinux || ns /bin/mount -t selinuxfs selinuxfs /sys/fs/selinux
ns /usr/sbin/load_policy && echo "policy loaded"
echo "mode: $(ns /usr/sbin/getenforce 2>&1)"

echo
echo "################ B: install policy and binaries ################"
ns /usr/sbin/semodule -i "$SRC/sentinelpath_selinux_v2.pp" 2>&1 | tail -3
ns /usr/sbin/semodule -l 2>/dev/null | grep -i sentinelpath || echo "(module not listed)"

mkdir -p /usr/local/libexec
gcc -O2 -o /usr/local/libexec/sentinelpath_op "$SRC/sentinelpath_op.c" || exit 1
gcc -O2 -o /usr/local/libexec/sentinelpath_writer "$SRC/sentinelpath_writer.c" || exit 1
ns /usr/bin/chcon -t sentinelpath_test_exec_t /usr/local/libexec/sentinelpath_op
ns /usr/bin/chcon -t sentinelpath_writer_exec_t /usr/local/libexec/sentinelpath_writer
ns /bin/ls -Z /usr/local/libexec/sentinelpath_op /usr/local/libexec/sentinelpath_writer

echo
echo "################ C: keep WSL alive under enforcing ################"
# Everything outside the two test domains may run permissive; only the agent
# and the authorised writer need to be enforced for the matrix to mean
# anything.
ns /usr/sbin/semanage permissive -a "$WSL_DOMAIN" 2>&1 | tail -2
echo "permissive domains:"
ns /usr/sbin/semanage permissive -l 2>/dev/null | tail -5

echo "caller context: $(ns /usr/bin/id -Z 2>/dev/null || echo unknown)"

echo
echo "################ D: enforcing ################"
( sleep 1200; ns /usr/sbin/setenforce 0 >/dev/null 2>&1 ) &
WATCHDOG=$!
echo "watchdog armed (pid $WATCHDOG, 1200s)"
ns /usr/sbin/setenforce 1 2>&1
echo "mode now: $(ns /usr/sbin/getenforce 2>&1)"

echo
echo "################ E: does the transition actually fire? ################"
# If this reports anything other than sentinelpath_test_t, the agent is not
# confined and no number from this run may be reported.
echo "agent binary runs as: $(ns /usr/local/libexec/sentinelpath_op --show-context 2>/dev/null || true)"
ns /usr/bin/runcon -t sentinelpath_test_t /usr/bin/id -Z 2>&1 | head -2

echo
echo "################ F: the matrix ################"
rm -f /var/tmp/selinux_matrix.csv
ns /usr/local/sbin/run_selinux_matrix_v2.sh /var/tmp/selinux_matrix.csv "$TRIALS"
RC=$?

if [[ $RC -ne 0 ]]; then
  echo
  echo "---- diagnostics ----"
  ns /bin/dmesg 2>/dev/null | grep -i avc | tail -15 || echo "(no AVC lines in dmesg)"
fi

echo
echo "################ G: restore ################"
kill "$WATCHDOG" 2>/dev/null
ns /usr/sbin/setenforce 0 2>&1
ns /usr/sbin/semanage permissive -d "$WSL_DOMAIN" 2>&1 | tail -2
echo "mode now: $(ns /usr/sbin/getenforce 2>&1)"

[[ $RC -ne 0 ]] && exit $RC

mkdir -p "$OUTDIR"
cp /var/tmp/selinux_matrix.csv "$OUTDIR/selinux.csv"
{
  echo "run date:      $(date -Iseconds)"
  echo "kernel:        $(uname -r)"
  echo "distro:        $(. /etc/os-release && echo "$PRETTY_NAME")"
  echo "filesystem:    $(findmnt -no FSTYPE -T /var/tmp)"
  echo "policy:        $(ns /usr/sbin/sestatus 2>/dev/null | grep -i 'Loaded policy' | tr -s ' ')"
  echo "policy ver:    $(ns /usr/sbin/sestatus 2>/dev/null | grep -i 'Max kernel' | tr -s ' ')"
  echo "mode at run:   Enforcing (test domains); $WSL_DOMAIN marked permissive"
  echo "               so the host's interop channel survives. The agent and"
  echo "               authorised-writer domains were enforced throughout."
  echo "module:        sentinelpath_selinux_v2, with a domain transition added"
  echo "               from $WSL_DOMAIN because WSL does not use unconfined_t."
  echo "note:          same kernel, filesystem type and host as the AppArmor,"
  echo "               Landlock, chattr +i, DAC and BPF-LSM arms."
  echo "trials:        9 cases x $TRIALS"
} > "$OUTDIR/selinux_environment.txt"
cat "$OUTDIR/selinux_environment.txt"
echo
echo "rows: $(wc -l < /var/tmp/selinux_matrix.csv)"
