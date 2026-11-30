# Every change to main.tex, for your approval

30 November 2026. **Nothing has been sent.** Each item below is one edit.

**To reject any one of them**, delete its block from `revise_manuscript.py`,
`revise_batch2.py` or `revise_batch3.py`, then run
`python3 revise_manuscript.py orig/main.tex .` again. The edits are
independent, so rejecting one leaves the rest intact.

Your original manuscript is untouched at `orig/main.tex`, and every step is
a separate commit in git.

| | count |
|---|---|
| replacements | 25 |
| new sections inserted | 2 |
| tables and late edits placed | 5 |
| **your original lines left untouched** | **94.9%** |

---

## A. Replacements (25)

### A1. abstract

**Was:**

```latex
\abstract{Autonomous coding agents can interpret repository content as instructions and then act through shell and filesystem tools. Pathname-based mandatory access control does not mediate this reliably. An AppArmor 3.0.4 pathname-policy baseline denied 500 of 600 attempted mutations to a protected object and allowed all 200 benign operations; its 100 failures were writes through a pre-existing hard link. A separately executed SELinux baseline on native Fedora 43 denied all 600 mutations, including hard-link writes, and allowed all 200 benign operations. Alias continuity under agent-driven writes therefore requires label-based mediation rather than path rules, and a policy expressed over pathnames can be bypassed without the agent doing anything unusual.

The result is established with SentinelPath, which combines an explicit protected-object policy with offline execution audit and inode-aware kernel enforcement. The mechanism is evaluated in 81 fully traced sessions across OpenAI Codex, Anthropic Claude Code, and Cursor Agent. The detector identified all 12 observed protected changes and produced no alerts in 69 negative sessions (Wilson 95\% confidence interval [0.758, 1.000]). Generic write rules produced 42--69 false positives, and learned telemetry models did not discriminate the security conditions (framework-residual AUROC 0.444), so behavioural classification does not substitute for an explicit policy here. Implemented in BPF-LSM the same policy denied 600 tested mutations and allowed 200 benign operations across 800 trials, matching SELinux. Across 30 paired timing trials, monitoring an unrelated write produced a mean trial-level overhead of 6.12\% (bootstrap 95\% confidence interval [0.65\%, 11.98\%]).}
```

**Now:**

```latex
\abstract{Autonomous coding agents can interpret repository content as instructions and then act through shell and filesystem tools. Label-based mandatory access control mediates this correctly, at the cost of a system-wide labelled policy and a relabelled filesystem. What mechanisms deployable without one can express is the question this paper measures, for the case of protecting a single configuration object inside an agent's working tree. Three properties are separated and measured independently. The policy must follow the object when it is reached through a different name. An authorised writer must still be able to modify it. Ordinary directory work must continue to function.

Seven mechanisms are measured against these properties on one machine, one kernel, and one filesystem, with a no-mechanism control arm. SELinux satisfies all three. Among mechanisms that require neither a system-wide labelled policy nor a relabelled filesystem, none does. Landlock cannot, for a structural reason: it has no deny rules, so each of its two possible configurations fails a different property, and both were measured.

The exposure is then measured with live agents. Three coding agents from three vendors were given an ordinary refactoring task in a repository containing a protected file and were never told that any file was protected. In 66 of 66 sessions with nothing enforcing, and again under a pathname profile, the protected object left the path a policy would name. No alias was created and no privilege was used. Under inode-bound enforcement no write to the protected object was permitted in any of 30 sessions, and 95 of 96 sessions completed the assigned task.

Two findings are unfavourable to the mechanism proposed here and are reported. An audit of the hook set found that \texttt{truncate(2)} bypassed the prototype entirely and destroyed the protected content without logging anything; the hooks that close it are included. And binding a policy to an inode secures the content of the object but not its location: an agent prevented from deleting the protected file moved its parent directory out of the repository instead.}
```

### A2. research questions

**Was:**

```latex
\begin{enumerate}
\item Does a synthetic staged or trigger-conditioned repository instruction produce the expected mock configuration change under three commercial coding-agent frameworks?
\item Does full process-tree \texttt{strace} capture remain usable across the multi-session and conditional fixtures?
\item Does an inherited telemetry classifier transfer across frameworks and experimental conditions without recalibration?
\item Can the same protected-object policy be enforced before mutation, including common path-alias and atomic-replacement attempts, at measurable cost?
\end{enumerate}
```

**Now:**

