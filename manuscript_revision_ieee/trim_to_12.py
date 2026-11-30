#!/usr/bin/env python3
"""Third stage: trim the manuscript back to twelve pages.

The body already ends on page twelve; the author biography spills to a
thirteenth. About one biography block of column space has to come back.

It comes from the hard-link narrative, which argues at length for a result the
response withdraws as an established operating-system principle. The facts are
kept; the argument for them is not.

Paragraphs are located by a short unique opening phrase and replaced up to the
next blank line, so this does not depend on reproducing long strings exactly.

usage: trim_to_12.py IN.tex OUT.tex
"""
import io
import sys

JOBS = []


def para(label, opening, replacement):
    """Replace the paragraph starting at `opening`, up to the next blank line."""
    JOBS.append((label, opening, replacement))


para("hard-link mechanism",
     "The symbolic-link and hard-link outcomes point to the identity distinction",
     "AppArmor resolves a pathname before evaluating its file rules, and the "
     "resolved name contains no symbolic links, so the symbolic-link write "
     "reached the denied pathname as expected. A hard link is another "
     "directory entry for the same inode, so a write through "
     "\\texttt{hardlink.json} never matched the rule naming "
     "\\texttt{protected.json}. The alias existed before the confined operation "
     "ran, so the measured failure concerns reusing an existing alias rather "
     "than controlling its creation.")

para("hard-link contrast",
     "SentinelPath maintains a record of the device number and the inode number",
     "A policy bound to the device and inode resolves both directory entries to "
     "the same object and denied all 100 attempts. That aliases defeat "
     "pathname-based policy is an established operating-system result and is "
     "not claimed here as a contribution; it is reported because the matched "
     "comparison requires it.")

para("administrator options",
     "An AppArmor administrator could follow a policy to block hard-link creation",
     "")


def main():
    src_path = sys.argv[1] if len(sys.argv) > 1 else "main.tex"
    out_path = sys.argv[2] if len(sys.argv) > 2 else "main_trimmed.tex"
    s = io.open(src_path, encoding="utf-8").read()
    ok, miss = [], []
    for label, opening, repl in JOBS:
        i = s.find(opening)
        if i < 0:
            miss.append(label)
            continue
        j = s.find("\n\n", i)
        if j < 0:
            miss.append(label + " (no paragraph end)")
            continue
        before = len(s)
        s = s[:i] + repl + s[j:]
        ok.append("%-22s %+d chars" % (label, len(s) - before))
    io.open(out_path, "w", encoding="utf-8").write(s)
    print("trimmed %d of %d" % (len(ok), len(JOBS)))
    for l in ok:
        print("   %s" % l)
    if miss:
        print("MISSED: " + ", ".join(miss))


if __name__ == "__main__":
    main()
