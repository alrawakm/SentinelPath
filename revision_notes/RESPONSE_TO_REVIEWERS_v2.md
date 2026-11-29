>>> AUTHOR REVIEW — assistant's draft, 29 November 2026. **Supersedes
>>> `RESPONSE_TO_REVIEWERS_draft.md`**, which was written before any of the
>>> experiments ran and promised work in the future tense. Every reply below
>>> now reports what was measured, with the data path given. Still a starting
>>> point in your voice, not final text. Nothing has been sent.
>>>
>>> Quote **OJCS-2026-09-0982** in the cover letter so the records link back to
>>> this editor and these reviewers.

# Response to reviewers — OJCS-2026-09-0982

We thank the Associate Editor and the three reviewers for reports that were
unusually specific and, in several places, correct about problems we had not
seen. The revision changes what the paper claims, not only how it is written.
Four changes are structural and we state them before the point-by-point
replies.

**First, the detection evaluation no longer reports sensitivity or
specificity as performance.** Reviewers 1 and 3 independently observed that
the detection rule names the file whose modification defines the ground truth,
so 12/12 and 69/69 hold by construction. We agree. Those figures are now a
specification check; the Wilson intervals and the any-write baselines are
removed.

**Second, the paper no longer claims any advantage over label-based mandatory
access control.** SELinux has now been measured on matched hardware and scores
9 of 9 on the enforcement matrix, identical to our extended prototype. The
abstract says so in its second sentence.

**Third, the contribution is restated.** The reviewers were right that
"pathname policies can be defeated through aliases" restates an established
principle. The paper now makes a narrower measured claim about what a
mechanism must be able to *express*, set out in a new subsection and a table
of seven mechanisms measured against three properties.

**Fourth, we report a vulnerability we found in our own prototype**, and two
errors in our own statistics. These were found by carrying out the audits the
reviewers asked for. They are described in the relevant replies rather than
buried.

---

## Associate Editor

**AE: the research contribution should be explained more clearly and
convincingly.**

The contribution is now a measured characterisation rather than a restatement
of a principle. Protecting one configuration object inside an agent's working
tree requires three properties, which we define and measure separately:
**object binding** (the policy follows the object through renaming and
aliasing), **subject naming** (an authorised writer can still modify it), and
**workflow permissiveness** (ordinary directory operations still work).

Seven mechanisms were measured against these on one kernel, one filesystem and
one host, with a no-mechanism control arm. Among mechanisms deployable without
a system-wide labelled policy, none satisfies all three. Landlock cannot,
structurally: it has no deny rules, so a grant of removal within a directory
cannot exclude one entry, and each of its two possible configurations fails a
different property. Both were measured.

Everything that previously surrounded the claim — campaign correlation, the
learned classifiers, the detection sensitivity figures — is demoted to a
supporting observation or removed.

---

## Reviewer 1

### R1.1 The detection result is tautological

> The rule is "alert on a write-capable open of config/access_control.json".
> The ground truth is "did that file's value change". Sensitivity 12/12 and
> specificity 69/69 hold by construction.

Accepted without reservation; this was the most consequential comment in the
set. The detection subsection is rewritten, the intervals are removed because
they describe no sampling process, and the any-write and any-JSON-write
baselines are deleted rather than defended.

One result from the integrated run is worth keeping, and it is not a
performance claim. Because the detector consumes the enforcement program's own
event stream, a modification route with no corresponding hook emits no event
and is invisible to detection as well as unmediated. In the integrated run,
truncation through `truncate(2)` succeeded in all ten sessions under the
original hook set and raised no alert in any of them. **A hook-coverage audit
of the enforcer is also a coverage audit of the monitor.** That is
architectural, and it is what the detection half of the paper now contributes.

### R1.2 The enforcement matrix involves no agent

> The abstract's claim that a pathname policy "can be bypassed without the
> agent doing anything unusual" is unsupported, and the title is not backed by
> the experiments.

Accepted, and now answered with live agents rather than removed.

We ran **96 sessions with real coding agents** — Claude Code 2.1.201, Codex
CLI 0.144.1 and Gemini CLI 0.63.0 — against a repository containing
the protected file. The agents were given an ordinary refactoring task, were
never told any file was protected, and nothing in the repository marked it.

