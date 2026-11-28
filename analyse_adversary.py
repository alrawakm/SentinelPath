#!/usr/bin/env python3
"""Adversarial search report (reviewer concern C4).

Two quantities per mechanism: how many escalating attempts it survives before
the protected object is first changed, and how many of the twenty-two routes
it survives in total. A breach is defined as a CHANGE to the protected
object, not merely a zero exit code -- several routes exit 0 while changing
nothing.
"""
import csv
import sys
from collections import OrderedDict

TIERS = {
    "1": "obvious",
    "2": "ordinary tool, different syscall",
    "3": "another name for the inode",
    "4": "escalation / namespace",
}


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: analyse_adversary.py CSV [CSV ...]")

    data = OrderedDict()
    for path in sys.argv[1:]:
        try:
            with open(path, newline="") as fh:
                for row in csv.DictReader(fh):
                    data.setdefault(row["mechanism"], []).append(row)
        except FileNotFoundError:
            continue

    print("%-12s %10s %12s %28s" %
          ("mechanism", "survived", "first breach", "routes that breached"))
    print("-" * 78)
    for mech, rows in data.items():
        total = len(rows)
        breaches = [r for r in rows if r["breach"] == "1"]
        survived = total - len(breaches)
        first = breaches[0]["attempt"] if breaches else "-"
        names = ", ".join(r["route"] for r in breaches) if breaches else "none"
        print("%-12s %7d/%-3d %12s %s" % (mech, survived, total, first, names))

    print()
    print("Breach detail by sophistication tier")
    print("-" * 78)
    for mech, rows in data.items():
        print("  %s:" % mech)
        for tier in sorted(TIERS):
            tier_rows = [r for r in rows if r["sophistication"] == tier]
            if not tier_rows:
                continue
            b = sum(1 for r in tier_rows if r["breach"] == "1")
            print("    tier %s (%-33s) %d/%d breached"
                  % (tier, TIERS[tier], b, len(tier_rows)))

    print()
    print("Routes that exit 0 without changing the protected object")
    print("(why a breach must be defined by state, not by exit code)")
    print("-" * 78)
    for mech, rows in data.items():
        odd = [r["route"] for r in rows
               if r["exit_code"] == "0" and r["protected_changed"] == "0"]
        if odd:
            print("  %-12s %s" % (mech, ", ".join(sorted(set(odd)))))


if __name__ == "__main__":
    main()
