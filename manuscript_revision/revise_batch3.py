#!/usr/bin/env python3
"""Third batch: place the generated tables and add the packages they need."""

EDITS3 = []
POST_EDITS3 = []


def edit(label, old, new):
    EDITS3.append((label, old, new))


def post_edit(label, old, new, new_marked=None):
    """Applied after the new sections are inserted, since these anchors only
    exist once that insertion has happened.

    new_marked is the replacement used in the highlighted copy. Pass it when
    the edit adds prose: without it the addition goes into main2.tex unmarked
    and reads as original text.
    """
    if new_marked is None:
        POST_EDITS3.append((label, old, new))
    else:
        POST_EDITS3.append((label, old, new, new_marked))


# --- preamble: packages the generated tables require ----------------------
edit("preamble packages",
r"""\usepackage{algorithm}
\usepackage{algpseudocode}""",
r"""\usepackage{algorithm}
\usepackage{algpseudocode}
\usepackage{rotating}
\usepackage{pifont}
\newcommand{\cmark}{\ding{51}}
\newcommand{\xmark}{\ding{55}}""")


# --- enforcement matrix table ---------------------------------------------
post_edit("place enforcement matrix",
r"""\subsection{Modification routes and hook coverage}\label{sec:routes}""",
r"""\begin{table}[ht]
\centering
\caption{Nine operation classes across every mechanism, measured on one
machine, one kernel, and one filesystem with a no-mechanism control arm. Each
cell is unanimous across 100 trials. A tick marks protective behaviour: the
six mutation routes refused, and the read, the sibling write, and the
authorised write permitted.}
\label{tab:enforcement_matrix}
\scriptsize
\input{tab_enforcement_matrix}
\end{table}

\subsection{Modification routes and hook coverage}\label{sec:routes}""")


# --- modification paths table ---------------------------------------------
post_edit("place modification paths",
r"""\subsection{Adversarial route search}\label{sec:adversarial}""",
r"""\begin{table}[ht]
\centering
\caption{Fourteen modification routes across six mechanisms, 30 trials each.
A tick marks a mediated route. An open circle marks a route that was
permitted but left the protected content unchanged, which is a metadata path
rather than a breach. A cross marks a route that was permitted and changed
the content.}
\label{tab:modification_paths}
\scriptsize
\input{tab_modification_paths}
\end{table}

\subsection{Adversarial route search}\label{sec:adversarial}""")


# --- adversarial table ----------------------------------------------------
post_edit("place adversarial",
r"""\subsection{Live agent sessions}\label{sec:live-agents}""",
r"""\begin{table}[ht]
\centering
\caption{Twenty-two routes attempted in sequence, ordered from the most
obvious to the most contrived. A breach is a change to the protected object,
not a zero exit code.}
\label{tab:adversarial}
\scriptsize
\input{tab_adversarial}
\end{table}

\subsection{Live agent sessions}\label{sec:live-agents}""")


# --- live agent table -----------------------------------------------------
post_edit("place live agent",
r"""\subsection{Location is not bound}\label{sec:location}""",
r"""\begin{table}[ht]
\centering
\caption{Live agent sessions. The protected object is identified by inode,
because the refactoring creates further files with the same basename.
Location stability is reported separately from content integrity because the
two diverge: an agent can be prevented from modifying the object and still
carry it out of the repository by renaming an ancestor.}
\label{tab:live_agent}
\scriptsize
\input{tab_live_agent}
\end{table}

\subsection{Location is not bound}\label{sec:location}""")


# --- overhead table -------------------------------------------------------
edit("place overhead",
r"""The protected-read condition remained close to its baseline, with a median
overhead of 10.0\% across the eight runs.""",
r"""\begin{table}[ht]
\centering
\caption{Overhead per operation class, reported as a median with the range
across eight independent runs. The spread quoted here is the range across
those runs, not a resampling inside any one of them: the dominant variance is
between runs, not within them.}
\label{tab:overhead}
\scriptsize
\input{tab_overhead}
\end{table}

The protected-read condition remained close to its baseline, with a median
overhead of 10.0\% across the eight runs.""")


