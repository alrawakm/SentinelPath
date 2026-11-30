>>> AUTHOR REVIEW — draft, updated 30 November 2026. Rewrite in your voice.
>>>
>>> The earlier warning on this draft said not to send it because `main.tex`
>>> had not been revised. **That no longer applies — the manuscript is
>>> revised and builds clean.** See `COMPLETENESS_AUDIT.md`.
>>>
>>> The original manuscript number must appear — the decision letter requires
>>> it so the records link to the same editor and reviewers.
>>>
>>> **Decide which manuscript you are enclosing before you send this.**
>>> `main.pdf` keeps the submitted section order; `main3.pdf` moves the
>>> enforcement result ahead of the detection work. The response document
>>> tells Reviewer 1 the paper was restructured, so that reply needs rewriting
>>> if you enclose `main.pdf`. This letter assumes `main3.pdf`.

---

Professor Vincenzo Piuri
Editor-in-Chief
IEEE Open Journal of the Computer Society

Dear Professor Piuri,

**Re: resubmission following OJCS-2026-09-0982**

We are resubmitting *SentinelPath*, previously declined with an invitation to
resubmit on 28 November 2026. The three reports were specific and, in several
places, correct about problems we had not seen. We have treated them as a
brief rather than as objections to rebut, and the paper that results makes a
different claim from the one we submitted.

**We have withdrawn the central claim of the original submission.** Reviewers
1 and 3 observed that the inode-versus-pathname finding restates an
established operating-system principle. They are right, and no quantity of
additional measurement makes it new. We have also withdrawn the
campaign-correlation contribution, which the paper itself conceded altered no
enforcement decision, and we no longer present the detection sensitivity and
specificity figures as performance, since — as Reviewers 1 and 3 both noted —
they hold by construction.

In their place the paper makes a narrower claim that the revision measures.
Protecting a configuration object in an autonomous agent's working tree
requires three separable properties: that the policy follows the object
through renaming and aliasing, that an authorised writer can still modify it,
and that ordinary directory work continues to function. We measure seven
mechanisms against these on one machine, one kernel and one filesystem, with a
no-mechanism control arm. Among mechanisms deployable without a system-wide
labelled policy, none satisfies all three. Landlock cannot, structurally: it
has no deny rules, so each of its two possible configurations fails a
different property, and we measured both.

**Reviewer 1's hardest requirement is met.** The SELinux comparison is no
longer confounded. All six mechanisms now run on the same kernel, filesystem
and host, and SELinux scores 9 of 9 — identical to our prototype. We state
plainly, in the abstract and in the results, that this work claims no
advantage over label-based mandatory access control.

**The claim that no agent had been tested is also met.** Three coding agents
from three vendors were given an ordinary refactoring task in a repository
containing the protected file. They were never told the file existed. In every
one of sixty-six sessions — with nothing enforcing, and again under a pathname
profile — the protected object left the path a policy would name. Not through
an alias, but through the reorganisation the task asked for. Five further
sessions confirmed the relocated object was then writable by a confined
process, with a control showing the profile still denied the path it names.

**Reviewer 2's request that detection and enforcement be evaluated as one
system is met, and it produced the revision's most general result.** Running
them as a single pipeline across thirty sessions, legitimate work completed in
every one of a hundred tasks under all three configurations. Under the
original hook set, ten attacks succeeded — all of them truncation — and the
detector raised no alert for any of them, while recording 140 alerts over the
same run. The routes an enforcer misses are precisely the routes a monitor
sharing its instrumentation cannot report, so the two failures are correlated
rather than independent, and a hook-coverage audit of one is an audit of both.
We believe this holds for any system that pairs enforcement with observability
on a shared hook set, which includes the deployed systems we cite.

**We have also restructured the paper so the enforcement result leads and the
detection work supports it**, as Reviewer 1 asked.

**Three findings in this revision are unfavourable to us, and we report
them.** The hook audit the reviewers asked for revealed that `truncate(2)`
bypassed our prototype entirely and destroyed the protected content without
logging anything; we disclose it and ship the hooks that close it. Our
published confidence intervals bootstrapped trials within a single run and
understated our own uncertainty by roughly threefold — the same error Reviewer
1 identified twice elsewhere in the paper. And the live sessions showed that
binding a policy to an inode secures the object's content but not its
location: an agent blocked from deleting the protected file moved its parent
directory out of the repository instead. We state that as a limitation of the
approach we propose, next to the contribution rather than in an appendix.

All experimental material is public at
`https://github.com/alrawakm/SentinelPath`, branch
`revision/ojcs-20261128`: every runner and analysis script, the raw data with
an environment record per arm, the SELinux policy, the agent harness, and the
full session transcripts. All three reviewers asked for the supplementary
material to be published, and every number in the paper can be checked against
it.

Enclosed with this letter are the clean unmarked manuscript, a
highlighted-changes copy, and a point-by-point response to all three reports.

We are grateful for the care the reviewers took. The results above are what
their requested audits produced; following the scepticism is what turned a
restatement of a known principle into something we think is worth publishing.

Yours sincerely,

Khaled Alrawashdeh
Jordan University of Science and Technology
kmalrawashdeh@just.edu.jo

---

>>> NOTES
>>>
>>> - Check the EIC's name and title against the decision letter before
>>>   sending. I have taken "Vincenzo Piuri, EIC" from your decision record.
>>> - The GitHub branch is live and public; confirm it still is on the day you
>>>   submit, and consider merging it to `main` at that point so a reader
>>>   following the citation lands on the current state.
>>> - The Cursor version needed no recovery. It was already in the submitted
>>>   manuscript, and the revision now also gives the reason no model name
>>>   accompanies it. Nothing is owed here.
>>> - Length: journals differ on cover-letter length. If this is too long,
>>>   the three paragraphs that must survive are the withdrawal of the
>>>   original claim, the matched-hardware SELinux result, and the
>>>   self-reported faults.
