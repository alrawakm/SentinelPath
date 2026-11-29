# SentinelPath revision — 3 weeks, full scope

Rewritten 28 November 2026 for a full-time three-week effort.
Reviewer analysis: `decisions/2026-11-28_OJCS_reject_with_resubmission_invited.md`
Drafted replies: `RESPONSE_TO_REVIEWERS_draft.md`

**Scope: everything the three reviewers asked for.** At this budget there is
no item in the reports that has to be declined for lack of time. What gets
declined should be declined on the merits and argued, not omitted.

**Venue: go back to OJCS.** With the integrated evaluation done, R2 and R3
see their principal requests met and R1 already rated the paper Good. Quote
**OJCS-2026-09-0982** in the cover letter so it returns to the same editor and
reviewers.

---

## Week 1 — decide, rebuild the environment, extend the hooks

**Day 1. Decisions, before any code.** Three of them, all in
`RESPONSE_TO_REVIEWERS_draft.md`:
1. Detection result — demote to a specification check, or cut it.
2. Campaign correlation — withdraw the novelty claim, or run the ablation and
   defend it.
3. Which modification paths you will mediate and which you will declare out of
   scope with a stated reason.

Everything downstream depends on these and none of them is delegable.

**Days 2–3. One machine, one kernel, one filesystem.** Rebuild so AppArmor,
BPF-LSM, SELinux, Landlock, `chattr +i`, DAC and a read-only bind mount all
run in the same environment. This removes R1.9's confound and it is the hard
dependency for every enforcement number in the paper. Check the kernel is
5.13 or newer for Landlock before you start.

**Days 4–7. Extend the hook set.** `truncate`, `setattr`, `mmap` writes,
`xattr`, link creation, parent-directory renames, bind mounts, inherited file
descriptors, concurrent operations, namespace changes, inode lifecycle. Build
the modification-path table as you go: every path, whether it is mediated, by
which hook, and if not, why not.

**End of week 1 you should have:** the decisions made, a matched environment,
the extended enforcement prototype, and the baselines running.

---

## Week 2 — the experiments that answer the reviewers

**Days 8–9. The alias-reaching agent run.** An agent session that reaches the
protected inode through an alias it did not create, under every mechanism.
This is the highest-value experiment in the revision: it converts R1.2 from a
concession into a result, and it is what the abstract's withdrawn claim needed
all along.

**Days 10–12. End-to-end, enforcement live.** The detector and the prototype
as one system against live agent sessions. Report both halves: unauthorised
modification prevented, **and** legitimate task completion preserved. R2 and
R3 both asked for this and the second half matters as much as the first.

**Days 13–14. Breadth.** More repositories, more task families, more protected
file types, more repetitions per cell. Record the Cursor model and version.
Report per campaign rather than pooling sessions that share state.

**Also this week, in gaps:** the agent-level overhead measurement, and the
investigation of the +96.98% on an authorised protected write.

---

## Week 3 — write it

**Days 15–17. Restructure.** The enforcement result leads; detection supports
it. R1 rated the organisation Poor, and that is a structural fix, not a
copy-edit. Define malicious behaviour, policy violation and completed
modification once, and use them consistently everywhere — three reviewers
asked for this separately.

**Day 18. Related work and Table I.** Landlock, ActPlane, Tetragon, KubeArmor,
Falco. Every surviving "no" entry gets the specific missing capability and a
source.

**Days 19–20. The response document.** Finish `RESPONSE_TO_REVIEWERS_draft.md`
against what you actually did, and fill in the summary-of-changes table.
Editors read that table first.

**Day 21. Read the whole thing, then submit.** Clean unmarked manuscript as
the main file, highlighted-changes version as a separate upload, response in
the designated field, original ID in the cover letter.

---

## What I do alongside, not from your time

Title and abstract rewrite. Related-work section and Table I. The terminology
pass. Figures and tables regenerated from each new dataset as it lands. The
response document kept in step with what you actually build. The submission
package.

Send me results as they come out rather than at the end — every table and
figure can be rebuilt the same day.

---

## The real risk, which is not time

At this pace the danger is not missing the deadline. It is a paper that is
larger without being more convincing.

The reviewers rewarded one thing above all: **you reported negative results,
wide intervals and the overlap with the companion manuscript honestly, and
said outright that you do not beat SELinux.** R1 said so explicitly, and it is
why he rated a paper he had just dismantled as Good.

Three weeks of flat-out work creates pressure to make the new results come out
well. If the end-to-end run shows enforcement breaking legitimate task
completion, that is a finding and it belongs in the paper. If the extended
hooks reveal paths you cannot mediate, the table says so. The version of this
paper that gets published is the honest one, not the impressive one.

And a practical note: judgement degrades before stamina does. The three
decisions on day 1 are the ones that matter most, and they are best made
rested.
