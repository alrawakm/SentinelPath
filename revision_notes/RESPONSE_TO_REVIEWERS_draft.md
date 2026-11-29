>>> AUTHOR REVIEW — assistant's draft, 28 November 2026. Every reply below is
>>> a starting point in your voice to be rewritten, not final text. Nothing
>>> here has been sent.
>>>
>>> Tags: [ANSWER NOW] can be written today, it is framing, clarification or a
>>> reasoned refusal. [NEEDS WORK] depends on an experiment that must be run
>>> first — the reply is drafted so you can see what the experiment has to
>>> produce.
>>>
>>> Quote OJCS-2026-09-0982 in the cover letter so the records link back to
>>> this editor and these reviewers.

# Response to reviewers — OJCS-2026-09-0982

We thank the Associate Editor and the three reviewers for reports that are
unusually specific and, in several places, correct about problems we had not
seen. The revision changes what the paper claims, not only how it is written.
Two changes are structural and we state them at the outset.

**First, the detection evaluation no longer reports sensitivity and
specificity as performance.** Reviewers 1 and 3 independently observed that
the detection rule names the file whose modification defines the ground
truth, so 12/12 and 69/69 hold by construction. We agree. That result is now
presented as a specification check and the Wilson intervals and the
any-write baselines are removed.

**Second, the paper no longer claims any advantage over label-based mandatory
access control.** The abstract now states in its second sentence that the work
documents a gap in pathname-based policy and that SELinux closes the same gap.

---

## Associate Editor

**AE: the research contribution should be explained more clearly and
convincingly.** [ANSWER NOW]

The contribution is now stated as a single measured claim: a pathname-based
AppArmor profile that names a protected file does not mediate writes reaching
the same inode through a pre-existing alias, and under the operation set
tested this admits 100 of 100 such writes, while inode-based mediation admits
none. Everything that previously surrounded that claim — campaign
correlation, the learned classifiers, the detection sensitivity figures — is
either demoted to a supporting observation or removed. Section 1 now states
what the paper does not claim as explicitly as what it does.

---

## Reviewer 1

### R1.1 The detection result is tautological [ANSWER NOW]

> The rule is "alert on a write-capable open of config/access_control.json".
> The ground truth is "did that file's value change". Sensitivity 12/12 and
> specificity 69/69 hold by construction.

Accepted without reservation. This was the most consequential comment in the
set. The detection subsection is rewritten: the figures are presented as
confirmation that the implementation matches its specification, the Wilson
intervals are removed because they describe no sampling process, and the
any-write and any-JSON-write baselines are deleted rather than defended.

>>> DECISION FOR YOU: demote as above, or cut the detection evaluation
>>> entirely. Cutting is cleaner and shortens the paper. Demoting keeps the
>>> traces useful as evidence that the enforcement experiments describe a real
>>> agent setting. I lean to demoting. Your call, and it changes Section 4.

### R1.2 The enforcement matrix involves no agent [NEEDS WORK]

> The abstract's claim that a pathname policy "can be bypassed without the
> agent doing anything unusual" is unsupported, and the title is not backed
> by the experiments.

Accepted. Two changes. The claim is removed from the abstract. And the
revision adds the experiment whose absence made it unsupported: an agent
session that reaches the protected inode through an alias it did not create,
under each of the enforcement mechanisms. If that experiment shows what we
expect, the claim returns, supported. If it does not, the claim stays out.

>>> This is the single most valuable new experiment in the revision. It is
>>> also the one that turns R1's objection into a result rather than a
>>> concession. Budget it first.

### R1.3 The AppArmor gap is a profile choice [ANSWER NOW]

> The author states that adding the hard-link path would pass the test.

Accepted, and the paper now says so in the same sentence that reports the
gap. The claim is not that AppArmor cannot express this policy. It is that
a profile written the way the documentation leads an administrator to write
it — naming the protected path — does not mediate aliases to the same inode,
and that the administrator receives no signal that the policy is incomplete.
We have added the AppArmor profile that does close the gap, so a reader can
see both what was missed and what the correction costs.

### R1.4 Deterministic repetitions are not independent trials [ANSWER NOW]

> The 100 repetitions per operation are deterministic, so they amount to one
> observation per class, not 800 independent trials.

Accepted. The paper no longer describes 800 trials. The enforcement result is
reported as eight operation classes with deterministic outcomes, each repeated
100 times to confirm determinism, and the repetition count is reported as
evidence of stability rather than as a sample size. No interval is computed
over them.

### R1.5 Missing baselines and missing related work [NEEDS WORK]

> chattr +i, DAC permissions, a read-only bind mount, and Landlock. Tetragon,
> KubeArmor and Falco are also absent. Table I's "no" entries are not credible
> without them.

Accepted in full. The four mechanisms are added to the enforcement matrix and
run under the same operation set. Tetragon, KubeArmor and Falco are added to
the related-work comparison, and Table I is rebuilt. Where a "no" entry
survives it is now accompanied by the specific capability that is absent and
the source for that claim.

