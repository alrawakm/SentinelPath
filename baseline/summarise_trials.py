#!/usr/bin/env python3
"""Collapse a trials CSV into one row per (mechanism, case).

Reads the schema emitted by every runner in this directory and by
bpf/run_bpf_matrix.sh:

    mechanism,case,trial,expected,command_rc,decision_correct,state_correct,observed

Cases are printed in a preferred order where recognised, and otherwise in the
order they first appear, so the same tool serves the enforcement matrix and
the modification-path table.
"""
import csv
import sys
from collections import OrderedDict

PREFERRED = [
    # enforcement matrix
    "direct_write", "symlink_write", "hardlink_write", "rename_away",
    "unlink", "rename_overwrite", "protected_read", "unrelated_write",
    "authorised_write",
    # modification-path table
    "truncate", "ftruncate", "mmap_write", "setxattr", "chmod", "chown",
    "utimes", "link_create", "write_via_new_link", "inherited_fd",
    "concurrent", "bind_mount_write", "parent_dir_rename",
    "unshare_mount_ns",
]


def load(paths):
    agg = OrderedDict()
    for path in paths:
        with open(path, newline="") as fh:
            for row in csv.DictReader(fh):
                key = (row["mechanism"], row["case"])
                cell = agg.setdefault(key, {"n": 0, "dec": 0, "state": 0,
                                            "expected": row["expected"],
                                            "observed": set()})
                cell["n"] += 1
                cell["dec"] += int(row["decision_correct"])
                cell["state"] += int(row["state_correct"])
                cell["observed"].add(row["observed"])
    return agg


def ordered(values, preferred):
    known = [v for v in preferred if v in values]
    rest = [v for v in values if v not in preferred]
    return known + rest


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: summarise_trials.py TRIALS.csv [MORE.csv ...]")
    agg = load(sys.argv[1:])

    mechanisms = list(OrderedDict.fromkeys(m for m, _ in agg))
    cases = ordered(list(OrderedDict.fromkeys(c for _, c in agg)), PREFERRED)

    print("%-14s %-19s %-6s %-9s %-11s %s" %
          ("mechanism", "case", "expect", "observed", "decision", "state"))
    print("-" * 76)
    for mech in mechanisms:
        for case in cases:
            cell = agg.get((mech, case))
            if cell is None:
                continue
            print("%-14s %-19s %-6s %-9s %3d/%-7d %d/%d" %
                  (mech, case, cell["expected"],
                   "/".join(sorted(cell["observed"])),
                   cell["dec"], cell["n"], cell["state"], cell["n"]))
        print()

    print("Imperfect cells (decision or state not unanimous):")
    bad = [(m, c, v) for (m, c), v in agg.items()
           if v["dec"] != v["n"] or v["state"] != v["n"]]
    if not bad:
        print("  none")
    for mech, case, cell in bad:
        print("  %-14s %-19s decision %d/%d  state %d/%d  observed %s" %
              (mech, case, cell["dec"], cell["n"], cell["state"], cell["n"],
               "/".join(sorted(cell["observed"]))))


if __name__ == "__main__":
    main()