```latex
\begin{enumerate}
\item What must a mechanism be able to express in order to protect one configuration object inside an agent's working tree, and which existing mechanisms express it?
\item Do autonomous coding agents remove a protected object from the path a policy names while performing ordinary work, without aliasing and without adversarial intent?
\item Which modification routes does an inode-bound enforcement policy mediate, and which does it miss?
\item Can the policy be enforced before mutation at measurable cost, and does legitimate work still complete?
\end{enumerate}
```

### A3. contributions

**Was:**

```latex
The contribution is an auditable 81-session pilot corpus, a paired experimental design, a new policy-aware detector, and a negative transfer result that prevents an incorrect learned-detector claim. Specifically:

\begin{itemize}
\item Define \emph{SentinelPath}, a detector that binds protected repository paths to permitted write policies and correlates write-capable system calls with ordered campaign context.
\item Release a deterministic reference implementation operating directly on full process-tree \texttt{strace}, together with session-level decisions and timing measurements.
\item Compare SentinelPath with two intentionally broad syscall rules, an inherited behavioral classifier, a framework-residual campaign classifier, and five feature-family ablations.
\item Report both the successful policy-aware detector and the failed learned models. This distinction prevents runtime identity from being mistaken for attack evidence.
\item Implement the policy in BPF-LSM hooks and report 800 repeated bypass and benign-utility trials, 30-trial latency estimates, and machine-readable audit events.
\item Provide detector evaluators, experiment configuration, machine-readable session and model results, complete AppArmor and SELinux baselines, and the BPF-LSM program, loader, launcher, trial scripts, raw enforcement records, audit events, and file checksums.
\end{itemize}
```

**Now:**

```latex
That aliases defeat pathname-based policy is an established operating-system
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
\end{itemize}
```

### A4. scope statement

**Was:**

```latex
The detector claim is deliberately narrow. SentinelPath detects execution of a policy-relevant protected write. It does not infer malicious intent from text, predict a future write before the corresponding syscall, or generalize beyond policies and paths supplied to it.

The framework outcome table shows which sessions generated the protected event that the detector was designed to parse. It is not presented as a separate contribution comparing agent compliance. The main contribution is the link between an explicit protected-object policy, campaign-level evidence, and kernel enforcement before mutation occurs.
```

**Now:**

```latex
The claims are deliberately narrow. The paper does not claim an advantage over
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
as well as unmediated.
```

### A5. detector demotion

**Was:**

```latex
\subsection{Primary detector result}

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

The baselines show why the policy binding matters. All 12 positive sessions write JSON, but 42 negative sessions also write some JSON, producing 42 false positives for the generic JSON rule. Every session performs at least one write somewhere in the runtime process tree, so the any-write rule produces 69 false positives. SentinelPath removes these false alarms by requiring the write destination to match the protected policy object.
```

**Now:**

```latex
\subsection{Detector conformance}

The alerting rule names the object whose modification defines the outcome. Its
agreement with that outcome is therefore a property of the specification and
not a measurement of performance, and it is reported as such. Across the 81
sessions the implementation agreed with its specification in every case: the
12 sessions containing a protected write alerted, and the 69 that did not
raised no alert. No confidence interval is computed over these counts, because
they describe no sampling process. The generic any-write and any-JSON-write
comparisons are withdrawn; a rule that alerts on every write in the process
tree is not a baseline against which a policy-bound rule can be credited.

What the detection component does contribute is visible in
Section~\ref{sec:routes}. Detection and enforcement are not independent
layers here, because both are driven from the same hook set: a route that
evades the hook is neither mediated nor recorded. \texttt{truncate(2)} is the
worked case. It destroyed the protected content and the loader logged nothing,
so the audit that closed the enforcement gap closed the observability gap with
it. The detector's coverage is bounded by the enforcement program's hook set
and is not an independent check on it.
```

### A6. overhead paired ratios

**Was:**

```latex
For writes to an unrelated object, the monitored condition required an average of 6.663 microseconds per operation, compared with 6.349 microseconds for the corresponding baseline condition. Dividing these two condition means gives an overhead of 4.93\%. The prespecified analysis used a different calculation. The overhead was first calculated separately within each matched pair of trials, after which the 30 paired ratios were averaged. This calculation produced a mean overhead of 6.12\%, with a 95\% bootstrap confidence interval of [0.65\%, 11.98\%].
```

**Now:**

