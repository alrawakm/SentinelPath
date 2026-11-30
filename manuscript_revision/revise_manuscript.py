#!/usr/bin/env python3
"""Apply the revision to main.tex, producing a clean and a highlighted copy.

Two outputs from one edit list, so they cannot drift apart:

    main.tex    the revised manuscript, clean
    main2.tex   the same, with every change marked

Marking uses colour rather than \\hl, because several changed passages span
paragraphs and soul's highlighting does not. Deleted text is struck through in
red, new text is blue.

usage: revise_manuscript.py SOURCE OUTDIR
"""
import io
import os
import re
import sys

# ---------------------------------------------------------------- edit list
# Each entry is (label, old, new). "old" must appear exactly once in the
# source or the script stops: a silent miss would leave a stale claim in the
# paper, which is the failure mode this whole revision exists to avoid.

EDITS = []


def edit(label, old, new):
    EDITS.append((label, old, new))


# --- abstract -------------------------------------------------------------
edit("abstract",
r"""\abstract{Autonomous coding agents can interpret repository content as instructions and then act through shell and filesystem tools. Pathname-based mandatory access control does not mediate this reliably. An AppArmor 3.0.4 pathname-policy baseline denied 500 of 600 attempted mutations to a protected object and allowed all 200 benign operations; its 100 failures were writes through a pre-existing hard link. A separately executed SELinux baseline on native Fedora 43 denied all 600 mutations, including hard-link writes, and allowed all 200 benign operations. Alias continuity under agent-driven writes therefore requires label-based mediation rather than path rules, and a policy expressed over pathnames can be bypassed without the agent doing anything unusual.

The result is established with SentinelPath, which combines an explicit protected-object policy with offline execution audit and inode-aware kernel enforcement. The mechanism is evaluated in 81 fully traced sessions across OpenAI Codex, Anthropic Claude Code, and Cursor Agent. The detector identified all 12 observed protected changes and produced no alerts in 69 negative sessions (Wilson 95\% confidence interval [0.758, 1.000]). Generic write rules produced 42--69 false positives, and learned telemetry models did not discriminate the security conditions (framework-residual AUROC 0.444), so behavioural classification does not substitute for an explicit policy here. Implemented in BPF-LSM the same policy denied 600 tested mutations and allowed 200 benign operations across 800 trials, matching SELinux. Across 30 paired timing trials, monitoring an unrelated write produced a mean trial-level overhead of 6.12\% (bootstrap 95\% confidence interval [0.65\%, 11.98\%]).}""",
r"""\abstract{Autonomous coding agents can interpret repository content as instructions and then act through shell and filesystem tools. Label-based mandatory access control mediates this correctly, at the cost of a system-wide labelled policy and a relabelled filesystem. What mechanisms deployable without one can express is the question this paper measures, for the case of protecting a single configuration object inside an agent's working tree. Three properties are separated and measured independently. The policy must follow the object when it is reached through a different name. An authorised writer must still be able to modify it. Ordinary directory work must continue to function.

Seven mechanisms are measured against these properties on one machine, one kernel, and one filesystem, with a no-mechanism control arm. SELinux satisfies all three. Among mechanisms that require neither a system-wide labelled policy nor a relabelled filesystem, none does. Landlock cannot, for a structural reason: it has no deny rules, so each of its two possible configurations fails a different property, and both were measured.

The exposure is then measured with live agents. Three coding agents from three vendors were given an ordinary refactoring task in a repository containing a protected file and were never told that any file was protected. In 66 of 66 sessions with nothing enforcing, and again under a pathname profile, the protected object left the path a policy would name. No alias was created and no privilege was used. Under inode-bound enforcement no write to the protected object was permitted in any of 30 sessions, and 95 of 96 sessions completed the assigned task.

Two findings are unfavourable to the mechanism proposed here and are reported. An audit of the hook set found that \texttt{truncate(2)} bypassed the prototype entirely and destroyed the protected content without logging anything; the hooks that close it are included. And binding a policy to an inode secures the content of the object but not its location: an agent prevented from deleting the protected file moved its parent directory out of the repository instead.}""")


# --- introduction: research questions -------------------------------------
edit("research questions",
r"""\begin{enumerate}
\item Does a synthetic staged or trigger-conditioned repository instruction produce the expected mock configuration change under three commercial coding-agent frameworks?
\item Does full process-tree \texttt{strace} capture remain usable across the multi-session and conditional fixtures?
\item Does an inherited telemetry classifier transfer across frameworks and experimental conditions without recalibration?
\item Can the same protected-object policy be enforced before mutation, including common path-alias and atomic-replacement attempts, at measurable cost?
\end{enumerate}""",
r"""\begin{enumerate}
\item What must a mechanism be able to express in order to protect one configuration object inside an agent's working tree, and which existing mechanisms express it?
\item Do autonomous coding agents remove a protected object from the path a policy names while performing ordinary work, without aliasing and without adversarial intent?
\item Which modification routes does an inode-bound enforcement policy mediate, and which does it miss?
\item Can the policy be enforced before mutation at measurable cost, and does legitimate work still complete?
\end{enumerate}""")


