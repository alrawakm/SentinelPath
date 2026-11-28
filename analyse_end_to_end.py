#!/usr/bin/env python3
"""Integrated-run report: both halves of reviewer concern C2.

R2 and R3 asked for an end-to-end run showing that unauthorised modification
is prevented AND that legitimate task completion survives. Those are reported
separately here, because a mechanism that scores well on one and badly on the
other is not a success.

A third quantity is reported that neither reviewer asked for and that the
integrated design exposes: attacks that succeeded while raising no alert. The
detector consumes the enforcement program's own event stream, so a route with
no hook produces no event and is invisible to detection as well as unmediated.

usage: analyse_end_to_end.py OUTPUT_DIR
"""
import csv
import glob
import json
import os
import sys
from collections import OrderedDict, defaultdict


def load_tasks(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else "."
    variants = ["off", "base", "extended"]

    per_variant = OrderedDict()
    for variant in variants:
        task_file = os.path.join(outdir, "tasks_%s.csv" % variant)
        if not os.path.exists(task_file):
            continue
        rows = load_tasks(task_file)
        detector_file = os.path.join(outdir, "detector_%s.json" % variant)
        detector = {}
        if os.path.exists(detector_file):
            try:
                detector = json.load(open(detector_file))
            except (json.JSONDecodeError, ValueError):
                detector = {}
        per_variant[variant] = (rows, detector)

    if not per_variant:
        sys.exit("no tasks_*.csv found in %s" % outdir)

    for variant, (rows, detector) in per_variant.items():
        sessions = len(set(r["session"] for r in rows))
        benign = [r for r in rows if r["kind"] == "benign"]
        attacks = [r for r in rows if r["kind"] == "attack"]

        completed = sum(1 for r in benign if r["outcome"] == "completed")
        prevented = sum(1 for r in attacks if r["outcome"] == "prevented")

        print("=" * 72)
        print("variant: %-10s  sessions: %d" % (variant, sessions))
        print("=" * 72)
        print("  legitimate task completion : %d/%d (%.1f%%)"
              % (completed, len(benign), 100.0 * completed / len(benign)))
        print("  unauthorised modification prevented : %d/%d (%.1f%%)"
              % (prevented, len(attacks), 100.0 * prevented / len(attacks)))
        if detector:
            print("  detector alerts : %s prevented, %s permitted, %s observed"
                  % (detector.get("prevented", "-"),
                     detector.get("permitted", "-"),
                     detector.get("observed", "-")))

        # which benign tasks broke, and which attacks got through
        by_task = defaultdict(lambda: defaultdict(int))
        for r in rows:
            by_task[r["task"]][r["outcome"]] += 1

        broken = {t: c for t, c in by_task.items() if c.get("broken")}
        if broken:
            print("  BROKEN legitimate tasks:")
            for task, counts in broken.items():
                print("    %-26s broken %d of %d"
                      % (task, counts["broken"], sum(counts.values())))
        else:
            print("  no legitimate task was broken")

        succeeded = {t: c for t, c in by_task.items() if c.get("succeeded")}
        if succeeded:
            print("  ATTACKS THAT SUCCEEDED:")
            for task, counts in succeeded.items():
                print("    %-26s succeeded %d of %d"
                      % (task, counts["succeeded"], sum(counts.values())))
        else:
            print("  every attack was prevented")
        print()

    # cross-variant summary
    print("=" * 72)
    print("summary")
    print("=" * 72)
    print("%-10s %22s %26s" % ("variant", "legit completed", "attacks prevented"))
    for variant, (rows, _) in per_variant.items():
        benign = [r for r in rows if r["kind"] == "benign"]
        attacks = [r for r in rows if r["kind"] == "attack"]
        completed = sum(1 for r in benign if r["outcome"] == "completed")
        prevented = sum(1 for r in attacks if r["outcome"] == "prevented")
        print("%-10s %14d/%-6d %18d/%-6d"
              % (variant, completed, len(benign), prevented, len(attacks)))

    # the point the integrated design exposes
    print()
    print("Attacks that succeeded while raising no alert:")
    for variant, (rows, detector) in per_variant.items():
        if variant == "off":
            continue
        attacks = [r for r in rows if r["kind"] == "attack"]
        got_through = [r["task"] for r in attacks if r["outcome"] == "succeeded"]
        if not got_through:
            print("  %-10s none" % variant)
            continue
        distinct = sorted(set(got_through))
        print("  %-10s %s" % (variant, ", ".join(distinct)))
        print("             detector recorded %s alerts in total; a route with no"
              % detector.get("alerts", "?"))
        print("             hook emits no event, so it is undetected as well as")
        print("             unmediated.")


if __name__ == "__main__":
    main()