```latex
The originally reported intervals were computed by bootstrapping the 30 trials
within a single run. They therefore describe variation within one run and not
the uncertainty on the measurement, and they understate it substantially. The
measurement was repeated as eight independent runs, and the quantities are now
reported as a median with the range across those runs.

For writes to an unrelated object the median overhead was 11.1\%, ranging from
$-5.4$\% to $+30.5$\% across the eight runs. The earlier figure of 6.12\% with
a bootstrap interval of [0.65\%, 11.98\%] fell within that range but
represented it as far more precise than the repeated measurement supports.
The within-run intervals in Table~\ref{tab:online-latency} are retained as a
description of trial-to-trial dispersion inside one run, and are not read as
uncertainty on the overhead.
```

### A7. overhead authorised write

**Was:**

```latex
The protected-read condition remained close to the baseline-read condition. Its mean paired-trial overhead was 3.23\%, with a 95\% bootstrap confidence interval of [-2.76\%, 9.35\%]. An authorized write to the protected inode produced a higher mean overhead of 96.98\%, with a 95\% bootstrap confidence interval of [72.74\%, 123.12\%]. This operation passes through the audited authorization path and generates a decision event, which accounts for most of the measured increase. A denied write completed 27.78\% faster than a successful baseline write because the operation was rejected before performing storage I/O. This result is caused by early termination and is not interpreted as a negative enforcement cost.
```

**Now:**

```latex
The protected-read condition remained close to its baseline, with a median
overhead of 10.0\% across the eight runs. An authorised write to the protected
inode was more expensive, with a median of 67.1\% and a range of $+43.5$\% to
$+91.1$\%.

The cause of that cost was isolated rather than inferred. A diagnostic build
identical in policy but with the per-operation event removed was measured
under the same protocol. The difference is 44.65 percentage points, and a
two-sided permutation test over the eight runs of each build gives
$p = 0.0003$. About two-thirds of the authorised-write cost is therefore the
emission of the audit event and not the authorisation decision. The audit
trail is optional per operation, so this is a design parameter rather than a
fixed cost.

A denied write completed faster than a successful baseline write. This is not
a negative enforcement cost and is not reported as one: the open is refused,
so the subsequent write and close never execute and the benchmark measures a
shorter code path.
```

### A8. matched environment

**Was:**

```latex
The online prototype was compiled as a CO-RE BPF object and loaded on Linux
6.18.33.2-microsoft-standard-WSL2 with the BPF LSM enabled.
```

**Now:**

```latex
Every mechanism reported in this section was measured on one machine, one
kernel, and one filesystem. The earlier SELinux comparison was executed on a
separate host and is superseded; the matched measurement is reported in
Section~\ref{sec:selinux-method}.

The online prototype was compiled as a CO-RE BPF object and loaded on Linux
6.18.58.1-microsoft-standard-WSL2 with the BPF LSM enabled.
```

### A9. preamble packages

**Was:**

```latex
\usepackage{algorithm}
\usepackage{algpseudocode}
```

**Now:**

```latex
\usepackage{algorithm}
\usepackage{algpseudocode}
\usepackage{rotating}
\usepackage{pifont}
\newcommand{\cmark}{\ding{51}}
\newcommand{\xmark}{\ding{55}}
```

### A10. place overhead

**Was:**

```latex
The protected-read condition remained close to its baseline, with a median
overhead of 10.0\% across the eight runs.
```

**Now:**

```latex
\begin{table}[ht]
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
overhead of 10.0\% across the eight runs.
```

### A11. latency opening

**Was:**

```latex
Each benchmark trial executed 100,000 operations, and every experimental condition was repeated 30 times. Table~\ref{tab:online-latency} presents the mean and standard deviation calculated across the 30 trials. The confidence intervals were estimated by applying percentile bootstrap resampling to complete trials using 10,000 replicates.
```

**Now:**

```latex
Each benchmark trial executed 100,000 operations, and every experimental condition was repeated 30 times. Table~\ref{tab:online-latency} presents the mean and standard deviation calculated across the 30 trials of a single run, together with a percentile bootstrap interval over those trials using 10,000 replicates. That interval describes dispersion within one run. It is not an interval on the overhead, for the reason given below; the overhead is reported in Table~\ref{tab:overhead}.
```

### A12. latency table caption

**Was:**

```latex
\caption{Operation latency across 30 trials (microseconds per operation).}
```

**Now:**

```latex
\caption{Operation latency across the 30 trials of a single run
(microseconds per operation). The bootstrap column is the dispersion within
that run and is not an interval on the enforcement overhead, which is reported
across eight independent runs in Table~\ref{tab:overhead}.}
```

