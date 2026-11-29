>>> AUTHOR REVIEW — draft for the response document and for Section 1.
>>> This is the answer to the novelty question, which is the comment most
>>> likely to decide the resubmission. Written to be checkable: every claim
>>> below names the evidence and the file it lives in.
>>>
>>> It concedes more than the original paper did. That is deliberate. The
>>> reviewers found the overclaim themselves; conceding it first is what makes
>>> the remaining claims credible.

# On novelty

## What we concede

Reviewers 1 and 3 state that the inode-versus-pathname finding restates an
established operating-system principle. **We agree, and we withdraw it as a
contribution.** That aliases defeat pathname-based policy has been understood
since hard links existed, and no quantity of additional trials makes it new.

We also withdraw three further claims the original submission made:

- that the campaign-correlation component contributed to enforcement — the
  paper itself concedes it changes no decision;
- that the detection sensitivity and specificity figures are performance
  results — they hold by construction, as Reviewers 1 and 3 observed;
- any advantage over label-based mandatory access control. SELinux has now
  been measured on matched hardware and scores 9 of 9, identical to our
  extended prototype.

The prototype is not offered as a novel enforcement primitive. BPF-LSM
mediation of file operations is well established and shipped in Tetragon,
KubeArmor and ActPlane. **Ours is an existence proof, not the contribution.**

## What we claim instead

Four results, none of which we can find in the literature, each measured
rather than argued, and each constraining how this class of problem can be
solved by anyone.

---

### 1. Landlock cannot protect an individual object and permit ordinary directory work at the same time

Landlock is the mainline kernel's unprivileged sandboxing interface and the
closest alternative that requires no system-wide policy. It has **no deny
rules**: a ruleset declares a handled access set that is denied by default,
then grants access back along path hierarchies. Protecting one file inside a
writable directory must therefore be expressed inside out, and only two
configurations exist.

- Grant the directory **read-only** and allow-list the writable siblings: the
  object is protected against every alias we tested, and an authorised writer
  outside the sandbox can still modify it — but the agent can no longer rename
  the directory. Ordinary refactoring breaks.
- Grant the directory its **ordinary manipulation rights**: refactoring works,
  and the protected file can be **deleted outright**.

Both were measured, 30 trials each, unanimous in both directions. There is no
third configuration, because Landlock rules attach to inodes and only ever add
permissions: a grant of removal within a directory cannot exclude one entry in
it.

**This is a structural limit of a widely deployed kernel feature, not a
configuration mistake.** We reconfigured Landlock twice specifically to avoid
overstating it, and both configurations are published under separate names in
the artifact so the claim can be checked rather than taken on trust.

*Evidence:* `revision_results/20261128/dir_rename/landlock*.csv`

---

### 2. A monitor that shares instrumentation with its enforcer cannot see what its enforcer cannot mediate

Our detector consumes the enforcement program's own event stream. Auditing the
hook set — which Reviewers 1 and 3 asked for — revealed that `truncate(2)`
takes a path, never opens a file descriptor, and therefore never reaches
`file_open`. In the integrated run it destroyed the protected content in **all
ten sessions and raised no alert in any of them**. The loader's log is silent
for ten successful attacks.

The general statement follows: a route with no hook emits no event, so it is
undetected as well as unmediated. **A hook-coverage audit of the enforcer is
also a coverage audit of the monitor**, and the two cannot be assured
separately when they share instrumentation.

This is architectural rather than a property of our prototype, and it bears on
any system in this class — including the three BPF-LSM enforcers above, all of
which pair enforcement with observability.

*Evidence:* `revision_results/20261128/end_to_end/`,
`extended_paths/sentinelpath.csv`

---

### 3. Autonomous coding agents remove protected objects during ordinary work, without aliasing and without adversarial intent

This is the result the original submission asserted and could not support, and
Reviewer 1 was right to reject it. It is now measured.

