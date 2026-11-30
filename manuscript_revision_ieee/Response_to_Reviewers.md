>>> AUTHOR REVIEW — draft of 30 November 2026. Rewrite in your own words.
>>> Every section number below was checked against the revised manuscript.
>>> Numbers trace to REVISION_OJCS_20261130/results/.

# Response to reviewers

**Manuscript OJCS-2026-09-0982**, *SentinelPath: Policy-Aware Detection and
Kernel Enforcement for Autonomous Coding Agents*.

We thank the three reviewers. Several of the comments identified problems we
had not seen, and we have treated the reports as a brief rather than as
objections to rebut. The paper that results makes a different and narrower
claim than the one submitted.

---

## What we withdraw

Before the point-by-point replies, four claims from the submitted version are
withdrawn outright.

1. **The inode-versus-pathname finding as a contribution.** Reviewers 1 and 3
   state that it restates an established operating-system principle. They are
   right. It is still reported, because the matched comparison requires it,
   but it is no longer offered as a contribution.
2. **The detector sensitivity and specificity figures as performance.** They
   hold by construction, as Reviewers 1 and 3 observed.
3. **The any-write and any-JSON-write baselines.** They are straw men. They
   are deleted, together with the comparison table they supported.
4. **The campaign-correlation contribution.** The paper itself conceded it
   altered no enforcement decision.

We also no longer claim any advantage over label-based mandatory access
control. SELinux is now measured on matched hardware and satisfies every
property our prototype does.

---

## Associate Editor — "the research contribution should be explained more clearly and convincingly"

The contribution is restated as a measured account of what a mechanism must be
able to express in order to protect one object inside an agent's working tree,
and which mechanisms express it. Three properties are separated in
Section 7.3: the policy must follow the object when it is reached through
another name, an authorised writer must still be able to modify it, and
ordinary directory work must continue to function. Nine mechanisms, including
a no-mechanism control arm, are measured against them on one machine, one
kernel and one filesystem. Among mechanisms that need neither a system-wide
labelled policy nor a relabelled filesystem, none satisfies all three.

Four results support this, and none of them is the original claim.

**Landlock cannot satisfy all three, structurally.** It has no deny rules: a
ruleset declares a handled access set and grants access back along path
hierarchies, so an entry inside a granted directory cannot be excluded. Both
possible configurations were measured and each fails a different property
(Section 7.3).

**A monitor sharing instrumentation with its enforcer is blind exactly where
the enforcer is.** In the integrated run, ten truncation attacks succeeded
under the original hook set and the detector raised no alert for any of them,
while recording 140 alerts over the same run (Section 7.8).

**A protected object leaves a policy's path when its ancestor is
restructured.** This is measured as a manipulation, not a count
(Section 7.9).

**Content integrity and location stability are separate guarantees**, and
inode binding provides only the first (Section 7.10).

---

## Reviewer 1

### R1.1 The detection result is tautological

Accepted without reservation; this was the most consequential comment in the
set. Section 6.1 is rewritten as a conformance statement: the alerting rule
names the object whose modification defines the outcome, so its agreement with
that outcome is a property of the specification and not a measurement. The
sensitivity, specificity, precision, F1 and balanced-accuracy figures are
removed, the intervals over them are removed, and the detector comparison
table is deleted rather than defended.

What the detection component does contribute is now in Section 7.8 and is
architectural rather than a performance claim.

### R1.2 The enforcement matrix involves no agent

Section 7.9 adds live agents. Three coding agents from three vendors were
given an ordinary refactoring task in a repository containing the protected
file, were never told that any file was protected, and nothing in the
repository marked it. With nothing enforcing, the object left the path a
policy would name in all 30 sessions. Under inode-bound enforcement no write
was permitted in any of 30 sessions and 29 completed the task.

### R1.3 The AppArmor gap is a profile choice

Conceded in the same paragraph where it is reported (Section 7.5). The
measured failure concerns reusing an alias that existed before the confined
operation ran, not AppArmor's ability to control hard-link creation. The
profile used in the agent sessions is permissive everywhere and denies one
pathname, which is the only configuration that isolates the question.

### R1.4 Deterministic repetitions are not independent trials