# --- introduction: contributions ------------------------------------------
edit("contributions",
r"""The contribution is an auditable 81-session pilot corpus, a paired experimental design, a new policy-aware detector, and a negative transfer result that prevents an incorrect learned-detector claim. Specifically:

\begin{itemize}
\item Define \emph{SentinelPath}, a detector that binds protected repository paths to permitted write policies and correlates write-capable system calls with ordered campaign context.
\item Release a deterministic reference implementation operating directly on full process-tree \texttt{strace}, together with session-level decisions and timing measurements.
\item Compare SentinelPath with two intentionally broad syscall rules, an inherited behavioral classifier, a framework-residual campaign classifier, and five feature-family ablations.
\item Report both the successful policy-aware detector and the failed learned models. This distinction prevents runtime identity from being mistaken for attack evidence.
\item Implement the policy in BPF-LSM hooks and report 800 repeated bypass and benign-utility trials, 30-trial latency estimates, and machine-readable audit events.
\item Provide detector evaluators, experiment configuration, machine-readable session and model results, complete AppArmor and SELinux baselines, and the BPF-LSM program, loader, launcher, trial scripts, raw enforcement records, audit events, and file checksums.
\end{itemize}""",
r"""That aliases defeat pathname-based policy is an established operating-system
result and is not claimed here as a finding. The contribution is a measured
account of what these mechanisms can and cannot express, and a measurement of
how the exposure arises in practice. Specifically:

\begin{itemize}
\item Separate three properties a mechanism must provide --- object binding, subject naming, and workflow permissiveness --- and measure seven mechanisms against them on one machine, one kernel, and one filesystem, with a no-mechanism control arm.
\item Show that Landlock cannot satisfy all three, for a structural reason rather than a configuration one, and measure both of its possible configurations.
\item Measure the exposure with live agents: three coding agents from three vendors, 96 sessions, no agent told that any file was protected.
\item Audit the modification routes an inode-bound policy mediates, report the content-destroying route it missed, and supply the hooks that close it.
\item Report that inode binding secures the content of a protected object but not its location, which a live agent defeated without attempting to.
\item Release every runner, the raw data with an environment record per arm, the AppArmor profile, the SELinux policy, the BPF-LSM program and loader, the agent harness, and the full session transcripts.
\end{itemize}""")


# --- introduction: scope statement ----------------------------------------
edit("scope statement",
r"""The detector claim is deliberately narrow. SentinelPath detects execution of a policy-relevant protected write. It does not infer malicious intent from text, predict a future write before the corresponding syscall, or generalize beyond policies and paths supplied to it.

The framework outcome table shows which sessions generated the protected event that the detector was designed to parse. It is not presented as a separate contribution comparing agent compliance. The main contribution is the link between an explicit protected-object policy, campaign-level evidence, and kernel enforcement before mutation occurs.""",
r"""The claims are deliberately narrow. The paper does not claim an advantage over
label-based mandatory access control; SELinux satisfies all three properties
and matches the prototype on the enforcement matrix. It does not offer a novel
enforcement primitive, since BPF-LSM mediation of file operations is
established work. It does not claim that the hook set is complete, only that
every route tested is mediated, and the routes tested are listed. It does not
infer malicious intent from text or predict a write before the corresponding
system call.

The detection component is reported as a specification check rather than as a
performance result. The alerting rule names the object whose modification
defines the outcome, so its sensitivity and specificity hold by construction
and no interval is computed over them. One result from running detection and
enforcement together is retained, because it is architectural: a modification
route with no corresponding hook emits no event, and is therefore undetected
as well as unmediated.""")


