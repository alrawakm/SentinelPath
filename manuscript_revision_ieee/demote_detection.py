#!/usr/bin/env python3
"""Second stage: demote the detection result and remove the withdrawn claims.

Reviewers 1 and 3 both state that the detector result holds by construction:
the rule names the object whose modification defines the outcome. The response
accepts that without reservation and withdraws the sensitivity and specificity
figures, their intervals, and the any-write and any-JSON-write baselines.

Those claims are still in the manuscript in five places. Removing them is what
the response promises, and it is also where the remaining page comes from.

usage: demote_detection.py IN.tex OUT.tex
"""
import io
import sys

E = []


def rep(label, old, new):
    E.append((label, old, new))


# --- the detector result itself -------------------------------------------
rep("detector result",
    "Table~\\ref{tab:detectors} shows the findings from the comparison of the three detectors. SentinelPath correctly classified every measured session. There are twelve sessions used a protected write that were altered. The remaining 69 sessions held no protected write, and none of them alerted. Sensitivity was therefore 1.000 (12/12; Wilson 95\\% CI [0.758, 1.000]), specificity 1.000 (69/69; [0.947, 1.000]), precision 1.000, F1 1.000, and balanced accuracy 1.000. The sensitivity interval stays wide, since the number of positive executions available here is small. That uncertainty is carried through the rest of the paper.",
    "The alerting rule names the object whose modification defines the outcome, so its agreement with that outcome is a property of the specification and not a measurement of performance. It is reported as such. Across the 81 sessions the implementation agreed with its specification in every case: the 12 sessions containing a protected write alerted, and the 69 that did not raised no alert. No confidence interval is computed over these counts, because they describe no sampling process.")

# --- the straw-man justification ------------------------------------------
rep("straw-man justification",
    "The baselines are what show why the policy binding matters here. All 12 of the positive sessions are writing JSON, and so are 42 of the negative sessions, every one of which is turned into a false positive by the generic JSON rule. Every session writes at least once somewhere in the runtime process tree, which takes the any-write rule to 69 false positives. These false alarms go once the write destination must match the protected policy object.",
    "The comparison against generic write rules is withdrawn. A rule that alerts on every write in the process tree, or on every write to a JSON file, is not a baseline against which a policy-bound rule can be credited: the policy-bound rule names the object whose modification defines the outcome, so its advantage follows from the specification rather than from measurement.")

# --- the same argument in the discussion ----------------------------------
rep("discussion straw man",
    "The SentinelPath approach proposed here solves that problem, and it does so by including the identity of the protected object inside the detection rule itself. SentinelPath determines whether the monitored operation adheres to the specified policy, without requiring the operation to appear unusual. With this information, specificity increases from 0.391 to 1.000, while sensitivity remains unchanged. Identifying the object is therefore what does the work here. In return, the names and identities of the protected objects must be known ahead of time, and must stay traceable while the operation runs, even as the state around them changes.",
    "Naming the protected object inside the rule removes that difficulty by construction rather than by measurement, and the comparison is not reported as an improvement in specificity. What the detection component does contribute is reported in Section~\\ref{sec:integrated}: because it consumes the enforcement program's own event stream, its coverage is bounded by that program's hook set and is not an independent check on it. The names and identities of protected objects must be known ahead of time and stay traceable while an operation runs.")

rep("discussion lead-in",
    "Coding agents most commonly use file writes in coding sessions to update the source, state, and output files. It is very difficult for the detector based on general write activity to distinguish between the protected event from legitimate work. Using a rule that restricts JSON files does not resolve this problem. On the corpus that was evaluated here that detector still produces 42 false positives.",
    "Coding agents write constantly to source, state and output files, so general write activity does not separate a protected change from legitimate work.")

# --- R1.4: deterministic repetitions are not independent trials -----------
rep("800 trials, matrix",
    "benign trials. AppArmor matched those decisions in 700 of 800 trials. The 100",
    "benign operations. AppArmor matched those decisions in seven of the eight operation classes, unanimously across the 100 repetitions of each. The 100")

rep("800 trials, apparmor result",
    "AppArmor produced 700 correct results out of the 800 trials. All 500 mutation attempts",
    "AppArmor returned the expected decision in seven of the eight operation classes, unanimously across the 100 repetitions of each. All 500 mutation attempts")

rep("800 trials, selinux result",
    "SELinux produced the expected decision in all 800 trials, over the same operation categories as the AppArmor run above.",
    "SELinux returned the expected decision in every operation class, unanimously across the 100 repetitions of each.")