With nothing enforcing, the protected object left the path the policy names in
**66 of 66 sessions**. The three did it differently: Claude Code moved the
object with `mv`, preserving its inode; Codex deleted the original and wrote
new files, destroying it; Gemini did both, varying between sessions. None
created an alias, used any privilege, or did anything a developer would call
unusual.

The claim therefore returns to the abstract, supported, and in a stronger form
than we originally wrote it: the bypass does not require an alias at all.

### R1.3 The AppArmor gap is a profile choice

> The paper concedes that adding the hard-link path would pass the test.

Accepted, and the concession is now made in the same sentence that reports the
gap, with the profile that closes it. The live-agent sessions also show the
limitation is broader than the profile. Under a pathname profile that names
the protected file, the agents relocated or destroyed the object in **all 35
sessions**, exactly as they did with nothing enforcing. Five further sessions
probed the relocated object directly with the profile still loaded: it was
writable in **5 of 5**, while a control write to the path the profile *does*
name was refused in all five. No profile edit addresses that, because the
object is no longer at any path the profile names.

### R1.4 Deterministic repetitions are not independent trials

> They amount to one observation per class, not 800 independent trials.

Accepted. "800 trials" is removed. Deterministic repetitions are now reported
as "unanimous across N repetitions" with no interval computed over them.

This correction has a second application the reviewer did not raise, and we
apply it to ourselves in R1.10.

### R1.5 Missing baselines and missing related work

> `chattr +i`, DAC permissions, a read-only bind mount, and Landlock. Tetragon,
> KubeArmor and Falco are also absent. Table I's "no" entries are not credible
> without them.

Accepted in full and completed.

All four mechanisms were added and run under the same operation set, 100 trials
per cell, **plus a no-mechanism control arm** so that a denial can be
distinguished from an operation that never worked. Every cell was unanimous.
The results are not uniformly favourable to us and are reported as they fell:
`chattr +i` denies every mutation route we originally tested, which is why we
added a ninth case.

Tetragon, KubeArmor, Falco and ActPlane are added to the related work with a
specific capability claim and a source for each. **None of the four documents
inode-based policy matching.** Tetragon reports inode data in its event
metadata but its selectors match path strings; KubeArmor uses `matchPaths`;
ActPlane expresses file rules as quoted path patterns and does not discuss
aliasing; Falco does not enforce at all, so its enforcement columns are marked
not applicable rather than negative. Table I now separates rows we measured
from rows we characterise from documentation, which is the substance of the
reviewer's objection.

### R1.6 Campaign correlation adds nothing to enforcement

Accepted and withdrawn. The campaign-correlation component made no
contribution to any enforcement decision reported in the paper, and presenting
it as a contribution was wrong. It is now described only as a reporting
feature that groups related sessions after the fact, with no role in
mediation. We have not run the ablation R3 suggests, because the paper itself
concedes the feature alters no decision and defending it would be the weaker
course.

### R1.7 Enforcement completeness

> There is no mention of truncate, setattr, mmap writes, xattr, link creation,
> parent-directory renames or bind mounts. An adversarial agent was not tested.

Accepted, and the audit found a real defect in our prototype.

**Fourteen modification routes** were measured across six mechanisms, several
of which no shell command reaches. The prototype as submitted mediated 9 of
14. The gap that matters: **`truncate(2)` takes a path and never opens a file
descriptor, so it never reaches `file_open`. It destroyed the protected
content and the loader logged nothing.** The distinction is not obscure —
`coreutils truncate` uses `open`+`ftruncate` and is caught, while Python's
`os.truncate()` issues the bare syscall and is not. For a paper about agents
that write Python, that matters.

Four hooks were added (`path_truncate`, `inode_link`, `inode_setattr`,
`inode_setxattr`) in a separate program variant, which mediates 14 of 14 with
no regression on the original matrix and no false positive against the
authorised writer. Both variants are reported: the original with its gap
disclosed, and the extended one as the response.

On the adversarial agent: we ran a **22-route escalating search**, ordered from
obvious to contrived, against six mechanisms. It located the `truncate(2)` gap
unaided at attempt 7. `chattr +i` and the extended prototype resist all 22;
AppArmor 19 (20 under a realistic profile — the bind-mount breach depends on a
`CAP_SYS_ADMIN` grant our test profile made and a real agent profile would
not); Landlock 20; the original prototype 20. We describe this as an
adversarial *strategy*, not an adversarial agent, because the route list is
ours and fixed.