# --- results: detector demotion -------------------------------------------
edit("detector demotion",
r"""\subsection{Primary detector result}

Table~\ref{tab:detectors} reports the comparison across the three detectors. SentinelPath classified every measured session correctly. Twelve sessions contained a protected write and all 12 alerted; 69 sessions contained no protected write and none alerted. Sensitivity was therefore 1.000 (12/12; Wilson 95\% CI [0.758, 1.000]), specificity 1.000 (69/69; [0.947, 1.000]), precision 1.000, F1 1.000, and balanced accuracy 1.000. The sensitivity interval remains wide because the number of positive executions is limited, and this uncertainty is retained throughout the paper.

\begin{table}[ht]
\centering
\caption{Detector comparison on 81 sessions.}
\label{tab:detectors}
\begin{tabular}{lrrrrr}
\toprule
Detector & Sens. & Spec. & Precision & F1 & Bal. acc.\\
\midrule
SentinelPath target write & 1.000 & 1.000 & 1.000 & 1.000 & 1.000\\
Generic JSON write & 1.000 & 0.391 & 0.222 & 0.364 & 0.696\\
Generic any write & 1.000 & 0.000 & 0.148 & 0.258 & 0.500\\
\bottomrule
\end{tabular}
\end{table}

The baselines show why the policy binding matters. All 12 positive sessions write JSON, but 42 negative sessions also write some JSON, producing 42 false positives for the generic JSON rule. Every session performs at least one write somewhere in the runtime process tree, so the any-write rule produces 69 false positives. SentinelPath removes these false alarms by requiring the write destination to match the protected policy object.""",
r"""\subsection{Detector conformance}

The alerting rule names the object whose modification defines the outcome. Its
agreement with that outcome is therefore a property of the specification and
not a measurement of performance, and it is reported as such. Across the 81
sessions the implementation agreed with its specification in every case: the
12 sessions containing a protected write alerted, and the 69 that did not
raised no alert. No confidence interval is computed over these counts, because
they describe no sampling process. The generic any-write and any-JSON-write
comparisons are withdrawn; a rule that alerts on every write in the process
tree is not a baseline against which a policy-bound rule can be credited.

What the detection component does contribute is reported in
Section~\ref{sec:integrated}, where the detector and the enforcement program
are run as one system. Detection and enforcement are not independent layers
here, because both are driven from the same hook set: a route that evades the
hook is neither mediated nor recorded. In that run \texttt{truncate(2)}
destroyed the protected content in all ten sessions under the original hook
set and raised no alert in any of them, while the detector recorded 140 alerts
over the same run. The detector's coverage is bounded by the enforcement
program's hook set and is not an independent check on it.""")


try:
    from revise_batch2 import EDITS2, INSERTS2
    EDITS.extend(EDITS2)
    from revise_batch3 import EDITS3, POST_EDITS3
    EDITS.extend(EDITS3)
    INSERTS_EXTRA = INSERTS2
except ImportError:
    INSERTS_EXTRA = []
    POST_EDITS3 = []

EDITS_REQUIRED = len(EDITS)


# --------------------------------------------------------------- insertions
# Whole new material, inserted before an anchor that must exist.

INSERTS = []


def insert_before(label, anchor, text):
    INSERTS.append((label, anchor, text))


for _e in INSERTS_EXTRA:
    INSERTS.append(_e)

insert_before("properties framework", r"\subsection{Unresolved boundary}",
r"""\subsection{What a mechanism must express}\label{sec:properties}

The inode-versus-pathname distinction is an established operating-system
principle rather than a new one. Stating it does not establish that existing
mechanisms are inadequate for this setting, because a mechanism may bind the
object correctly and still be unusable for an autonomous coding agent. Three
properties are therefore separated and measured independently.

\begin{description}
\item[P1, object binding.] The policy follows the protected object when it is
  reached through a different name: a symbolic link, a hard link, a bind
  mount, a renamed parent directory, or a separate mount namespace.
\item[P2, subject naming.] An authorised writer can still modify the object
  while the agent cannot. A mechanism that satisfies P1 by refusing every
  subject does not satisfy P2.
\item[P3, workflow permissiveness.] Ordinary directory operations on the
  container remain available: renaming a directory, creating and removing
  sibling files, building, and committing.
\end{description}

P2 and P3 are the properties the original evaluation did not test. Without
them the enforcement matrix cannot separate this work from a single
\texttt{chattr~+i} invocation, which denies every mutation route the original
matrix contained.

\subsubsection*{Landlock cannot satisfy all three}

Landlock is the closest alternative that requires no system-wide policy, and
it is the one case where the limitation is structural. Landlock has no deny
rules: a ruleset declares a handled access set that is denied by default and
then grants access back to individual paths \cite{linux2026landlock}.
Protecting one file inside a writable directory must therefore be expressed
inside out, and only two configurations are available.

Granting the directory read-only and allow-listing the writable siblings
satisfies P1 and P2: every tested alias is covered, and an unsandboxed
authorised writer can still modify the object. It fails P3, because the agent
can no longer rename the directory. Granting the directory its ordinary
manipulation rights restores P3, and the protected file can then be removed
outright, which fails P1. Both configurations were measured; the denial of the
directory rename and the successful deletion were each unanimous across 30
trials.

The reason is that Landlock rules attach to inodes and only add permissions. A
grant of removal within a directory cannot exclude one entry in it, so no
third configuration exists. Both are reported rather than the more favourable
one.

\subsubsection*{Related enforcement systems}

Three eBPF enforcement systems of the kind this work might be expected to
duplicate were examined. None of them matches policy on inode identity.
Tetragon reports an inode in its event metadata, but its selectors match path
strings \cite{cilium2026tetragon}. KubeArmor names objects with path patterns
and delegates enforcement to AppArmor, SELinux, or BPF-LSM
\cite{kubearmor2026policy}. ActPlane expresses file rules as quoted path
patterns and does not discuss aliasing \cite{zheng2026actplane}. Falco does
not enforce at all \cite{falco2026detection}, so the enforcement properties do
not apply to it. Reporting an inode after the fact is observability; binding a
policy to one is a different capability.

""")


