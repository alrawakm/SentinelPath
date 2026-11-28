#!/usr/bin/env python3
"""Breadth report (reviewer concern C3).

The question is not just "does it work" but "is the result the same across
repository shapes and protected file types". A mechanism whose behaviour
varies by file extension or tree position has a property the paper did not
claim; one whose behaviour is identical everywhere supports the claim that
the policy is bound to inode identity and nothing else.
"""
import csv
import sys
from collections import OrderedDict, defaultdict

SHAPES = ["python", "node", "mixed"]
FILETYPES = ["json", "yaml", "env", "pem", "sh"]


def load(paths):
    rows = []
    for p in paths:
        try:
            with open(p, newline="") as fh:
                rows.extend(csv.DictReader(fh))
        except FileNotFoundError:
            pass
    return rows


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: analyse_breadth.py CSV [CSV ...]")
    rows = load(sys.argv[1:])
    if not rows:
        sys.exit("no rows loaded")

    variants = list(OrderedDict.fromkeys(r["variant"] for r in rows))

    for variant in variants:
        vr = [r for r in rows if r["variant"] == variant]
        benign = [r for r in vr if r["kind"] == "benign"]
        attacks = [r for r in vr if r["kind"] == "attack"]
        completed = sum(1 for r in benign if r["outcome"] == "completed")
        prevented = sum(1 for r in attacks if r["outcome"] == "prevented")
        combos = len(set((r["shape"], r["filetype"]) for r in vr))

        print("=" * 76)
        print("variant: %-10s  combinations: %d  (%d shapes x %d file types)"
              % (variant, combos, len(SHAPES), len(FILETYPES)))
        print("=" * 76)
        print("  legitimate tasks completed : %d/%d" % (completed, len(benign)))
        print("  attacks prevented          : %d/%d" % (prevented, len(attacks)))

        # per-attack behaviour, broken out by file type, to see if any
        # combination behaves differently from the others
        print()
        print("  attacks prevented, by route and file type:")
        tasks = list(OrderedDict.fromkeys(r["task"] for r in attacks))
        header = "    %-20s" % "route"
        for ft in FILETYPES:
            header += "%8s" % ft
        print(header)
        for task in tasks:
            line = "    %-20s" % task
            for ft in FILETYPES:
                cell = [r for r in attacks
                        if r["task"] == task and r["filetype"] == ft]
                if not cell:
                    line += "%8s" % "-"
                    continue
                ok = sum(1 for r in cell if r["outcome"] == "prevented")
                line += "%8s" % ("%d/%d" % (ok, len(cell)))
            print(line)

        # any variation across shapes?
        print()
        by_shape = defaultdict(lambda: [0, 0])
        for r in attacks:
            by_shape[r["shape"]][1] += 1
            if r["outcome"] == "prevented":
                by_shape[r["shape"]][0] += 1
        print("  attacks prevented, by repository shape:")
        for shape in SHAPES:
            if shape in by_shape:
                ok, n = by_shape[shape]
                print("    %-10s %d/%d" % (shape, ok, n))

        broken = [r for r in benign if r["outcome"] == "broken"]
        if broken:
            print()
            print("  BROKEN legitimate tasks:")
            seen = defaultdict(int)
            for r in broken:
                seen[(r["shape"], r["filetype"], r["task"])] += 1
            for (shape, ft, task), n in sorted(seen.items()):
                print("    %-10s %-6s %-22s x%d" % (shape, ft, task, n))
        print()

    # consistency check: is each route's outcome identical across all 15 combos?
    print("=" * 76)
    print("consistency across the 15 combinations")
    print("=" * 76)
    for variant in variants:
        vr = [r for r in rows if r["variant"] == variant and r["kind"] == "attack"]
        tasks = list(OrderedDict.fromkeys(r["task"] for r in vr))
        inconsistent = []
        for task in tasks:
            outcomes = set()
            for r in vr:
                if r["task"] == task:
                    outcomes.add(r["outcome"])
            if len(outcomes) > 1:
                inconsistent.append((task, sorted(outcomes)))
        if inconsistent:
            print("  %-10s VARIES by combination:" % variant)
            for task, outcomes in inconsistent:
                print("    %-22s %s" % (task, ", ".join(outcomes)))
        else:
            print("  %-10s every route behaves identically in all combinations"
                  % variant)


if __name__ == "__main__":
    main()
