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


# 7.6 still contained the withdrawn separate-host framing: it credited the
# Fedora run as evidence "from outside WSL2" and noted it ran on Btrfs while
# the others ran on ext4. That is the confound Reviewer 1 objected to, and it
# contradicts the matched comparison in 7.3. It also cited the withdrawn
# detector count.
para("selinux boundary",
     "The boundary of this paper's claim is set by the hard-link trials.",
     "The protected pathname and \\texttt{hardlink.json} resolve to the same "
     "inode and carry the same label, so SELinux denied all 100 writes made "
     "through the second name. The prototype reached the same decision, with "
     "no advantage over the label-based policy. Device and inode binding is "
     "not a new enforcement method and does not outperform SELinux; what the "
     "comparison shows is a gap in a widely deployed pathname-based policy.")

para("selinux framing",
     "SELinux already gives strong kernel-level mediation once an administrator",
     "SELinux provides strong kernel-level mediation once an administrator "
     "assigns labels and writes the rules connecting subjects to objects, at "
     "the cost of a system-wide labelled policy. The prototype instead binds a "
     "protected-object policy to the identity of the agent session that "
     "triggered it and records which rule fired.")


# The limitations list still described the SELinux comparison as running on
# Fedora 43 with Btrfs and warned that the systems used different kernels and
# filesystems. That was true of the withdrawn measurement and is false of the
# matched one, so it now contradicts Section 7.3 and reintroduces the confound
# Reviewer 1 objected to.
para("limitations baseline configs",
     "The baseline comparisons are limited to their configurations.",
     "The baseline comparisons are limited to the configurations tested. The "
     "AppArmor comparison uses one pathname-based profile and identifies a "
     "hard-link difference for that profile and workload; it does not "
     "establish anything about other AppArmor policies. The SELinux "
     "comparison uses one custom type-enforcement policy. All mechanisms were "
     "measured on the same kernel and filesystem, so the comparison is of "
     "operation outcomes under one configuration each, not of the policy "
     "languages in general.")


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
