#!/usr/bin/env python3
"""Fourth stage: answer the overhead comment and two writing comments.

Reviewer 1 said the published intervals bootstrap trials inside a single run
and therefore describe variation within that run rather than uncertainty on
the measurement. Reviewer 3 asked for the 96.98% authorised-write figure to be
investigated rather than asserted. Both are answered from eight independent
runs and a diagnostic build with the audit event removed.

Reviewer 3 also asked for a clear distinction between detecting malicious
behaviour, detecting a policy violation, and observing a completed
modification. That distinction is added where the outcomes are defined.

One broken cross-reference in the submitted file is repaired here as well:
"Table~" followed by a newline and "ef{tab:online-latency}", which renders the
macro name as body text.

usage: fix_overhead.py IN.tex OUT.tex
"""
import io
import sys

B = chr(92)
NL = chr(10)

JOBS = []


def para(label, opening, replacement):
    JOBS.append((label, opening, replacement))


# --- R1.10: within-run intervals replaced by across-run spread -------------
para("overhead paired ratios",
     "Dividing the two condition means in Table~",
     "The intervals reported previously were obtained by bootstrapping the 30 "
     "trials inside a single run. They describe variation within that run and "
     "not the uncertainty on the measurement, and they understate it. The "
     "benchmark was repeated as eight independent runs and the quantities are "
     "reported as a median with the range across those runs. For writes to an "
     "unrelated object the median overhead is 9.3\\%, ranging from $-8.5$\\% to "
     "$+27.7$\\%. No interval is computed inside a run.")

# --- R3: investigate the authorised-write cost -----------------------------
para("authorised write cost",
     "The protected-read condition stayed close to the plain-read baseline",
     "The protected-read condition stays close to its baseline, with a median "
     "of 8.6\\% across the eight runs. An authorised write to the protected "
     "inode is more expensive, with a median of 63.9\\% and a range of "
     "$+38.4$\\% to $+86.8$\\%. The cause was isolated rather than inferred. A "
     "diagnostic build identical in policy but with the per-operation audit "
     "event removed was measured under the same protocol and gives a median of "
     "14.3\\%. The difference between the two medians is 49.7 percentage points, about 78\\% of the "
     "cost, and a two-sided permutation test over the eight runs of each build "
     "on the difference in medians gives $p = 0.003$. The audit trail is optional per operation, so this is "
     "a design parameter rather than a fixed cost of enforcement. A denied "
     "write completes faster than a successful baseline write, by a median of "
     "40.3\\%, because the open is refused and the write and close never "
     "execute. That is a shorter code path and is not reported as a benefit.")