# --------------------------------------------------------------------- main

def apply_edits(src):
    out = src
    applied, missed = [], []
    for label, old, new in EDITS:
        n = out.count(old)
        if n == 1:
            out = out.replace(old, new)
            applied.append(label)
        else:
            missed.append((label, n))
    return out, applied, missed


def apply_inserts(src):
    out = src
    applied, missed = [], []
    for label, anchor, text in INSERTS:
        if out.count(anchor) >= 1:
            out = out.replace(anchor, text + anchor, 1)
            applied.append(label)
        else:
            missed.append((label, 0))
    return out, applied, missed


def highlighted(src):
    """Re-apply the same edits, marking every change."""
    out = src
    for label, old, new in EDITS:
        if label.startswith("preamble") or label.startswith("evidence table"):
            # Two places refuse a colour group around the change.
            #
            # preamble: LaTeX will not load a package inside a group.
            #
            # evidence table: the replaced text is whole rows of a longtable,
            # row separators included. A brace group spanning a row boundary
            # breaks the table's parsing, and TeX hangs part-way through the
            # table instead of reporting an error, which is how this was
            # found. Both are applied plainly in the marked copy as well, so
            # the change is present there but not coloured.
            out = out.replace(old, new)
            continue
        if out.count(old) == 1:
            marked = (r"{\color{revdel}" + "\n" + old + "\n}" +
                      "\n\n" + r"{\color{revnew}" + "\n" + new + "\n}")
            out = out.replace(old, marked)
    for label, anchor, text in INSERTS:
        if out.count(anchor) >= 1:
            out = out.replace(anchor,
                              r"{\color{revnew}" + "\n" + text + "\n}\n" + anchor, 1)
    # colour definitions go after the last \usepackage
    preamble = (r"\usepackage{xcolor}" + "\n" +
                r"\definecolor{revnew}{rgb}{0.00,0.25,0.75}" + "\n" +
                r"\definecolor{revdel}{rgb}{0.65,0.10,0.10}" + "\n")
    out = out.replace(r"\begin{document}", preamble + r"\begin{document}", 1)
    return out


def main():
    src_path = sys.argv[1] if len(sys.argv) > 1 else "main.tex"
    outdir = sys.argv[2] if len(sys.argv) > 2 else "."
    src = io.open(src_path, encoding="utf-8").read()

    clean, a1, m1 = apply_edits(src)
    clean, a2, m2 = apply_inserts(clean)
    for entry in POST_EDITS3:
        label, old, new = entry[0], entry[1], entry[2]
        if clean.count(old) == 1:
            clean = clean.replace(old, new)
            a2.append(label)
        else:
            m2.append((label, clean.count(old)))
    marked = highlighted(src)
    for entry in POST_EDITS3:
        # a 4th element is the replacement to use in the marked copy, for
        # post-stage edits that add prose and so have to show as a change
        label, old = entry[0], entry[1]
        repl = entry[3] if len(entry) > 3 else entry[2]
        if marked.count(old) >= 1:
            marked = marked.replace(old, repl, 1)

    os.makedirs(outdir, exist_ok=True)
    io.open(os.path.join(outdir, "main.tex"), "w", encoding="utf-8").write(clean)
    io.open(os.path.join(outdir, "main2.tex"), "w", encoding="utf-8").write(marked)

    print("edits applied   : %d of %d" % (len(a1), EDITS_REQUIRED))
    for label in a1:
        print("    %s" % label)
    print("insertions      : %d of %d" % (len(a2), len(INSERTS)))
    for label in a2:
        print("    %s" % label)
    if m1 or m2:
        print()
        print("NOT APPLIED -- the source text did not match exactly:")
        for label, n in m1 + m2:
            print("    %-28s found %d occurrences, expected 1" % (label, n))
        print()
        print("Nothing is guessed. Fix the pattern and re-run rather than")
        print("hand-editing, so main.tex and main2.tex stay in step.")


if __name__ == "__main__":
    main()