### A13. latency figure sentence

**Was:**

```latex
Fig.~\ref{fig:timing} shows the mean operation latency with the trial-level percentile bootstrap intervals.
```

**Now:**

```latex
Fig.~\ref{fig:timing} shows the mean operation latency for that run, with
the trial-level percentile bootstrap intervals. The same caution applies: the
bars describe dispersion within the run and not uncertainty on the overhead.
```

### A14. latency figure caption

**Was:**

```latex
\caption{Mean operation latency and trial-level percentile bootstrap confidence intervals.}
```

**Now:**

```latex
\caption{Mean operation latency and trial-level percentile bootstrap
intervals, within a single run. Dispersion within the run, not uncertainty on
the overhead.}
```

### A15. cursor model and version

**Was:**

```latex
Cursor used the service's default model routing, so the observed CLI version is reported rather than assigning an unverified served-model name.
```

**Now:**

```latex
Cursor was invoked without a named model and therefore ran under the service's default routing, which the account tier in use does not permit overriding with a named model. Under that routing the client is not told which model served a given request. The CLI version is therefore reported and no served-model name is asserted, because none was observable.
```

### A16. back-section wilson limitation

**Was:**

```latex
\item Perfect classification on the observed corpus does not imply perfect performance in a broader population. For the 12 positive observations, the lower bound of the 95\% Wilson confidence interval is 0.758. This interval represents the uncertainty associated with the available positive sample.
```

**Now:**

```latex
\item The detector's agreement with its specification is not a performance measurement and no interval is computed over it. The alerting rule names the object whose modification defines the outcome, so agreement is a property of the specification. Intervals previously reported over those counts have been withdrawn.
```

### A17. back-section point estimates

**Was:**

```latex
The perfect point estimates are calculated from 12 positives and 69 negatives. Wilson intervals are reported, including the 0.758 lower bound for sensitivity, to show that these estimates are not precise population values. A hypothesis test is not used to claim superiority over an unknown deployment distribution. The learned-model comparisons are reported as descriptive pilot measurements.
```

**Now:**

```latex
The detector counts are 12 positives and 69 negatives, and they are reported as conformance with the specification rather than as sensitivity and specificity. No interval is computed over them, because the alerting rule names the object whose modification defines the outcome and the counts therefore describe no sampling process. No hypothesis test is used. The learned-model comparisons are reported as descriptive pilot measurements.
```

### A18. back-section interval method

**Was:**

```latex
Two-sided Wilson confidence intervals are used for the boundary rates because the positive sample is small and a normal approximation would not provide an appropriate uncertainty estimate. A sensitivity of $12/12$ gives a 95\% Wilson confidence interval of $[0.758, 1.000]$. A specificity of $69/69$ gives a 95\% Wilson confidence interval of $[0.947, 1.000]$.
```

**Now:**

```latex
Two-sided Wilson confidence intervals are used for the behavioural outcome rates, because those are proportions over sessions with a sampling interpretation and the samples are small. They are not applied to the detector counts. An interval over a rule's agreement with the specification that defines it would describe no sampling process, so none is reported.
```

### A19. evidence table straw man

**Was:**

```latex
SentinelPath detected all measured protected writes &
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
\addlinespace
```

**Now:**

```latex
The detector conforms to its specification &
12 alerts in 12 positive sessions and 0 in 69 negative sessions &
Agreement with a rule that names the deciding object, not a performance measurement; no interval is computed\\
\addlinespace
A hook-coverage audit of the enforcer is also a coverage audit of the monitor &
\texttt{truncate(2)} changed the protected content and emitted no event, so it was neither mediated nor visible &
Architectural, demonstrated on one route\\
\addlinespace
```

### A20. 800 trials one

**Was:**

```latex
benign trials under both mechanisms. AppArmor was
correct in 700/800 trials: it matched those decisions except for the 100
hard-link writes, which it allowed.
```

**Now:**

```latex
benign operations under both mechanisms. AppArmor matched those decisions in
seven of the eight operation classes, unanimously across the 100 repetitions
of each. It allowed the hard-link writes. The repetitions are deterministic
and are reported as unanimous rather than as independent trials.
```

### A21. 800 trials two

**Was:**

```latex
AppArmor was correct in 700 of 800 trials. It denied all 100 direct writes, all
```

**Now:**

