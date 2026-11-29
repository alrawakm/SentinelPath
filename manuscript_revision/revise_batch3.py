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
across eight independent runs. No interval is computed within a run: the
dominant variance is between runs, not within them.}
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