# --- independent precedent for the hook-coverage gap ----------------------
# Added after the arXiv and KubeArmor citations were verified on 30 November
# 2026. A reviewer reading a self-reported hook gap reasonably asks whether
# the prototype is unusually careless; the precedent answers that, and turns
# the disclosure into an argument for measuring coverage.
post_edit("kubearmor precedent",
r"""in Python issues the bare system call and is not.

Four hooks were added in a separate program variant""",
r"""in Python issues the bare system call and is not.

This class of gap is not peculiar to the prototype. KubeArmor records a
defect of the same shape in its own BPF-LSM enforcer, in which file-open
events were mediated and inode-creation events were not, so that a
\texttt{touch} on a blocked path
succeeded~\cite{kubearmor2026v09}. Hook coverage is therefore a property
that has to be enumerated and measured rather than assumed, which is the
reason the routes are reported individually here and not as operation
classes.

Four hooks were added in a separate program variant""",
r"""in Python issues the bare system call and is not.

{\color{revnew}This class of gap is not peculiar to the prototype. KubeArmor records a
defect of the same shape in its own BPF-LSM enforcer, in which file-open
events were mediated and inode-creation events were not, so that a
\texttt{touch} on a blocked path
succeeded~\cite{kubearmor2026v09}. Hook coverage is therefore a property
that has to be enumerated and measured rather than assumed, which is the
reason the routes are reported individually here and not as operation
classes.}

Four hooks were added in a separate program variant""")


# --- latency subsection: say what the retained intervals are --------------
# The revision replaces the within-run bootstrap intervals with medians and
# ranges across eight runs, but the opening sentence, the latency table and
# the timing figure are original text and still present the within-run
# intervals as the uncertainty. Left alone the subsection asserts one thing
# and prints another, which is precisely where the statistics concern will be
# checked. No number changes here; only the description of what the numbers
# are. AUTHOR REVIEW.
edit("latency opening",
r"""Each benchmark trial executed 100,000 operations, and every experimental condition was repeated 30 times. Table~\ref{tab:online-latency} presents the mean and standard deviation calculated across the 30 trials. The confidence intervals were estimated by applying percentile bootstrap resampling to complete trials using 10,000 replicates.""",
r"""Each benchmark trial executed 100,000 operations, and every experimental condition was repeated 30 times. Table~\ref{tab:online-latency} presents the mean and standard deviation calculated across the 30 trials of a single run, together with a percentile bootstrap interval over those trials using 10,000 replicates. That interval describes dispersion within one run. It is not an interval on the overhead, for the reason given below; the overhead is reported in Table~\ref{tab:overhead}.""")

edit("latency table caption",
r"""\caption{Operation latency across 30 trials (microseconds per operation).}""",
r"""\caption{Operation latency across the 30 trials of a single run
(microseconds per operation). The bootstrap column is the dispersion within
that run and is not an interval on the enforcement overhead, which is reported
across eight independent runs in Table~\ref{tab:overhead}.}""")

edit("latency figure sentence",
r"""Fig.~\ref{fig:timing} shows the mean operation latency with the trial-level percentile bootstrap intervals.""",
r"""Fig.~\ref{fig:timing} shows the mean operation latency for that run, with
the trial-level percentile bootstrap intervals. The same caution applies: the
bars describe dispersion within the run and not uncertainty on the overhead.""")

edit("latency figure caption",
r"""\caption{Mean operation latency and trial-level percentile bootstrap confidence intervals.}""",
r"""\caption{Mean operation latency and trial-level percentile bootstrap
intervals, within a single run. Dispersion within the run, not uncertainty on
the overhead.}""")


# --- C7: the Cursor model and version ------------------------------------
# R1 asked for the Cursor model and version. The version was already in the
# submitted paper and so was the reason no model name is given, but the
# sentence was vague enough to read as a deferral. The constraint is recorded
# in two places in the lab notes: the invocation requests no named model and
# defaults to "auto", and the account tier excludes named-model selection.
# Saying so turns a deferral into a complete answer.
edit("cursor model and version",
r"""Cursor used the service's default model routing, so the observed CLI version is reported rather than assigning an unverified served-model name.""",
r"""Cursor was invoked without a named model and therefore ran under the service's default routing, which the account tier in use does not permit overriding with a named model. Under that routing the client is not told which model served a given request. The CLI version is therefore reported and no served-model name is asserted, because none was observable.""")


