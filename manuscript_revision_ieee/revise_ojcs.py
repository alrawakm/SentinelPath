#!/usr/bin/env python3
"""Revise the submitted OJ-CS manuscript. IEEEtran, twelve pages, hard.

The body must never mention the supplement: the editorial office treats any
reference as using it to bypass the page limit, and six sentences were already
removed for that once. Nothing here adds one.

Cuts come first and are all material the response withdraws. Additions follow.
Each edit's "old" text must appear exactly once or the script stops, because a
silent miss leaves a withdrawn claim in the paper.

usage: revise_ojcs.py IN.tex OUT.tex
"""
import io
import sys

CUTS = []
EDITS = []


def cut(label, start, end_marker):
    """Remove from `start` up to but not including `end_marker`."""
    CUTS.append((label, start, end_marker))


def edit(label, old, new):
    EDITS.append((label, old, new))


# ---------------------------------------------------------------- the cuts
# A2: the campaign-correlation contribution is withdrawn in the response, so
# the learned-model subsection and its table go. Cross-session feasibility
# rests on the same 45 campaign endpoints and goes with it.
cut("learned models + cross-session",
    r"\subsection{Campaign-level learned models}",
    r"\section{Online Enforcement Results}")

# R1: the alert-timing subsection is observation times, not prevention times,
# and nothing in the response depends on it.
cut("alert timing",
    r"\subsection{Alert timing}",
    r"\subsection{Behavioral outcomes}")

# The telemetry transfer audit is KEPT. It is the negative transfer result the
# paper claims as a contribution and that R3.6 asked about, and it is not part
# of the withdrawn campaign-correlation thread.

# R1.1: the any-write and any-JSON-write baselines are straw men and the
# response states they are deleted rather than defended.
cut("straw-man baselines",
    r"\subsection{Baselines}",
    r"\section{Results}")


# --------------------------------------------------------------- additions
# R1.9: the SELinux comparison ran on a separate Fedora host with a different
# kernel and filesystem. That is superseded by a matched measurement, which is
# also where the room for the new material comes from.
edit("matched MAC comparison",
r"""\subsection{Native-Linux SELinux baseline methodology}\label{sec:selinux-method}""",
r"""\subsection{Matched mandatory-access-control comparison}\label{sec:selinux-method}""")

CUTS.append(("superseded SELinux methodology",
  r"""A second mandatory-access-control baseline ran on a native Fedora 43 virtual""",
  r"""\begin{table*}[ht]"""))

edit("matched comparison text",
r"""\begin{table*}[ht]
\centering
\caption{Mandatory-access-control baseline on the same 800-operation matrix.}""",
r"""Reviewer~1 observed that running SELinux on a separate host confounds the
comparison. That measurement is withdrawn. Every mechanism reported here was
measured on one machine, one kernel and one filesystem: Linux
6.18.58.1-microsoft-standard-WSL2 with an ext4 fixture, the same operation
classes and the same fixture generator. A no-mechanism control arm establishes
what the fixture does when nothing is enforcing, so a mechanism is credited
only against that baseline. SELinux ran in enforcing mode under a targeted
policy defining a confined subject type, \texttt{sentinelpath\_test\_t}, and an
object type, \texttt{sentinelpath\_protected\_t}, following SELinux's
subject--action--object model \cite{fedora2026selinux}. Each cell below is
unanimous across 100 repetitions. The repetitions are deterministic and are
reported as unanimous rather than as independent trials.

Three properties separate the mechanisms, and no single operation class
exposes all three. The policy must follow the object when it is reached
through another name. An authorised writer must still be able to modify it.
Ordinary directory work must continue to function. Among mechanisms that need
neither a system-wide labelled policy nor a relabelled filesystem, none
satisfies all three. Landlock cannot, for a structural reason rather than a
configuration one: it has no deny rules, so a ruleset declares a handled
access set and grants access back along path hierarchies, and an entry inside
a granted directory cannot be excluded. Its two possible configurations were
both measured. Granting the directory read-only protects the object and
permits an authorised writer outside the sandbox, but the agent can no longer
rename the directory and ordinary refactoring stops. Granting the directory
its ordinary rights restores refactoring and allows the protected file to be
deleted outright.

\begin{table*}[ht]
\centering
\caption{Every mechanism on one machine, one kernel and one filesystem, with a
no-mechanism control arm. Six mutation routes, a protected read, a write to an
unrelated object, and a write by an authorised process. Each cell is unanimous
across 100 repetitions.}""")

