#!/usr/bin/env python3
"""Session-workload wall-clock comparison, enforcement off versus on.

Reads CSVs from run_session_workload.sh:
    variant,repetition,phase,wall_ns

Reports each phase and the whole session, per variant, with the spread across
independent replicate runs -- the quantity that actually bounds the
uncertainty on this machine.
"""
import csv
import glob
import os
import statistics
import sys
from collections import OrderedDict

PHASES = ["create_tree", "recursive_grep", "rewrite_all", "compile",
          "git_commit"]


def load_run(path):
    """Return {phase: mean_ms} and the total session time per repetition."""
    by_phase = {}
    by_rep = {}
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            ns = float(row["wall_ns"])
            by_phase.setdefault(row["phase"], []).append(ns)
            by_rep.setdefault(row["repetition"], 0.0)
            by_rep[row["repetition"]] += ns
    means = {p: statistics.mean(v) / 1e6 for p, v in by_phase.items()}
    means["_session_total"] = statistics.mean(by_rep.values()) / 1e6
    return means


def main():
    base_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    variants = ["off", "base", "extended"]

    runs = OrderedDict()
    for variant in variants:
        files = sorted(glob.glob(os.path.join(base_dir, variant + "_r*.csv")))
        runs[variant] = [load_run(f) for f in files]
        if not files:
            del runs[variant]

    print("Independent replicate runs: " +
          ", ".join("%s=%d" % (v, len(r)) for v, r in runs.items()))
    print()

    rows = PHASES + ["_session_total"]
    header = "%-18s" % "phase"
    for variant in runs:
        header += "%22s" % variant
    print(header)
    print("-" * len(header))
    for phase in rows:
        line = "%-18s" % ("SESSION TOTAL" if phase == "_session_total" else phase)
        for variant, rs in runs.items():
            vals = [r[phase] for r in rs if phase in r]
            if not vals:
                line += "%22s" % "-"
                continue
            line += "%14.1f ms %6s" % (
                statistics.mean(vals),
                "+-%.0f" % ((max(vals) - min(vals)) / 2) if len(vals) > 1 else "")
        print(line)

    if "off" in runs:
        print()
        print("overhead on total session wall-clock, versus enforcement off:")
        off_vals = [r["_session_total"] for r in runs["off"]]
        off_mean = statistics.mean(off_vals)
        off_range = (min(off_vals), max(off_vals))
        for variant, rs in runs.items():
            if variant == "off":
                continue
            vals = [r["_session_total"] for r in rs]
            pct = 100.0 * (statistics.mean(vals) / off_mean - 1.0)
            lo = 100.0 * (min(vals) / off_range[1] - 1.0)
            hi = 100.0 * (max(vals) / off_range[0] - 1.0)
            print("  %-10s %+6.2f%%   (range of run-pairs %+.2f%% to %+.2f%%)"
                  % (variant, pct, lo, hi))


if __name__ == "__main__":
    main()