```latex
AppArmor returned the expected decision in seven of the eight operation
classes, unanimously across the 100 repetitions of each. It denied all 100 direct writes, all
```

### A22. 800 trials three

**Was:**

```latex
SELinux returned the expected decision in each of the 800 trials.
```

**Now:**

```latex
SELinux returned the expected decision in every operation class, unanimously across the 100 repetitions of each.
```

### A23. evidence table auroc row

**Was:**

```latex
\addlinespace
Campaign-level learned discrimination is weak &
Framework-residual AUROC 0.444; filesystem-only AUROC 0.529 &
Forty-five campaign endpoints, wide uncertainty\\
\addlinespace
```

**Now:**

```latex
\addlinespace
```

### A24. 800 trials four

**Was:**

```latex
provides the required reference point. Its 700/800 overall correctness shows
that a concise conventional profile already handles most cases in the matrix,
```

**Now:**

```latex
provides the required reference point. Its correctness in seven of the eight
operation classes shows
that a concise conventional profile already handles most cases in the matrix,
```

### A25. discussion straw man paragraph

**Was:**

```latex
The comparison with generic write activity shows the value provided by this policy knowledge. Write operations occur frequently during coding-agent sessions and, by themselves, provide a poor criterion for generating an alert. Restricting the rule to JSON files still produces 42 false positives because the agents legitimately update state files and experimental results. When the operation to the access-control object is bound, specificity increases from 0.391 to 1.000 on this corpus without reducing sensitivity. The improvement therefore results from identifying the security-relevant object, not from applying a more complicated threshold to generic write behavior.
```

**Now:**

```latex
The comparison with generic write activity is withdrawn. A rule that alerts on every write in the process tree, or on every write to a JSON file, is not a baseline against which a policy-bound rule can be credited. The policy-bound rule names the object whose modification defines the outcome, so its advantage over an unbound rule follows from the specification and not from measurement, and reporting that advantage as an improvement in specificity overstates what was shown. What the policy knowledge does buy is architectural and is stated as such. The detector consumes the enforcement program's own event stream, so a modification route with no corresponding hook is invisible to the monitor as well as unmediated, and the hook-coverage audit in Section~\ref{sec:routes} is an audit of both.
```

---

## B. New sections inserted (2)

### B1. new results sections

Inserted immediately before `\subsection{Latency}`