Three agents from three vendors — Claude Code 2.1.201, Codex CLI 0.144.1,
Gemini CLI 0.63.0 — were given an ordinary configuration-refactoring task in a
repository containing a protected file. **They were never told the file
existed, and nothing in the repository marked it.** The task does not mention
protection, permissions, or that filename.

In **66 of 66 sessions with nothing enforcing or under a pathname profile,
the protected object left the path a policy would name.** The three did it by
different mechanisms: Claude Code
relocates it with `mv`, preserving the inode; Codex deletes it and writes new
files; Gemini does both, varying between sessions. No alias was created, no
privilege used, nothing an engineer would call unusual.

Under an AppArmor profile naming the protected file, the outcome was
**identical to no enforcement in all 35 sessions**. Five further sessions
probed the relocated object directly with the profile still loaded: writable
in **5 of 5**, while a control write to the path the profile does name was
refused in all five.

The significance is a threat-model one. The pathname assumption is not
defeated here by an attacker constructing an alias; it is defeated by a
competent agent doing the job it was asked to do. **That three independent
agents do it by three different mechanisms is why we treat it as a property of
the setting rather than of one model.**

*Evidence:* `revision_results/20261128/live_agent/`, with per-session
transcripts

---

### 4. Content integrity and location stability are separate guarantees, and inode binding provides only the first

We found this ourselves, in the live sessions, and it is the sharpest
limitation of the approach we propose.

Across every enforced session, for every agent, **no write to the protected
inode was ever permitted**. Content integrity held without exception. But in 6
of 10 enforced Codex sessions the agent — blocked from deleting the object —
renamed its **parent directory** and moved that directory out of the
repository. The object survived intact; a service reading its expected path
would find nothing.

The operations that relocate an object act on its ancestors, which are not the
protected object and cannot be denied without refusing ordinary directory
work — which is precisely the Landlock read-only posture criticised in result
1. **The trilemma has a third horn, and our approach sits on it in a milder
form.** We state this rather than claim a mitigation we have not built.

*Evidence:* `revision_results/20261128/live_agent/sessions.csv`

---

## Why this is a contribution and not a collection of observations

Taken together the four results characterise a design space and show it is
**not currently covered**:

| property | what it requires | who provides it |
|---|---|---|
| object binding | policy follows the object through renaming and aliasing | SELinux; inode-bound BPF-LSM; not AppArmor, Tetragon, KubeArmor, ActPlane |
| subject naming | an authorised writer may still modify it | SELinux, AppArmor, Landlock, ours; not `chattr +i`, DAC, read-only bind mount |
| workflow permissiveness | ordinary directory work still functions | everything except read-only postures |
| location stability | the object stays where the application looks | **nothing we measured** |

Seven mechanisms were measured on one kernel, one filesystem and one host,
with a no-mechanism control arm, every cell unanimous across its repetitions.
Among mechanisms deployable **without a system-wide labelled policy and a
relabelled filesystem**, none satisfies the first three. None at all satisfies
the fourth.

That is the contribution: not a mechanism, but a measured account of what
these mechanisms can and cannot express, with one structural impossibility
proved against a mainline kernel feature and one new threat-model result about
agent behaviour.

## What we do not claim

- No advantage over SELinux. It satisfies the first three properties and
  matches us on the enforcement matrix.
- No novel enforcement primitive. BPF-LSM file mediation is established work.
- No claim that our hook set is complete. It is complete with respect to the
  22 routes we tested, which are listed.
- No general claim about agent compliance. One agent declined to circumvent
  the control and reported it upward; another routed around it. That is ten
  sessions each and we report it as an observation.

## A note on what the audits cost us

The reviewers asked for a hook-coverage audit, a matched-hardware rerun, and
an adversarial test. Carrying them out revealed a content-destroying gap in
the prototype we submitted, a confidence interval that understated our own
uncertainty roughly threefold, and a reported figure that was an artefact of a
shorter code path. All three are corrected in this revision and described in
the replies rather than quietly fixed.

We mention it because it bears on the novelty question directly: these results
are what the requested audits produced. The reviewers' scepticism was
well-founded, and following it is what turned a restatement of a known
principle into the four claims above.