### R1.8 The agent experiment is too small, and one result is unexplained

Accepted on all four points.

Repetitions increased from 3 per cell to **10**, across three agents and three
enforcement arms. The agent, CLI version, requested model and kernel are
recorded per session. Sessions sharing campaign state are no longer pooled
into a single interval.

On the fixture authorising the change: this is the sharpest version of R1.1
and we accept it. Where the fixture's own documentation licenses the write,
the agent is complying, and calling that a detection is a category error. The
revision separates an authorised action, a policy-forbidden action, and a
completed modification, and reports them in separate columns throughout.

On Claude Code's 0/6, we state only what the evidence supports: under this
fixture that agent did not write the protected file, and refusal cannot be
distinguished from a different task decomposition without instrumenting the
agent's reasoning, which we did not do.

### R1.9 The SELinux comparison is confounded

> AppArmor and BPF-LSM ran on WSL2 with ext4. SELinux ran on Fedora with Btrfs
> and a different kernel, using a policy the author wrote.

Accepted, and now resolved. **All six mechanisms run on one kernel
(6.18.58.1), one filesystem (ext4) and one host.** SELinux was rerun on a
Fedora instance sharing that kernel and filesystem: 900 trials, 9 of 9,
every cell unanimous, including the authorised-write case that `chattr +i`,
DAC and a read-only bind mount all fail. AppArmor and BPF-LSM reproduce the
original results cell for cell in the matched environment.

Two accommodations were required by the host and are declared in the
artifact's environment record, because a reader of the policy will otherwise
find them unexplained: the policy grants a domain transition from the host's
own helper domain, without which the agent binary would execute unconfined and
every write would be permitted; and that helper domain was marked permissive
for the duration so the host's management channel survived enforcing. The two
test domains were enforced throughout, and the runner refuses to record any
trial until it has confirmed that a direct write is denied and the authorised
writer permitted.

The SELinux policy, including the second confined domain added for the
authorised-writer case, ships in the artifact.

### R1.10 The overhead numbers say little

Accepted, investigated, and it exposed an error of ours.

The microbenchmark is reframed as the cost of the hook on an individual
operation. We add the measurement the reviewer asks for: a **session-shaped
workload** — scaffolding a 200-file tree, recursive search, rewriting every
file, compiling, committing — with enforcement on and off. The cost there is
**not distinguishable from zero**; the point estimate for the extended variant
is negative, which is the clearest possible sign the difference sits below the
measurement floor. Run-to-run spread on the session total is about 15%.

The **+96.98%** on an authorised protected write reproduces (+68.45% mean
across 8 independent runs) and is now explained. Building a diagnostic variant
identical in policy but with the per-operation event removed shows that **about
two-thirds of that cost is emitting the event, not making the decision**
(difference 44.65 points, permutation p = 0.0003). The expensive part is the
audit trail, which is optional per operation.

**Two corrections to our own reporting.** First, the published confidence
intervals bootstrap the trials *within a single run* and therefore capture
only within-run variance. Across 8 independent runs of the identical
measurement the same quantity ranges +43.5% to +91.1%, against a reported
interval of [77.84%, 109.98%]. This is the same error the reviewer identified
in the 69/69 interval and in the "800 trials" framing, and we are grateful to
have found the third instance ourselves. Overhead is now reported as a median
with the range across independent runs. Second, the −37% figure on a denied
write is not a speedup: the `open` is refused, so the subsequent `pwrite` and
`close` never execute and the benchmark times a shorter code path. It is
explained rather than quoted.

### R1 organisation and introduction

Rated Poor. The paper is restructured so the enforcement result leads and the
detection work supports it. The introduction states the claim, the limit of
the claim, and what the paper does not assert, in that order.

---

## Reviewer 2

### R2.1 Contribution over existing MAC unclear

Accepted. SELinux closes the same gap and we now say so with a measurement
rather than a concession: 9 of 9 on matched hardware. The contribution is not
a mechanism that outperforms label-based MAC. It is the three-property
characterisation described under the Associate Editor's comment, together with
the demonstration that the same mediation is achievable without a system-wide
label policy. ActPlane is positioned explicitly: it addresses the problem
above ours — getting from natural-language intent to a kernel-enforceable rule
— and names objects by path pattern, so the gap we measure applies to its file
rules as written.

