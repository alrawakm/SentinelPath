#!/usr/bin/env python3
"""Second batch of manuscript edits: enforcement results, overhead, and the
new sections. Imported by revise_manuscript.py so both outputs stay in step.
"""

EDITS2 = []
INSERTS2 = []


def edit(label, old, new):
    EDITS2.append((label, old, new))


def insert_before(label, anchor, text):
    INSERTS2.append((label, anchor, text))


# --- overhead: the interval correction ------------------------------------
edit("overhead paired ratios",
r"""For writes to an unrelated object, the monitored condition required an average of 6.663 microseconds per operation, compared with 6.349 microseconds for the corresponding baseline condition. Dividing these two condition means gives an overhead of 4.93\%. The prespecified analysis used a different calculation. The overhead was first calculated separately within each matched pair of trials, after which the 30 paired ratios were averaged. This calculation produced a mean overhead of 6.12\%, with a 95\% bootstrap confidence interval of [0.65\%, 11.98\%].""",
r"""The originally reported intervals were computed by bootstrapping the 30 trials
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
uncertainty on the overhead.""")

edit("overhead authorised write",
r"""The protected-read condition remained close to the baseline-read condition. Its mean paired-trial overhead was 3.23\%, with a 95\% bootstrap confidence interval of [-2.76\%, 9.35\%]. An authorized write to the protected inode produced a higher mean overhead of 96.98\%, with a 95\% bootstrap confidence interval of [72.74\%, 123.12\%]. This operation passes through the audited authorization path and generates a decision event, which accounts for most of the measured increase. A denied write completed 27.78\% faster than a successful baseline write because the operation was rejected before performing storage I/O. This result is caused by early termination and is not interpreted as a negative enforcement cost.""",
r"""The protected-read condition remained close to its baseline, with a median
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
shorter code path.""")

# --- environment: matched hardware ----------------------------------------
edit("matched environment",
r"""The online prototype was compiled as a CO-RE BPF object and loaded on Linux
6.18.33.2-microsoft-standard-WSL2 with the BPF LSM enabled.""",
r"""Every mechanism reported in this section was measured on one machine, one
kernel, and one filesystem. The earlier SELinux comparison was executed on a
separate host and is superseded; the matched measurement is reported in
Section~\ref{sec:selinux-method}.

The online prototype was compiled as a CO-RE BPF object and loaded on Linux
6.18.58.1-microsoft-standard-WSL2 with the BPF LSM enabled.""")

# --- new sections before the latency subsection ---------------------------
insert_before("new results sections", r"\subsection{Latency}",
r"""\subsection{Modification routes and hook coverage}\label{sec:routes}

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

""")
