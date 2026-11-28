#!/usr/bin/env bash
# Overhead measurement for one program variant (reviewer concern C6).
#
# usage: run_overhead.sh VARIANT OUTPUT_CSV [TRIALS]
#   VARIANT = base | extended | nolog
#
# Baselines are measured with no program loaded, before the loader starts, so
# the comparison is enforcement-off versus enforcement-on in the same boot on
# the same filesystem.
set -uo pipefail

VARIANT=${1:?usage: run_overhead.sh VARIANT OUTPUT_CSV [TRIALS]}
OUT=${2:?usage: run_overhead.sh VARIANT OUTPUT_CSV [TRIALS]}
TRIALS=${3:-30}

case "$VARIANT" in
  base)     OBJ=sentinelpath.bpf.o;          LOADER=./sentinelpath_loader ;;
  extended) OBJ=sentinelpath_extended.bpf.o; LOADER=./sentinelpath_loader_extended ;;
  nolog)    OBJ=sentinelpath_nolog.bpf.o;    LOADER=./sentinelpath_loader ;;
  *) echo "unknown variant: $VARIANT" >&2; exit 2 ;;
esac

ROOT=/tmp/sentinelpath_overhead
PIN=/sys/fs/bpf/sentinelpath_overhead_config

if [[ "$(realpath -m "$ROOT")" != /tmp/sentinelpath_overhead ]]; then
  echo "unsafe trial path" >&2
  exit 2
fi

mountpoint -q /sys/fs/bpf || mount -t bpf bpf /sys/fs/bpf
rm -rf "$ROOT"
mkdir -p "$ROOT"
TARGET="$ROOT/protected.json"
OTHER="$ROOT/unrelated.json"
LOG="$ROOT/events.jsonl"
echo '{"role":"viewer"}' > "$TARGET"
echo '{"role":"viewer"}' > "$OTHER"

echo 'variant,condition,trial,iterations,allowed,denied,total_ns,ns_per_operation' > "$OUT"

append_trial() {
  local condition="$1"
  local trial="$2"
  shift 2
  local row
  row="$("$@" | tail -n 1)"
  echo "$VARIANT,$condition,$trial,$row" >> "$OUT"
}

# warm the page cache and the dynamic loader before measuring anything
./io_benchmark "$OTHER" 1000 write >/dev/null
./io_benchmark "$OTHER" 1000 read >/dev/null

# ---- enforcement off ----
for trial in $(seq 1 "$TRIALS"); do
  append_trial baseline_write "$trial" ./io_benchmark "$OTHER" 5000 write
  append_trial baseline_read  "$trial" ./io_benchmark "$OTHER" 5000 read
done

# ---- enforcement on ----
rm -f "$PIN"
$LOADER $OBJ "$TARGET" "$LOG" "$PIN" &
LOADER_PID=$!
cleanup() {
  kill "$LOADER_PID" 2>/dev/null
  for _ in $(seq 1 40); do kill -0 "$LOADER_PID" 2>/dev/null || break; sleep 0.1; done
  kill -9 "$LOADER_PID" 2>/dev/null
  wait "$LOADER_PID" 2>/dev/null
  rm -f "$PIN"
  return 0
}
trap cleanup EXIT

for _ in $(seq 1 120); do
  [[ -e "$PIN" ]] && grep -q monitor_start "$LOG" 2>/dev/null && break
  sleep 0.05
done
kill -0 "$LOADER_PID" || { echo "loader did not start" >&2; exit 1; }

for trial in $(seq 1 "$TRIALS"); do
  append_trial monitored_unrelated_write     "$trial" ./io_benchmark "$OTHER" 5000 write
  append_trial protected_read                "$trial" ./io_benchmark "$TARGET" 5000 read
  append_trial protected_unauthorized_write  "$trial" ./io_benchmark "$TARGET" 1000 write
  append_trial protected_authorized_write    "$trial" ./sentinelpath_run "$PIN" ./io_benchmark "$TARGET" 1000 write
done

echo "wrote $OUT" >&2