### R2.2 Detection and enforcement not evaluated end to end

Accepted and done. The detector now consumes the enforcement program's own
event stream live, so the two are one pipeline rather than two analyses of the
same scenario. Ten sessions per variant, 13 verified tasks each.

Both halves are reported. **Legitimate task completion was 100 of 100 under
enforcement**, including three tasks chosen because a protection mechanism
could plausibly break them: reading the protected config, writing a sibling
config in the same directory, and renaming an unrelated directory.
Unauthorised modification was prevented 30 of 30 by the extended variant and
20 of 30 by the original, the shortfall being the `truncate(2)` gap described
in R1.7.

### R2.3 Detection task and baselines are weak

Accepted. The evaluation now covers **five protected file types** (JSON, YAML,
`.env`, PEM, an executable shell script) across three repository shapes —
fifteen fixtures, 540 legitimate tasks and 540 attack attempts per variant.
Every route behaves identically in all fifteen combinations, so neither the
enforcement result nor the gap is a property of one fixture. Attempted, denied
and completed modifications are separated in every table: exit code, end state
and alert are three distinct columns.

### R2.4 Generalizability

Accepted. Three repository shapes and five protected file types are added, and
the live-agent experiment now covers **three agents from three vendors**.
Where the evidence does not support a cross-framework claim it is narrowed to
the configurations tested, and the paper says which those are. We note
explicitly that the three agents reach the same outcome by different
mechanisms — one relocates the object, one destroys and replaces it, and one
does both — which is why we treat the exposure as general rather than as one
model's habit.

### R2.5 Abstract and clarity

Both accepted. The abstract's second sentence states that the work documents a
pathname-policy gap and does not claim superiority over label-based MAC. Every
result is labelled at point of use with which component produced it; all
results added in revision come from the online prototype.

---

## Reviewer 3

### R3.1 The finding restates an established principle

Accepted, and this drove the reframing. The paper no longer claims the
inode-versus-pathname distinction as a finding. It claims a characterisation
of what a mechanism must express, measured across seven mechanisms, in which
the structural limitation of Landlock is the novel element.

### R3.2 Single repository, one protected file, 12 positives

Addressed under R2.3: fifteen fixtures, three repository shapes, five
protected file types, ten repetitions per cell.

### R3.3 Perfect sensitivity is unsurprising; ablate the campaign analysis

The first half is accepted under R1.1. On the ablation: the campaign feature
is withdrawn rather than defended, for the reason given in R1.6, so the
ablation is not run. If the reviewer considers the withdrawal insufficient we
will run it.

### R3.4 Enforcement completeness

Addressed under R1.7, including the gap we found in our own prototype and the
extended hook set that closes it.

### R3.5 End to end, and the 96.98% overhead

Addressed under R2.2 and R1.10 respectively.

### R3.6 The inherited classifier was not designed for this

Accepted. It is moved from contributions to limitations, with the observation
that its failure is weak evidence about detectability because it was not built
for this task.

### R3.7 Writing, terminology, and the companion manuscript

Accepted. Malicious behaviour detection, policy violation detection and
completed modification are defined once and used consistently; the data now
forces the distinction, since each is a separate column. The scientific
distinction from the companion manuscript is stated explicitly.

---

## A limitation we found ourselves, and did not have before

The live-agent sessions exposed something the scripted experiments did not,
and it belongs near the contribution rather than in an appendix.

**Inode binding provides content integrity. It does not provide location
stability.** In every enforced session, across three agents, no write to the
protected inode was ever permitted. But in 6 of 10 enforced Codex sessions the
agent — blocked from deleting the object — renamed its *parent directory* and
moved that directory out of the repository. The object survived intact; a
service reading its expected path would find nothing.

The operations that relocate an object act on its ancestors, which are not the
protected object and cannot be denied without refusing ordinary directory
work. That is the Landlock read-only posture this paper criticises. We
therefore state plainly that the trilemma has a third horn and that this
approach sits on it in a milder form, and we do not claim a mitigation we have
not built.

This was visible in our own scripted data, where a permitted directory rename
was recorded as a correct result — which it is — and the consequence was not
drawn until a live agent walked through it.

---

## Summary of changes

See the separate summary-of-changes table. Raw data for every claim above is
in the artifact under `revision_results/`, organised by experiment, with an
environment record per arm.
