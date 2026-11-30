#!/usr/bin/env python3
"""Run the whole revision from the submitted manuscript and verify it.

One entry point so the result is reproducible and the stages cannot drift:

    revise_ojcs.py        cuts the withdrawn material, adds the matched
                          comparison and the new enforcement subsections
    demote_detection.py   removes the detector performance claims
    trim_to_12.py         trims the superseded narrative back
    (here)                swaps in the new abstract and conclusion and
                          applies the remaining one-line corrections

Everything is checked afterwards: page count, LaTeX errors, any surviving
withdrawn claim, any reference to the supplement, and stray literal tabs.

usage: build_all.py            (run inside the working directory)
"""
import io
import os
import subprocess
import sys

B = chr(92)
TAB = chr(9)


def run(*args):
    subprocess.run(list(args), capture_output=True)


def stage(script, src, dst):
    r = subprocess.run([sys.executable, script, src, dst],
                       capture_output=True, text=True)
    if not os.path.exists(dst):
        sys.exit("stage failed: %s\n%s" % (script, r.stdout + r.stderr))
    if "MISSED" in r.stdout:
        print("   %s reported a miss:" % script)
        print("   " + r.stdout.strip().replace("\n", "\n   "))
    return dst


def main():
    print("building from the submitted manuscript")
    stage("revise_ojcs.py", "main.tex", "s1.tex")
    stage("demote_detection.py", "s1.tex", "s2.tex")
    stage("trim_to_12.py", "s2.tex", "s3.tex")
    stage("fix_overhead.py", "s3.tex", "s4.tex")
    stage("fix_discussion.py", "s4.tex", "s5.tex")

    s = io.open("s5.tex", encoding="utf-8").read()

    # abstract
    new_abs = io.open("new_abstract.tex", encoding="utf-8").read().rstrip("\n")
    a = s.index(B + "begin{abstract}")
    b = s.index(B + "end{abstract}")
    s = s[:a] + B + "begin{abstract}\n" + new_abs + "\n" + s[b:]

    # conclusion
    nc = io.open("new_conclusion.tex", encoding="utf-8").read().rstrip("\n")
    a = s.index(B + "section{Conclusion}")
    b = s.index(B + "section*{Declarations}")
    s = s[:a] + B + "section{Conclusion}" + B + "label{sec:conclusion}\n\n" + nc + "\n\n" + s[b:]

    # contributions: the introduction still claimed the withdrawn result and
    # listed the detector, the straw-man comparisons and the 800 trials as
    # contributions, while mentioning none of the new ones. It is the first
    # thing a reviewer reads after the abstract.
    nc = io.open("new_contributions.tex", encoding="utf-8").read().rstrip(chr(10))
    a = s.index("The contribution is a measured gap in a deployed control.")
    b = s.index("The claim is limited to detecting protected write events", a)
    s = s[:a] + nc + chr(10) + chr(10) + s[b:]

    # remaining one-line corrections
    fixes = [
        ("Two-sided 95" + B + "% Wilson confidence intervals are given on every rate reported here.",
         "Two-sided 95" + B + "% Wilson confidence intervals are given on the behavioural outcome "
         "rates, which are proportions over sessions. They are not applied to the detector counts, "
         "because the alerting rule names the object whose modification defines the outcome and "
         "those counts describe no sampling process."),
        ("The AppArmor profile handles 700 of 800 outcomes correctly, including every symbolic-link case and both rename directions.",
         "The AppArmor profile returns the expected decision in seven of the eight operation "
         "classes, including every symbolic-link case and both rename directions."),
        ("Across the 12 positive observations the lower bound of the 95" + B + "% Wilson interval is 0.758. "
         "Classifying the observed corpus perfectly does not carry over to perfect performance in a wider population.",
         "The detector's agreement with its specification is not a performance measurement and no "
         "interval is computed over it, because the alerting rule names the object whose "
         "modification defines the outcome."),
        (B + "subsection{Primary detector result}", B + "subsection{Detector conformance}"),
    ]
    for old, new in fixes:
        if s.count(old) == 1:
            s = s.replace(old, new)
        else:
            print("   correction not applied (%d matches): %s" % (s.count(old), old[:60]))

    io.open("main_final.tex", "w", encoding="utf-8").write(s)

    # ---- build -----------------------------------------------------------
    io.open("r.tex", "w", encoding="utf-8").write(s)
    if os.path.exists("main.bbl"):
        io.open("r.bbl", "w", encoding="utf-8").write(
            io.open("main.bbl", encoding="utf-8").read())
    for _ in range(3):
        run("pdflatex", "-interaction=nonstopmode", "r.tex")

    log = io.open("r.log", encoding="utf-8", errors="replace").read()
    import re
    pages = re.findall(r"Output written on .*?\((\d+) pages", log)
    pages = pages[-1] if pages else "?"
    errs = len(re.findall(r"(?m)^!", log))
    und = len(re.findall(r"(?i)undefined (control sequence|reference|citation)", log))
    ovf = len(re.findall(r"(?i)overfull", log))

    withdrawn = ["0.758", "42--69", "AUROC 0.444", "800 trials", "any-write",
                 "Generic JSON", "0.391", "EACCES", "700 of 800", "Fedora 43",
                 "Btrfs", "6.17.1"]
    found = {w: s.count(w) for w in withdrawn if s.count(w)}

    print()
    print("pages            : %s %s" % (pages, "OK" if pages == "12" else "<-- OVER"))
    print("errors           : %d" % errs)
    print("undefined        : %d" % und)
    print("overfull         : %d" % ovf)
    print("supplement refs  : %d" % s.lower().count("supplement"))
    print("literal tabs     : %d" % s.count(TAB))
    print("withdrawn claims : %s" % (found if found else "none"))


if __name__ == "__main__":
    main()