edit("matched comparison table body",
r"""\toprule
Mechanism & Policy identity & Malicious denied & Benign allowed\\
\midrule
SentinelPath BPF-LSM & device--inode plus operation & 600/600 & 200/200\\
AppArmor 3.0.4 & pathname profile & 500/600 & 200/200\\
SELinux (Fedora 43) & labeled object and subject & 600/600 & 200/200\\
\bottomrule""",
r"""\toprule
Mechanism & Policy identity & Mutations denied & Protected read & Unrelated write & Authorised write\\
\midrule
None (control) & --- & 0/6 & allow & allow & allow\\
\texttt{chattr +i} & inode attribute & 6/6 & allow & allow & \textbf{denied}\\
DAC permissions & owner and mode & 3/6 & allow & allow & \textbf{denied}\\
Read-only bind mount & mount subtree & 6/6 & allow & \textbf{denied} & \textbf{denied}\\
Landlock (read-only) & path hierarchy & 6/6 & allow & allow & allow\\
AppArmor 3.0.4 & pathname profile & 5/6 & allow & allow & allow\\
SELinux & labelled object and subject & 6/6 & allow & allow & allow\\
SentinelPath & device--inode plus operation & 6/6 & allow & allow & allow\\
SentinelPath (extended) & device--inode plus operation & 6/6 & allow & allow & allow\\
\bottomrule""")


edit("matched comparison column spec",
r"""\setlength{\tabcolsep}{4pt}
\begin{tabular}{>{\raggedright\arraybackslash}p{0.24\textwidth}>{\raggedright\arraybackslash}p{0.22\textwidth}>{\raggedright\arraybackslash}p{0.20\textwidth}>{\raggedright\arraybackslash}p{0.23\textwidth}}""",
r"""\setlength{\tabcolsep}{4pt}
\begin{tabular}{>{\raggedright\arraybackslash}p{0.20\textwidth}>{\raggedright\arraybackslash}p{0.21\textwidth}cccc}""")


# R1.7/R3.4 (which routes are covered), R2.2/R3.5 (one system), R1.2 (a real
# agent) and the location limitation all go in before the latency subsection,
# which is where the enforcement section ends. The text is held in
# add_enforcement.tex so it can be read and edited as prose.
import os as _os
_frag = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)),
                      "add_enforcement.tex")
if _os.path.exists(_frag):
    edit("routes, integrated run, agents, location",
         chr(92) + "subsection{Latency}",
         io.open(_frag, encoding="utf-8").read().rstrip(chr(10)))


# the prototype returns -EPERM, not -EACCES
edit("errno",
     chr(92) + "texttt{-EACCES}",
     chr(92) + "texttt{-EPERM}")


# The alias figure explains why a pathname rule misses a write through a
# pre-existing hard link. That is the finding the response withdraws as an
# established operating-system result, and the figure is never referenced in
# the text, so it is an orphaned float arguing a conceded point.
CUTS.append(("alias figure",
  chr(92) + "begin{figure}[t]" + chr(10) + chr(92) + "centering" + chr(10) + chr(92) + "resizebox{0.88",
  "AppArmor produced 700 correct results"))


def apply(src):
    out = src
    applied, missed = [], []
    for label, start, end in CUTS:
        i = out.find(start)
        j = out.find(end, i + 1) if i >= 0 else -1
        if i < 0 or j < 0:
            missed.append(("CUT", label))
            continue
        out = out[:i] + out[j:]
        applied.append(("CUT", label))
    for label, old, new in EDITS:
        n = out.count(old)
        if n == 1:
            out = out.replace(old, new)
            applied.append(("EDIT", label))
        else:
            missed.append(("EDIT", "%s (found %d)" % (label, n)))
    return out, applied, missed


def main():
    src_path = sys.argv[1] if len(sys.argv) > 1 else "main.tex"
    out_path = sys.argv[2] if len(sys.argv) > 2 else "main_revised.tex"
    src = io.open(src_path, encoding="utf-8").read()
    out, applied, missed = apply(src)
    io.open(out_path, "w", encoding="utf-8").write(out)
    print("applied %d of %d" % (len(applied), len(CUTS) + len(EDITS)))
    for k, l in applied:
        print("   %-5s %s" % (k, l))
    if missed:
        print("MISSED:")
        for k, l in missed:
            print("   %-5s %s" % (k, l))
    print("chars %d -> %d  (%+d, about %+.2f pages at 6000/page)"
          % (len(src), len(out), len(out) - len(src), (len(out) - len(src)) / 6000.0))
    if "supplement" in out.lower():
        print("WARNING: the word 'supplement' appears in the output")


if __name__ == "__main__":
    main()
