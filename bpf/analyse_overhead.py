#!/usr/bin/env python3
"""Per-variant overhead summary with paired-ratio confidence intervals.

Reads one or more CSVs written by run_overhead.sh:
    variant,condition,trial,iterations,allowed,denied,total_ns,ns_per_operation

Paired ratios are used rather than a ratio of means, because each trial's
treatment and baseline were measured in the same run under the same load.
"""
import csv
import math
import random
import statistics
import sys
from collections import OrderedDict

BOOTSTRAP = 10000
SEED = 20261128

COMPARISONS = [
    ("monitored_unrelated_write", "baseline_write"),
    ("protected_read", "baseline_read"),
    ("protected_unauthorized_write", "baseline_write"),
    ("protected_authorized_write", "baseline_write"),
]


def percentile(values, probability):
    ordered = sorted(values)
    position = probability * (len(ordered) - 1)
    low = int(math.floor(position))
    high = int(math.ceil(position))
    if low == high:
        return ordered[low]
    weight = position - low
    return ordered[low] * (1 - weight) + ordered[high] * weight


def bootstrap_ci(values):
    rng = random.Random(SEED)
    n = len(values)
    estimates = [statistics.mean(rng.choice(values) for _ in range(n))
                 for _ in range(BOOTSTRAP)]
    return percentile(estimates, 0.025), percentile(estimates, 0.975)


def load(paths):
    data = OrderedDict()
    for path in paths:
        with open(path, newline="") as fh:
            for row in csv.DictReader(fh):
                data.setdefault(row["variant"], {}) \
                    .setdefault(row["condition"], []) \
                    .append(float(row["ns_per_operation"]))
    return data


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: analyse_overhead.py METRICS.csv [MORE.csv ...]")
    data = load(sys.argv[1:])

    for variant, groups in data.items():
        print("=" * 72)
        print("variant: %s" % variant)
        print("=" * 72)
        print("%-30s %8s %10s %10s %10s" %
              ("condition", "trials", "mean ns", "median", "sd"))
        for condition, values in groups.items():
            sd = statistics.stdev(values) if len(values) > 1 else 0.0
            print("%-30s %8d %10.1f %10.1f %10.1f" %
                  (condition, len(values), statistics.mean(values),
                   statistics.median(values), sd))

        print()
        print("%-46s %10s %22s" % ("paired overhead", "mean %", "95% CI"))
        for treatment, baseline in COMPARISONS:
            if treatment not in groups or baseline not in groups:
                continue
            t, b = groups[treatment], groups[baseline]
            n = min(len(t), len(b))
            ratios = [100.0 * (t[i] / b[i] - 1.0) for i in range(n)]
            low, high = bootstrap_ci(ratios)
            print("%-46s %+10.2f   [%+8.2f, %+8.2f]" %
                  ("%s vs %s" % (treatment, baseline),
                   statistics.mean(ratios), low, high))
        print()


if __name__ == "__main__":
    main()