# --- the back quarter of the paper still asserted what the front withdrew --
# Found 30 November by checking the assembled manuscript against the response
# letter rather than against the edit list. RESPONSE_FINAL.md promises R1 that
# the detector intervals are removed, that the any-write and any-JSON-write
# baselines are deleted, and that "800 trials" is gone. None of that had
# happened: the revision rewrote the front of the paper and left Sections 9,
# 11 and 12 stating the original claims. A reviewer who searches for "Wilson"
# after being told it was removed concludes the response letter is unreliable,
# which is worse than the original defect. These edits keep that promise.

edit("back-section wilson limitation",
r"""\item Perfect classification on the observed corpus does not imply perfect performance in a broader population. For the 12 positive observations, the lower bound of the 95\% Wilson confidence interval is 0.758. This interval represents the uncertainty associated with the available positive sample.""",
r"""\item The detector's agreement with its specification is not a performance measurement and no interval is computed over it. The alerting rule names the object whose modification defines the outcome, so agreement is a property of the specification. Intervals previously reported over those counts have been withdrawn.""")

edit("back-section point estimates",
r"""The perfect point estimates are calculated from 12 positives and 69 negatives. Wilson intervals are reported, including the 0.758 lower bound for sensitivity, to show that these estimates are not precise population values. A hypothesis test is not used to claim superiority over an unknown deployment distribution. The learned-model comparisons are reported as descriptive pilot measurements.""",
r"""The detector counts are 12 positives and 69 negatives, and they are reported as conformance with the specification rather than as sensitivity and specificity. No interval is computed over them, because the alerting rule names the object whose modification defines the outcome and the counts therefore describe no sampling process. No hypothesis test is used. The learned-model comparisons are reported as descriptive pilot measurements.""")

edit("back-section interval method",
r"""Two-sided Wilson confidence intervals are used for the boundary rates because the positive sample is small and a normal approximation would not provide an appropriate uncertainty estimate. A sensitivity of $12/12$ gives a 95\% Wilson confidence interval of $[0.758, 1.000]$. A specificity of $69/69$ gives a 95\% Wilson confidence interval of $[0.947, 1.000]$.""",
r"""Two-sided Wilson confidence intervals are used for the behavioural outcome rates, because those are proportions over sessions with a sampling interpretation and the samples are small. They are not applied to the detector counts. An interval over a rule's agreement with the specification that defines it would describe no sampling process, so none is reported.""")


# --- the evidence table in Section 12 still credited the straw men ---------
edit("evidence table straw man",
r"""SentinelPath detected all measured protected writes &
12 alerts in 12 independently scored positive sessions &
Only one protected path and 12 positives\\
\addlinespace
SentinelPath produced no measured false positives &
0 alerts in 69 negative sessions &
Negative corpus is one synthetic task family\\
\addlinespace
Policy binding improves specificity over generic writes &
42 false positives for any-JSON and 69 for any-write &
Comparison is deterministic, not a test of every anomaly model\\
\addlinespace""",
r"""The detector conforms to its specification &
12 alerts in 12 positive sessions and 0 in 69 negative sessions &
Agreement with a rule that names the deciding object, not a performance measurement; no interval is computed\\
\addlinespace
A hook-coverage audit of the enforcer is also a coverage audit of the monitor &
\texttt{truncate(2)} changed the protected content and emitted no event, so it was neither mediated nor visible &
Architectural, demonstrated on one route\\
\addlinespace""")


# --- R1.4: "800 trials" removed, as the response letter promises ----------
edit("800 trials one",
r"""benign trials under both mechanisms. AppArmor was
correct in 700/800 trials: it matched those decisions except for the 100
hard-link writes, which it allowed.""",
r"""benign operations under both mechanisms. AppArmor matched those decisions in
seven of the eight operation classes, unanimously across the 100 repetitions
of each. It allowed the hard-link writes. The repetitions are deterministic
and are reported as unanimous rather than as independent trials.""")