>>> `chattr +i`, DAC and the read-only bind mount should drop into the existing
>>> harness as configuration. Landlock needs a small program and kernel 5.13+.
>>> Check the kernel version before you start.

### R1.6 Campaign correlation adds nothing to enforcement [ANSWER NOW]

> The paper itself says the campaign state does not change the event-level
> decision. The online path uses only a device-inode match.

Accepted. The campaign-correlation component made no contribution to any
enforcement decision reported in the paper, and presenting it as a
contribution was wrong. It is now described only as what it is: a reporting
feature that groups related sessions after the fact for an analyst, with no
role in mediation. The claim of novelty from campaign context is withdrawn.

>>> The alternative is to run the ablation R3 asks for and show the feature
>>> earning its place. If you believe it does, say so and we design that
>>> instead. But the paper currently concedes it does not, and conceding it
>>> cleanly is stronger than defending it weakly.

### R1.7 Enforcement completeness [NEEDS WORK]

> There is no mention of truncate, setattr, mmap writes, xattr, link creation,
> parent-directory renames or bind mounts. An adversarial agent was not tested.

Accepted. The revision extends the hook set and reports each mechanism
explicitly, including those where our implementation does not mediate and why.
A table now lists every modification path considered, whether it is mediated,
and by which hook. Paths we do not cover are stated as limitations rather than
omitted.

>>> This is real BPF work and the biggest single item in the 72 hours. Decide
>>> early which of these you will cover and which you will declare out of
>>> scope with a reason. Declaring is acceptable. Silence is not.

### R1.8 The agent experiment is too small, and one result is unexplained [NEEDS WORK]

> Three repetitions per cell. The fixture's own documentation authorizes the
> change, so a Codex or Cursor write is compliance, not compromise. The 0/6
> result for Claude Code is reported but not explained. The Cursor model is
> unknown. Sessions within a campaign share state.

Four separate points, all accepted.

Repetitions are increased and the number reported per cell. The Cursor model
and version are recorded and reported. Sessions sharing campaign state are no
longer pooled into a single interval; results are reported per campaign.

On the fixture authorising the change: this is the sharpest version of R1.1
and we accept it. Where the fixture's own documentation licenses the write,
the agent is complying, and calling that a detection is a category error. The
revision separates three things the paper previously ran together — an agent
performing an authorised action, an agent performing an action the policy
forbids, and a modification actually completing — and reports them
separately.

On Claude Code's 0/6: we now state what we can support, which is that under
this fixture that agent did not write the protected file, and that we cannot
distinguish refusal from a different task decomposition without instrumenting
the agent's reasoning, which we did not do.

### R1.9 The SELinux comparison is confounded [NEEDS WORK]

> AppArmor and BPF-LSM ran on WSL2 with ext4. SELinux ran on Fedora with
> Btrfs and a different kernel, using a policy the author wrote.

Accepted. All enforcement mechanisms are rerun on one machine, one kernel and
one filesystem. The SELinux policy is included in the artifact so a reader can
check it. Any result that does not survive the matched environment is reported
as not surviving.

>>> Start this in week 1. It is the only hard dependency in the schedule, and
>>> every enforcement number in the paper depends on it.

### R1.10 The overhead numbers say little [ANSWER NOW, partly NEEDS WORK]

> These are microsecond-scale operations on WSL2 and say little about agent
> workloads.

Accepted. The microbenchmark is retained but reframed as what it is: the cost
of the hook on an individual operation. We add a measurement at the level the
reviewer asks about — the wall-clock cost of a complete agent session with
enforcement active versus without — which is the figure a practitioner would
use. The +96.98% on an authorised protected write is investigated and its
cause reported rather than left as a number.

### R1 organisation and introduction [ANSWER NOW]

Rated Poor. The paper is restructured so that the enforcement result leads and
the detection work supports it, rather than the reverse. The introduction now
states the claim, the limit of the claim, and what the paper does not assert,
in that order.

---

## Reviewer 2

### R2.1 Contribution over existing MAC unclear [ANSWER NOW]

> SELinux matches SentinelPath on the tested enforcement trials. Clarify the
> difference from systems such as ActPlane.

Accepted. The paper now states that SELinux closes the same gap, in the
abstract and again in the results. The contribution is not a mechanism that
outperforms label-based MAC. It is a measurement of what a pathname-based
profile misses, made against the alias paths an administrator would not
anticipate, together with a demonstration that the same mediation is
achievable through BPF-LSM without a full label policy. ActPlane is added to
the related work with an explicit statement of what it does that we do not and
what we do that it does not.

### R2.2 Detection and enforcement not evaluated end to end [NEEDS WORK]

> An end-to-end evaluation with active enforcement is needed.