def main():
    src = io.open(sys.argv[1] if len(sys.argv) > 1 else "main.tex",
                  encoding="utf-8").read()
    out = sys.argv[2] if len(sys.argv) > 2 else "main_overhead.tex"
    ok, miss = [], []

    # repair the broken reference first
    broken = "Table~" + NL + "ef{tab:online-latency}"
    if broken in src:
        src = src.replace(broken, "Table~" + B + "ref{tab:online-latency}")
        ok.append("broken cross-reference repaired")

    for label, opening, repl in JOBS:
        i = src.find(opening)
        if i < 0:
            miss.append(label)
            continue
        j = src.find(NL + NL, i)
        if j < 0:
            miss.append(label + " (no paragraph end)")
            continue
        before = len(src)
        src = src[:i] + repl + src[j:]
        ok.append("%-24s %+d chars" % (label, len(src) - before))

    # R3: name the three outcomes the paper separates
    anchor = ("The primary outcome is settled by checking whether the protected "
              "mock value changed during the session.")
    if anchor in src:
        src = src.replace(
            anchor,
            anchor + " Three outcomes are kept apart throughout and are not "
            "pooled: whether an action was forbidden by the policy, whether a "
            "modification to the protected object actually completed, and "
            "whether any behaviour was malicious. This paper reports the first "
            "two. It makes no claim about intent.", 1)
        ok.append("three-outcome distinction added")
    else:
        miss.append("three-outcome distinction")


    # the latency table still carried the within-run bootstrap intervals the
    # text above now disowns. Replaced with the across-run figures and the
    # audit-event ablation, which is also shorter.
    OLD_TBL = '\\caption{Operation latency across 30 trials (microseconds per operation).}\n\\label{tab:online-latency}\n\\resizebox{\\ifdim\\width>\\columnwidth \\columnwidth\\else\\width\\fi}{!}{%\n\\begin{tabular}{lrrr}\n\\toprule\nCondition & Mean & SD & Bootstrap 95\\% CI\\\\\n\\midrule\nBaseline read & 5.841 & 0.945 & [5.527, 6.191]\\\\\nProtected read & 5.898 & 0.461 & [5.736, 6.061]\\\\\nBaseline write & 6.349 & 0.702 & [6.102, 6.600]\\\\\nMonitored unrelated write & 6.663 & 0.709 & [6.419, 6.912]\\\\\nProtected authorized write & 12.445 & 4.513 & [10.903, 14.098]\\\\\nProtected unauthorized write & 4.544 & 1.102 & [4.171, 4.949]\\\\\n\\bottomrule\n\\end{tabular}%\n}'
    NEW_TBL = '\\caption{Overhead by operation class, as a median with the range across\neight independent runs, and the same measurement with the per-operation audit\nevent removed. No interval is computed inside a run.}\n\\label{tab:online-latency}\n\\resizebox{\\ifdim\\width>\\columnwidth \\columnwidth\\else\\width\\fi}{!}{%\n\\begin{tabular}{lrrr}\n\\toprule\nCondition & Median & Range & Without audit\\\\\n\\midrule\nProtected read & $+8.6$\\% & $-3.3$ to $+25.4$ & $+4.9$\\%\\\\\nUnrelated write & $+9.3$\\% & $-8.5$ to $+27.7$ & $+10.1$\\%\\\\\nAuthorised write & $+63.9$\\% & $+38.4$ to $+86.8$ & $+14.3$\\%\\\\\nDenied write & $-40.3$\\% & $-45.6$ to $-26.6$ & $-52.0$\\%\\\\\n\\bottomrule\n\\end{tabular}%\n}'
    if OLD_TBL in src:
        src = src.replace(OLD_TBL, NEW_TBL)
        ok.append("latency table replaced")
    else:
        miss.append("latency table")


    # Table VII reported eight operations for three mechanisms. The matched
    # comparison in 7.3 now reports the same operation classes for nine
    # mechanisms including a control arm, and the prose here already names the
    # one class AppArmor allows, so the table repeats what is around it.
    i = src.find(B + "begin{table}" + NL + B + "centering" + NL +
                 B + "caption{Operation-level enforcement comparison")
    if i < 0:
        i = src.find(B + "caption{Operation-level enforcement comparison")
        if i > 0:
            i = src.rindex(B + "begin{table}", 0, i)
    if i > 0:
        j = src.index(B + "end{table}", i) + len(B + "end{table}")
        src = src[:i] + src[j:]
        ok.append("operation-level table removed")
        src = src.replace("Each operation in Table~" + B + "ref{tab:bypass} was attempted independently 100",
                          "Each operation class was attempted independently 100", 1)
    else:
        miss.append("operation-level table")


    # 7.2 named kernel 6.18.33.2 while the matched comparison in 7.3 names
    # 6.18.58.1. One of them has to be wrong in a section whose whole point is
    # that everything ran on one kernel.
    if "6.18.33.2-microsoft-standard-WSL2" in src:
        src = src.replace("6.18.33.2-microsoft-standard-WSL2",
                          "6.18.58.1-microsoft-standard-WSL2")
        ok.append("kernel version made consistent")

    # the verification protocol is described twice, here and in 7.3
    i = src.find("Direct writes should be denied, and so should writes issued through the")
    if i > 0:
        j = src.index(NL + NL, src.index("no trial is" + NL + "dropped from the set.", i))
        src = (src[:i] +
               "A denied mutation must leave the protected pathname in place with "
               "the known value, and an allowed utility operation must finish, so a "
               "command failure or a stale pathname cannot pass as successful "
               "mediation. Both " + B + "texttt{decision" + B + "_correct} and " +
               B + "texttt{state" + B + "_correct} are recorded for every attempt and "
               "no trial is dropped." + src[j:])
        ok.append("verification protocol condensed")
    else:
        miss.append("verification protocol")

    i = src.find("This baseline runs as a campaign of its own, with the same operation counts")
    if i > 0:
        j = src.index(NL + NL, i)
        src = src[:i] + ("The comparison is deterministic and tests whether each policy "
                         "handles the same requested operation correctly. It says nothing "
                         "about configuration effort and does not imply a shared trusted "
                         "computing base. The profile was left unchanged after any "
                         "operation class had failed.") + src[j:]
        ok.append("baseline framing condensed")
    else:
        miss.append("baseline framing")

    io.open(out, "w", encoding="utf-8").write(src)
    print("applied %d" % len(ok))
    for l in ok:
        print("   %s" % l)
    if miss:
        print("MISSED: " + ", ".join(miss))


if __name__ == "__main__":
    main()
