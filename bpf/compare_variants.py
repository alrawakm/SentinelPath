#!/usr/bin/env python3
"""Is the authorised-write overhead difference between variants real?

Each replicate is an independent run of the same measurement. A difference
between variants only means something if it is larger than the spread across
replicates of the same variant.
"""
import csv
import glob
import os
import statistics
import sys

COMPARISONS = [
    ("monitored_unrelated_write", "baseline_write"),
    ("protected_read", "baseline_read"),
    ("protected_unauthorized_write", "baseline_write"),
    ("protected_authorized_write", "baseline_write"),
]


def paired_overhead(path):
    groups = {}
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            groups.setdefault(row["condition"], []).append(
                float(row["ns_per_operation"]))
    out = {}
    for treatment, baseline in COMPARISONS:
        if treatment in groups and baseline in groups:
            t, b = groups[treatment], groups[baseline]
            n = min(len(t), len(b))
            out[treatment] = statistics.mean(
                100.0 * (t[i] / b[i] - 1.0) for i in range(n))
    out["_baseline_write_ns"] = statistics.mean(groups.get("baseline_write", [0]))
    return out


def main():
    base_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    variants = ["base", "nolog", "extended"]

    per_variant = {}
    for variant in variants:
        files = sorted(glob.glob(os.path.join(base_dir, variant + "_r*.csv")))
        per_variant[variant] = [paired_overhead(f) for f in files]

    print("Replicates per variant: " +
          ", ".join("%s=%d" % (v, len(per_variant[v])) for v in variants))
    print()
    print("baseline_write absolute ns per replicate (shows between-run drift):")
    for variant in variants:
        vals = [r["_baseline_write_ns"] for r in per_variant[variant]]
        print("  %-9s %s" % (variant,
              "  ".join("%.0f" % v for v in vals)))
    print()

    for treatment, _ in COMPARISONS:
        print("%s overhead %%, per replicate:" % treatment)
        summary = {}
        for variant in variants:
            vals = [r[treatment] for r in per_variant[variant] if treatment in r]
            if not vals:
                continue
            summary[variant] = vals
            spread = (max(vals) - min(vals)) if len(vals) > 1 else 0.0
            print("  %-9s %-28s mean %+7.2f  spread %5.2f" %
                  (variant, "  ".join("%+7.2f" % v for v in vals),
                   statistics.mean(vals), spread))
        if "base" in summary and "nolog" in summary:
            b, n = summary["base"], summary["nolog"]
            diff = statistics.mean(b) - statistics.mean(n)
            # Separation between the two sets of independent runs is what
            # matters, not the spread of some third variant.
            if min(b) > max(n):
                sep = "every base run above every nolog run"
            elif min(n) > max(b):
                sep = "every nolog run above every base run"
            else:
                sep = "ranges OVERLAP"
            # exact two-sided permutation test on the replicate means
            import itertools
            pooled = b + n
            k = len(b)
            observed = abs(diff)
            count = 0
            total = 0
            for combo in itertools.combinations(range(len(pooled)), k):
                left = [pooled[i] for i in combo]
                right = [pooled[i] for i in range(len(pooled)) if i not in combo]
                total += 1
                if abs(statistics.mean(left) - statistics.mean(right)) >= observed:
                    count += 1
            print("  base - nolog = %+.2f points (%s), permutation p = %.4f"
                  % (diff, sep, count / total))
        print()


if __name__ == "__main__":
    main()