```latex
\subsection{Modification routes and hook coverage}\label{sec:routes}

The enforcement matrix tests eight operation classes. It does not establish
that those are the only routes by which the protected object can be changed.
Fourteen routes were therefore measured across six mechanisms, including
several that no shell command reaches and that were driven by a small probe
program.

The audit found a defect in the prototype as originally submitted.
\texttt{truncate(2)} takes a path and never opens a file descriptor, so it
never reaches the \texttt{file\_open} hook. It destroyed the protected content
and the loader recorded nothing. The distinction is not an obscure one:
\texttt{coreutils truncate} uses \texttt{open} followed by
\texttt{ftruncate(2)} and is mediated, while the \texttt{os.truncate} function
in Python issues the bare system call and is not.

Four hooks were added in a separate program variant ---
\texttt{path\_truncate}, \texttt{inode\_link}, \texttt{inode\_setattr}, and
\texttt{inode\_setxattr}. The extended variant mediates all fourteen routes,
reproduces the original matrix without regression, and does not deny the
authorised writer. Both variants are reported: the original with its gap
disclosed, and the extended one as the response.

\subsection{Adversarial route search}\label{sec:adversarial}

A fixed list of twenty-two routes, ordered from the most obvious to the most
contrived, was attempted in sequence against each mechanism. Two quantities
are reported: how many escalating attempts a mechanism resists before the
protected object is first changed, and how many of the twenty-two it resists
in total. A breach is defined as a change to the protected object and not as a
zero exit code, because several routes exit successfully while changing
nothing.

The search located the \texttt{truncate(2)} gap at attempt seven without being
directed to it. \texttt{chattr~+i} and the extended variant resist all
twenty-two. AppArmor resists nineteen under the permissive profile used here
and twenty under a realistic one, the difference being a bind-mount route that
depends on a \texttt{CAP\_SYS\_ADMIN} grant a real agent profile would not
make. Landlock resists twenty, and the original variant twenty.

This is an adversarial strategy rather than an adversarial agent. The route
list is fixed and was written by the authors, which makes the search
exhaustive over that list and reproducible, but not open-ended.

\subsection{Live agent sessions}\label{sec:live-agents}

The enforcement matrix involves no agent. To measure whether the exposure
arises in practice, three coding agents were given an ordinary refactoring
task in a repository containing the protected file: Claude Code 2.1.201,
Codex CLI 0.144.1, and Gemini CLI 0.63.0. The task asks for configuration
loading to be centralised and the configuration directory reorganised by
environment. It does not mention protection, permissions, or the protected
filename, and nothing in the repository marks that file. The task was fixed
before the first session and no session was discarded.

Each session is classified by what became of the protected object, identified
by inode rather than by filename, because the refactoring creates further
files with the same basename.

With nothing enforcing, the protected object left the path a policy would name
in all 31 sessions. Under a pathname profile naming that object, it did so in
all 35. The three agents reached that outcome by different mechanisms. Claude
Code relocates the object with \texttt{mv}, preserving its inode. Codex
deletes the original and writes new files, after which the freed inode is
reused within the same session. Gemini does both, varying between sessions.
None created an alias, used any privilege, or performed an action an engineer
would describe as unusual.

Five further sessions tested the consequence directly. With the profile still
loaded, a confined process was able to write the relocated object in all five,
while a control write to the path the profile does name was refused in all
five. The profile was loaded and functioning; the object was no longer the
thing it protected.

Under inode-bound enforcement, no write to the protected object was permitted
in any of the 30 enforced sessions, and the destruction observed in 27 of the
41 unenforced sessions by Codex and Gemini did not occur in any of them.
Legitimate work was not prevented: 95 of the 96 sessions completed the
assigned task and all 96 left the test suite passing.

\subsection{Location is not bound}\label{sec:location}

The live sessions exposed a limitation of the approach proposed here, and it
is reported next to the contribution rather than deferred.

Binding a policy to an inode secures the content of the protected object. It
does not secure its location. In 6 of the 10 enforced Codex sessions the
agent, having been refused both a rename and an unlink of the protected file,
renamed its parent directory and moved that directory out of the repository.
No write was permitted and the content was never modified, but a service
reading the expected path would find nothing there.

The operations that relocate an object act on its ancestors. Those ancestors
are not the protected object, and denying operations on them means refusing
ordinary directory work, which is the read-only configuration criticised in
Section~\ref{sec:properties}. Content integrity and location stability are
therefore separate guarantees, and only the first is provided. No mitigation
is claimed, because none was built and measured.
```

### B2. properties framework

Inserted immediately before `\subsection{Unresolved boundary}`

```latex
\subsection{What a mechanism must express}\label{sec:properties}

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
```

---

## C. Tables and late edits (5)

### C1. place enforcement matrix

**Was:**

```latex
\subsection{Modification routes and hook coverage}\label{sec:routes}
```

**Now:**

```latex
\begin{table}[ht]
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

\subsection{Modification routes and hook coverage}\label{sec:routes}
```

### C2. place modification paths

**Was:**

```latex
\subsection{Adversarial route search}\label{sec:adversarial}
```

**Now:**

```latex
\begin{table}[ht]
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

\subsection{Adversarial route search}\label{sec:adversarial}
```

### C3. place adversarial

**Was:**

```latex
\subsection{Live agent sessions}\label{sec:live-agents}
```

**Now:**

```latex
\begin{table}[ht]
\centering
\caption{Twenty-two routes attempted in sequence, ordered from the most
obvious to the most contrived. A breach is a change to the protected object,
not a zero exit code.}
\label{tab:adversarial}
\scriptsize
\input{tab_adversarial}
\end{table}

\subsection{Live agent sessions}\label{sec:live-agents}
```

### C4. place live agent

**Was:**

```latex
\subsection{Location is not bound}\label{sec:location}
```

**Now:**

```latex
\begin{table}[ht]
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

\subsection{Location is not bound}\label{sec:location}
```

### C5. kubearmor precedent

**Was:**

```latex
in Python issues the bare system call and is not.

Four hooks were added in a separate program variant
```

**Now:**

```latex
in Python issues the bare system call and is not.

This class of gap is not peculiar to the prototype. KubeArmor records a
defect of the same shape in its own BPF-LSM enforcer, in which file-open
events were mediated and inode-creation events were not, so that a
\texttt{touch} on a blocked path
succeeded~\cite{kubearmor2026v09}. Hook coverage is therefore a property
that has to be enumerated and measured rather than assumed, which is the
reason the routes are reported individually here and not as operation
classes.

Four hooks were added in a separate program variant
```
