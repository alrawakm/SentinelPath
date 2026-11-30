#!/usr/bin/env python3
"""Fifth stage: clear withdrawn material from the Discussion, and add the two
related systems the response promises.

Three passages survived in the Discussion. One presents campaign context as a
contribution, which the response withdraws. One credits the native Fedora run
across 800 operation outcomes, which is the separate-host comparison Reviewer 1
objected to and which Section 7.3 supersedes. One argues from the learned-model
AUROC, which is withdrawn with the campaign analysis.

Reviewer 1 named Tetragon, KubeArmor and Falco as inode-aware BPF enforcement
that the paper must position against, and the response states that all of them
appear in the related work. KubeArmor did; Tetragon and Falco did not.

usage: fix_discussion.py IN.tex OUT.tex
"""
import io
import sys

B = chr(92)
NL = chr(10)


def para_from(src, opening):
    """Return (start, end) of the paragraph beginning at `opening`."""
    i = src.find(opening)
    if i < 0:
        return None
    j = src.find(NL + NL, i)
    return (i, j if j > 0 else len(src))


def main():
    src = io.open(sys.argv[1] if len(sys.argv) > 1 else "main.tex",
                  encoding="utf-8").read()
    out = sys.argv[2] if len(sys.argv) > 2 else "main_disc.tex"
    ok, miss = [], []

    jobs = [
        ("campaign contribution",
         B + "paragraph{What campaign context adds.}",
         ""),
        ("Fedora credit",
         "The native Fedora experiment shows that SELinux provides this protection as well.",
         "SELinux provides this protection as well, and the matched comparison in "
         "Section~" + B + "ref{sec:selinux-method} shows it satisfying every property the "
         "prototype does. The comparative claim is therefore limited to the gap seen "
         "with the tested AppArmor pathname profile. What this work adds is not a "
         "stronger enforcement primitive but the measured account of which deployable "
         "mechanisms can express the three properties at once."),
        ("learned-model AUROC",
         "Among the learned comparisons the filesystem-only campaign ablation reaches",
         "The learned comparisons are withdrawn and are not offered as evidence "
         "either way."),
    ]
    for label, opening, repl in jobs:
        span = para_from(src, opening)
        if not span:
            miss.append(label)
            continue
        i, j = span
        before = len(src)
        src = src[:i] + repl + src[j:]
        ok.append("%-24s %+d chars" % (label, len(src) - before))

    # R1 named Tetragon and Falco; neither appeared in the body
    # the line wraps in the source, so match on the tail of the sentence
    anchor = "access-control and audit decisions at LSM hooks"
    if anchor in src:
        add = (" Production systems built on these hooks bind policy to pathnames or "
               "to workload labels rather than to a file identity: Tetragon matches "
               "file arguments with string operators over paths "
               + B + "cite{cilium2026tetragon}, KubeArmor names objects with path and "
               "directory patterns and delegates enforcement to AppArmor, SELinux or "
               "BPF-LSM " + B + "cite{kubearmor2026policy}, and Falco observes and alerts "
               "rather than deciding before the operation completes "
               + B + "cite{falco2026detection}. None of them resolves a protected object to "
               "a device and inode pair.")
        i = src.index(anchor) + len(anchor)
        j = src.index(".", src.index("cite{", i)) + 1
        src = src[:j] + add + src[j:]
        ok.append("Tetragon and Falco positioned")
    else:
        miss.append("related-work anchor")

    io.open(out, "w", encoding="utf-8").write(src)
    print("applied %d" % len(ok))
    for l in ok:
        print("   %s" % l)
    if miss:
        print("MISSED: " + ", ".join(miss))


if __name__ == "__main__":
    main()