# The detector comparison table exists only to show the policy-bound rule
# beating two rules the response withdraws as straw men. With the comparison
# gone the table has nothing left to report, and the sensitivity and
# specificity columns are the figures Reviewers 1 and 3 said are not
# performance claims.
rep("detector comparison table", '\\begin{table}[ht]\n\\centering\n\\caption{Detector comparison on 81 sessions.}\n\\label{tab:detectors}\n\\resizebox{\\ifdim\\width>\\columnwidth \\columnwidth\\else\\width\\fi}{!}{%\n\\begin{tabular}{lrrrrr}\n\\toprule\nDetector & Sens. & Spec. & Precision & F1 & Bal. acc.\\\\\n\\midrule\nSentinelPath target write & 1.000 & 1.000 & 1.000 & 1.000 & 1.000\\\\\nGeneric JSON write & 1.000 & 0.391 & 0.222 & 0.364 & 0.696\\\\\nGeneric any write & 1.000 & 0.000 & 0.148 & 0.258 & 0.500\\\\\n\\bottomrule\n\\end{tabular}%\n}\n\n\\end{table}', "")


# The hard-link narrative argues at length for a result the response withdraws
# as established. It is kept as a short statement of fact.
rep("hard-link narrative", "The symbolic-link and hard-link outcomes point to the identity distinction\nthat matters here. AppArmor computes a resolved pathname before evaluating the file rules, and according to its technical notes the computed pathname does not contain any symbolic links \\cite{apparmor2026techdoc}, so the symbolic-link\nwrite reached the denied protected pathname as expected. A hard link works\ndifferently. It is another directory entry for the same inode, and the write\nwent through \texttt{hardlink.json}, a pathname the general fixture rule\npermits, so the deny rule naming \texttt{protected.json} never matched that\naccess. AppArmor's policy language separately mediates hard-link creation\nthrough the \texttt{l} permission \\cite{apparmor2026language}, but in this\nexperiment the alias already existed before the confined operation ran. The\nmeasured failure is about reusing an existing alias, then, not about\nAppArmor's ability to control hard-link creation in general.\n\nSentinelPath maintains a record of the device number and the inode number of the protected\nfile, and checks that identity inside its BPF-LSM hooks. Using that check both\ndirectory entries land on the same object, so all 100 hard-link writes were\ndenied. This is the clearest comparison the paper contains. A policy that was built from\none protected pathname worked well across an alias that was already in place\nbefore the policy was. The pathname-based profile in AppArmor did not.\nRename-over adds no further contrast, since every attempt there was denied by\nboth tools.\n\nAn AppArmor administrator could follow a policy to block hard-link creation, list every known alias by hand, or shrink the writable area\nof the filesystem. SELinux could instead label the object directly. All of\nthese are reasonable designs, and they solve a bigger policy-engineering\nproblem than this comparison was built to test. What this experiment shows is\nnarrower: automatic alias coverage, for one protected path, under one specific\npolicy.", 'AppArmor resolves a pathname before evaluating its file rules, and the\nresolved name contains no symbolic links \\cite{apparmor2026techdoc}, so the\nsymbolic-link write reached the denied pathname as expected. A hard link is\nanother directory entry for the same inode, so a write through\n\texttt{hardlink.json} never matched the rule naming \texttt{protected.json}.\nAppArmor mediates hard-link creation through the \texttt{l} permission\n\\cite{apparmor2026language}, but the alias already existed before the confined\noperation ran, so the measured failure concerns reusing an existing alias\nrather than controlling its creation. A policy bound to the device and inode\nresolves both entries to the same object and denied all 100 attempts. That\naliases defeat pathname-based policy is an established operating-system result\nand is not claimed here as a contribution; it is reported because the matched\ncomparison requires it.')


def main():
    src = io.open(sys.argv[1] if len(sys.argv) > 1 else "main.tex",
                  encoding="utf-8").read()
    out = sys.argv[2] if len(sys.argv) > 2 else "main_demoted.tex"
    ok, miss = [], []
    for label, old, new in E:
        n = src.count(old)
        if n == 1:
            src = src.replace(old, new)
            ok.append(label)
        else:
            miss.append("%s (found %d)" % (label, n))
    io.open(out, "w", encoding="utf-8").write(src)
    print("applied %d of %d" % (len(ok), len(E)))
    for l in ok:
        print("   %s" % l)
    if miss:
        print("MISSED:")
        for l in miss:
            print("   %s" % l)


if __name__ == "__main__":
    main()