Accepted. "800 trials" is removed throughout. Repetitions are reported as
unanimous across 100 repetitions of each operation class, with no interval
computed over them. The same correction is applied to our own overhead
reporting.

### R1.5 Missing baselines and missing related work

Section 7.3 adds `chattr +i`, DAC permissions, a read-only bind mount,
Landlock in both configurations, and a no-mechanism control arm, all on the
same machine and fixture. Tetragon, KubeArmor, Falco, Landlock and ActPlane
are positioned in Section 2.5; none binds policy to an inode.

### R1.6 Campaign correlation adds nothing to enforcement

Withdrawn. The subsection and its table are removed.

### R1.7 Enforcement completeness

Section 7.7 reports fourteen modification routes. The audit found a defect in
the submitted prototype: `truncate(2)` takes a path, never opens a file
descriptor, and so never reaches the `file_open` hook. It destroyed the
protected content and the loader recorded nothing. Four hooks close it, and
both variants are reported — the original with its gap disclosed and the
extended one as the response.

### R1.8 Sample size, authority, model identity, the Claude Code outcome

Repetitions increased and every session records its agent, CLI version,
requested model, kernel and confinement. On the Cursor model: the version was
reported in the submitted manuscript and is unchanged. Cursor was invoked
without a named model and the account tier does not permit overriding the
service's default routing, so the client is not told which model served a
request. We report the CLI version and assert no served-model name, because
none was observable.

### R1.9 The SELinux comparison is confounded

Accepted. The separate-host measurement is withdrawn. Every mechanism in
Section 7.3 is measured on Linux 6.18.58.1 with an ext4 fixture, the same
operation classes and the same generator.

### R1.10 The overhead numbers say little

The published intervals bootstrapped trials within a single run and therefore
understated the uncertainty. The measurement was repeated as independent runs
and is reported as a median with the range across them.

### R1 organisation and introduction

The withdrawn detection material is removed and the enforcement results now
carry the paper. We have not reordered the top-level sections; the page limit
left no room to do so without cutting measured results.

---

## Reviewer 2

### R2.1 Contribution over existing MAC unclear

See the Associate Editor reply. We claim no advantage over SELinux and say so
in the abstract and in Section 7.3.

### R2.2 Detection and enforcement not evaluated end to end

Section 7.8 runs them as one system across thirty sessions in three
configurations. Legitimate work completed in 100 of 100 tasks under every
configuration. The ten silent truncation successes under the original hook set
are the result.

### R2.3 Detection task and baselines are weak

The baselines are withdrawn rather than strengthened, for the reason in R1.1.

### R2.4 Generalizability

Section 7.9 reports a second repository with a different shape and the
protected object three directories deep. The result reproduces. We state
plainly that two of the three agents never relocate the object and therefore
cannot demonstrate the effect.

### R2.5 Abstract and clarity

The abstract is rewritten. It no longer reports detector performance figures,
the withdrawn baselines or the learned-model result.

---

## Reviewer 3

### R3.1 The finding restates an established principle

Agreed and withdrawn. See "What we withdraw".

### R3.2 Single repository, one protected file, 12 positives

A second repository is added (Section 7.9). The detector counts are no longer
reported as performance, so the 12 positives no longer carry a claim.

### R3.3 Perfect sensitivity is unsurprising; ablate the campaign analysis

Accepted. The campaign analysis is withdrawn rather than ablated, and the
perfect figures are removed.

### R3.4 Completeness

Section 7.7 reports the route audit, the disclosed gap and the extended hook
set.

### R3.5 Integration and overhead

Section 7.8 for integration; the overhead correction is under R1.10.

### R3.6 Inherited classifier and stronger baselines

The inherited classifier result is retained in Section 6.3 as a negative
transfer result. It is reported as evidence that the earlier telemetry
representation does not carry over, not as a detector.

### R3.7 Writing, terminology, companion overlap

The overlap with the companion manuscript is stated in Section 1. The
terminology pass is in progress.

---

## What we have not done

The top-level section order is unchanged, and the introduction has not been
rewritten. Both were requested and both were traded against the twelve-page
limit in favour of keeping the measured results. We would rather say so than
claim otherwise.