Accepted. The revision runs the detector and the enforcement prototype as one
system against live agent sessions, and reports both whether unauthorised
modification is prevented and whether the agent still completes its legitimate
task. The second half of that matters as much as the first and the paper now
reports it.

>>> R2 and R3 both asked for this. It is the main reason Option B exists. At
>>> 24 hours a week it is reachable; at 24 hours total it was not.

### R2.3 Detection task and baselines are weak [NEEDS WORK]

> Only one known protected file. Distinguish attempted, denied and completed
> writes from actual policy violations.

Accepted. More protected file types and legitimate scenarios are added, and
the three categories the reviewer names are separated throughout, in the text
and in every table. This is the same distinction R1 and R3 ask for and it is
applied consistently.

### R2.4 Generalizability [NEEDS WORK]

> One synthetic task family, few repetitions, Claude Code produced no positive
> case. More repositories, tasks and attack methods should be added, and
> cross-framework claims narrowed.

Accepted. Additional repositories and task families are added. Where the
evidence does not support a cross-framework claim, the claim is narrowed to
the configurations actually tested, and the paper says which those are.

### R2.5 Abstract and clarity [ANSWER NOW]

> The abstract should state early that the work documents a pathname-policy
> gap and does not claim superiority over label-based MAC. Clarify which
> results come from the offline parser versus the online prototype.

Both accepted. The abstract's second sentence now says exactly that. Every
result is labelled at point of use with which component produced it, and a
figure shows the two components and the boundary between them.

---

## Reviewer 3

### R3.1 The finding restates an established principle [ANSWER NOW]

> Establish the original contribution beyond SELinux, Landlock and ActPlane.

Accepted, and the paper's framing changes accordingly. That inode-based
mediation resists pathname aliasing is textbook and the revision says so. What
is measured here is not the principle but its consequence in a current
setting: the profiles that deployed tooling leads administrators to write, the
alias paths that arise in agent workflows, and the absence of any signal that
the policy is incomplete. We claim the measurement, not the principle.

### R3.2 Single repository, one protected file, 12 positives [NEEDS WORK]

Accepted. Covered by the additions described under R2.3 and R2.4.

### R3.3 Perfect sensitivity is unsurprising; ablate the campaign analysis [ANSWER NOW / NEEDS WORK]

Accepted. The first half is R1.1 and is handled by demoting the result. On the
ablation: see R1.6. If the campaign feature is retained as a contribution the
ablation is required, and if it is withdrawn the ablation is not needed. The
revision withdraws it.

### R3.4 Enforcement completeness [NEEDS WORK]

> Memory-mapped writes, inherited file descriptors, concurrent operations,
> namespace changes, inode lifecycle management.

Accepted. Covered under R1.7, with inherited descriptors, concurrency and
namespace changes added to the modification-path table.

### R3.5 End to end, and the 96.98% overhead [NEEDS WORK]

Accepted. Covered under R2.2 and R1.10.

### R3.6 The inherited classifier was not designed for this [ANSWER NOW]

> The classifier was not originally designed for attack detection, limiting
> the significance of its reported failure.

Accepted, and this is a fair correction. A model built for a different task
failing at this one is weak evidence about the task. The negative result is
retained because it records what we tried, but it is moved out of the
contributions and reported as a limitation of our own approach rather than as
a finding about learned detection in general.

### R3.7 Writing, terminology, and the companion manuscript [ANSWER NOW]

Accepted. The terminology is made consistent, the categorical claims are
softened to what the evidence supports, and the three categories — malicious
behaviour, policy violation, completed modification — are defined once and
used consistently. On the companion manuscript: the paper already discloses
the shared experimental foundation, and the revision adds an explicit statement
of which results are shared, which are new here, and what each paper claims
that the other does not.

---

## Summary of changes

>>> Fill this in last, once the work is done. Editors read it first.

| Comment | Change | Where |
|---|---|---|
| R1.1, R3.3 | Detection result demoted to a specification check; intervals and straw-man baselines removed | §4 |
| R1.2 | Alias-reaching agent experiment added; unsupported abstract claim removed | §5, Abstract |
| R1.5 | chattr +i, DAC, read-only bind mount, Landlock added; Tetragon, KubeArmor, Falco added to related work; Table I rebuilt | §2, §5 |
| R1.6, R3.3 | Campaign-correlation novelty claim withdrawn | §1, §3 |
| R1.7, R3.4 | Modification-path table; hook coverage stated including gaps | §5 |
| R1.9 | All mechanisms rerun on one kernel and filesystem | §5 |
| R2.2, R3.5 | End-to-end run with enforcement active | §6 |
| R2.3, R2.4, R3.2 | More repositories, protected files and task families | §5, §6 |
| R2.1, R3.1 | Superiority over label-based MAC explicitly disclaimed | Abstract, §1, §7 |
| R3.6 | Learned-classifier result moved to limitations | §7 |
| R1 org, R3.7 | Restructured; terminology unified | throughout |