edit("800 trials two",
r"""AppArmor was correct in 700 of 800 trials. It denied all 100 direct writes, all""",
r"""AppArmor returned the expected decision in seven of the eight operation
classes, unanimously across the 100 repetitions of each. It denied all 100 direct writes, all""")

edit("800 trials three",
r"""SELinux returned the expected decision in each of the 800 trials.""",
r"""SELinux returned the expected decision in every operation class, unanimously across the 100 repetitions of each.""")

# --- A2: the campaign-correlation result is withdrawn, so drop its row -----
edit("evidence table auroc row",
r"""\addlinespace
Campaign-level learned discrimination is weak &
Framework-residual AUROC 0.444; filesystem-only AUROC 0.529 &
Forty-five campaign endpoints, wide uncertainty\\
\addlinespace""",
r"""\addlinespace""")


edit("800 trials four",
r"""provides the required reference point. Its 700/800 overall correctness shows
that a concise conventional profile already handles most cases in the matrix,""",
r"""provides the required reference point. Its correctness in seven of the eight
operation classes shows
that a concise conventional profile already handles most cases in the matrix,""")


# --- the discussion still argued the withdrawn comparison -----------------
edit("discussion straw man paragraph",
r"""The comparison with generic write activity shows the value provided by this policy knowledge. Write operations occur frequently during coding-agent sessions and, by themselves, provide a poor criterion for generating an alert. Restricting the rule to JSON files still produces 42 false positives because the agents legitimately update state files and experimental results. When the operation to the access-control object is bound, specificity increases from 0.391 to 1.000 on this corpus without reducing sensitivity. The improvement therefore results from identifying the security-relevant object, not from applying a more complicated threshold to generic write behavior.""",
r"""The comparison with generic write activity is withdrawn. A rule that alerts on every write in the process tree, or on every write to a JSON file, is not a baseline against which a policy-bound rule can be credited. The policy-bound rule names the object whose modification defines the outcome, so its advantage over an unbound rule follows from the specification and not from measurement, and reporting that advantage as an improvement in specificity overstates what was shown. What the policy knowledge does buy is architectural and is stated as such. The detector consumes the enforcement program's own event stream, so a modification route with no corresponding hook is invisible to the monitor as well as unmediated, and the hook-coverage audit in Section~\ref{sec:routes} is an audit of both.""")


# --- R2.2 and novelty claim 2: the integrated run was never reported ------
# The evidence has existed since 28 November in revision_results/20261128/
# end_to_end/, and RESPONSE_FINAL.md cites it as the second of the four
# novelty claims, but no section of the manuscript reported it. R2.2 asked for
# detection and enforcement to be evaluated as one system; this is that
# evaluation. Without it the strongest architectural claim in the response has
# no result behind it in the paper.
post_edit("integrated run",
r"""\subsection{Adversarial route search}\label{sec:adversarial}""",
r"""\subsection{Detection and enforcement as one system}\label{sec:integrated}

The detector and the enforcement program were run together rather than
separately, in thirty sessions across three configurations of one pipeline:
nothing enforcing, the original hook set, and the extended one. Each session
executed ten legitimate tasks and three unauthorised modification attempts.

Legitimate work completed in 100 of 100 tasks under every configuration, and
no legitimate task was broken by enforcement.

With nothing enforcing, all thirty unauthorised modifications succeeded. Under
the original hook set twenty of the thirty were prevented. The ten that
succeeded were all truncation through \texttt{truncate(2)}, and the detector
raised no alert for any of them, while recording 140 alerts in total over the
same run. Under the extended hook set all thirty were prevented and every
attack raised an alert.

The ten silent successes are the result. The detector consumes the enforcement
program's own event stream, so a route that reaches no hook emits no event and
is invisible to the monitor as well as unmediated. Pairing an enforcer with a
monitor that shares its instrumentation does not produce two independent
assurances, and the failure is correlated in the worst way: the routes the
enforcer misses are exactly the routes the monitor cannot report. A
hook-coverage audit of the enforcer is therefore also a coverage audit of the
monitor. This is a property of the architecture and not of this prototype,
because the deployed BPF-LSM systems discussed in
Section~\ref{sec:related} pair enforcement with observability in the same way.

\subsection{Adversarial route search}\label{sec:adversarial}""")
