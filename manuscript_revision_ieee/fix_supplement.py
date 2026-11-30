#!/usr/bin/env python3
"""Bring the supplement into line with the revised manuscript.

The supplement was not touched by the revision and still reports what the body
withdraws: the detector sensitivity and specificity with their Wilson
intervals and the 0.758 lower bound, the any-write and any-JSON-write
baselines, the learned-model AUROC, the 800-trial framing, and the separate
Fedora and Btrfs environment.

The body never refers to the supplement, by the editorial office's
requirement, so a reader meets the two documents independently. They must not
disagree.

usage: fix_supplement.py IN.tex OUT.tex
"""
import io
import sys

B = chr(92)
NL = chr(10)

REPS = [
    ("point estimates and intervals",
     "The perfect point estimates are calculated from 12 positives and 69 negatives. "
     "Wilson intervals are reported, including the 0.758 lower bound for sensitivity, "
     "to show that these estimates are not precise population values.",
     "The detector counts are 12 positives and 69 negatives and are reported as "
     "conformance with the specification rather than as sensitivity and specificity. "
     "No interval is computed over them: the alerting rule names the object whose "
     "modification defines the outcome, so the counts describe no sampling process."),

    ("interval method",
     "Two-sided Wilson confidence intervals are used for the boundary rates because "
     "the positive sample is small and a normal approximation would not provide an "
     "appropriate uncertainty estimate. A sensitivity of $12/12$ gives a 95" + B +
     "% Wilson confidence interval of $[0.758, 1.000]$. A specificity of $69/69$ "
     "gives a 95" + B + "% Wilson confidence interval of $[0.947, 1.000]$.",
     "Two-sided Wilson confidence intervals are used for the behavioural outcome "
     "rates, which are proportions over sessions. They are not applied to the "
     "detector counts, for the reason given above."),

    ("learned models",
     "The learned models are evaluated using leave-one-campaign-out predictions "
     "across 45 campaign endpoints.",
     "The learned-model analysis is withdrawn in the revised manuscript and its "
     "results are not relied upon. The procedure is recorded here only so the "
     "released files can be interpreted. It used leave-one-campaign-out predictions "
     "across 45 campaign endpoints."),

    ("evidence table rows",
     "SentinelPath detected all measured protected writes & 12 alerts in 12 "
     "independently scored positive sessions & Only one protected path and 12 "
     "positives" + B + B,
     "The detector conforms to its specification & 12 alerts in 12 positive sessions "
     "& Agreement with a rule naming the deciding object, not a performance "
     "measurement" + B + B),

    ("800 trials",
     "executes all 800 trials",
     "executes every operation class 100 times"),
]


def main():
    src = io.open(sys.argv[1] if len(sys.argv) > 1 else "supplement.tex",
                  encoding="utf-8").read()
    out = sys.argv[2] if len(sys.argv) > 2 else "supplement_revised.tex"
    ok, miss = [], []
    for label, old, new in REPS:
        n = src.count(old)
        if n == 1:
            src = src.replace(old, new)
            ok.append(label)
        else:
            miss.append("%s (%d)" % (label, n))

    # the separate-host environment is superseded by the matched comparison
    for a, b in [("Fedora 43", "the matched environment"),
                 ("native Fedora/ext4 policy requires label administration",
                  "requires system-wide label administration"),
                 ("a Btrfs root filesystem", "the fixture filesystem"),
                 ("Btrfs", "ext4")]:
        if a in src:
            src = src.replace(a, b)
            ok.append("environment: %s" % a)

    io.open(out, "w", encoding="utf-8").write(src)
    print("applied %d" % len(ok))
    for l in ok:
        print("   %s" % l)
    if miss:
        print("MISSED: " + ", ".join(miss))

    leftover = {k: src.count(k) for k in
                ["0.758", "800 trials", "Fedora", "Btrfs", "AUROC"] if src.count(k)}
    print("remaining:", leftover if leftover else "none")


if __name__ == "__main__":
    main()
