# Completeness audit — every concern, checked against the built manuscript

**Rewritten 30 November 2026.** The 29 November version of this file is
superseded and was wrong in both directions by the end: its entire "IN PAPER"
column read **no**, which was true when it was written and false afterwards,
and it listed C7 as a gap when the answer was already in the manuscript.

This version is checked differently. Rather than trusting the edit list, every
claim below was grepped against the **assembled `main.tex`**, and the response
letter was read against the manuscript to find places where
`RESPONSE_FINAL.md` promises something the paper does not do.

| state | meaning |
|---|---|
| **EVIDENCE** | the experiment is run, the data exists |
| **WRITTEN** | the reply exists in `RESPONSE_FINAL.md` |
| **IN PAPER** | verified present in the built `main.tex` |

---

## The honest headline

**All 33 numbered concerns now have evidence, a written reply, and a change in
the manuscript — except F2, F3 and F4, which are prose passes that have not
been done.**

**Not every reply is a positive one, and that is deliberate.** Nine of the 33
are concessions: the paper now says the reviewer was right and reports a
weaker claim than the submitted version did. Three disclose something
unfavourable that no reviewer asked about. A resubmission that answered all 33
positively would not be credible.

---

## What this pass found, that the 29 November audit missed

The revision rewrote the front of the paper and **left the back quarter
asserting what the front had withdrawn.** Sections 9, 11 and 12 were never
touched. The response letter promised R1 three specific deletions; none had
happened:

| promised in `RESPONSE_FINAL.md` | state before 30 Nov | now |
|---|---|---|
| R1.1 "the intervals are removed" | detector Wilson intervals and the 0.758 bound still in §9, §11, §12 | removed |
| R1.1 "any-write and any-JSON-write baselines are deleted" | still credited in the §12 evidence table **and argued in the Discussion** ("specificity increases from 0.391 to 1.000") | removed |
| R1.4 "'800 trials' is removed" | four occurrences | removed; now "unanimous across the 100 repetitions of each" |

A fourth contradiction was in the latency subsection: it asserted *"No
interval is computed within a run"* and then printed a table and a figure of
exactly those intervals. Repaired without changing a number.

**This mattered more than the original defects.** A reviewer who is told the
intervals were removed, and who then searches the PDF for "Wilson" and finds
them, stops trusting the response letter. That is unrecoverable in a
resubmission.

Behavioural-outcome Wilson intervals are **retained** — those are proportions
over sessions with a real sampling interpretation. Only the detector
conformance counts lost their intervals, which is exactly R1.1's point.

---

## A — decisions

| # | concern | evidence | written | in paper |
|---|---|---|---|---|
| A1 | detection true by construction — demote or cut | demoted to "Detector conformance" | yes | yes |
| A2 | campaign correlation — withdraw or ablate | withdrawn; the negative learned-model result kept as a finding | yes | yes |
| A3 | which modification paths are mediated | 14 routes measured | yes | yes |

## B — environment

| # | concern | evidence | written | in paper |
|---|---|---|---|---|
| B1 | SELinux confounded; one machine/kernel/filesystem | all 6 mechanisms, kernel 6.18.58.1, ext4, one host | yes | yes |
| B2 | missing baselines: `chattr +i`, DAC, bind mount, Landlock | all four + a no-mechanism control, 100 reps each | yes | yes |
| B3 | hook set incomplete | 14 routes × 6 mechanisms; found and closed the `truncate(2)` gap | yes | yes |

## C — experiments

| # | concern | evidence | written | in paper |
|---|---|---|---|---|
| C1 | no agent reaches the inode | 96 live sessions, 3 vendors | yes | yes |
| C2 | detection and enforcement not run as one system | reported as the coverage-coupling result | yes | yes |
| C3 | experimental breadth | 15 fixtures, 10 reps/cell | yes | yes |
| C4 | no adversarial agent | 22-route escalating search, 6 mechanisms | yes | yes |
| C5 | campaign ablation | **not run — withdrawn under A2** | yes, with reason | yes |
| C6 | overhead says little; explain +96.98% | 8 runs; two-thirds is event logging (p = 0.0003) | yes | yes |
| C7 | Cursor model and version | CLI version was already reported; the reason is now given | yes | yes |
| C8 | sessions share campaign state | reported per campaign, no pooled interval | yes | yes |
| C9 | Claude Code 0/6 unexplained | stated as what the evidence supports, no more | yes | yes |

## D — framing

| # | concern | evidence | written | in paper |
|---|---|---|---|---|
| D1 | abstract must not claim superiority over MAC | abstract affirms SELinux and states its cost | yes | yes |
| D2 | "without the agent doing anything unusual" unsupported | supported by the live sessions | yes | yes |
| D3 | no demonstrated contribution over MAC | P1/P2/P3; the Landlock impossibility | yes | yes |
| D4 | AppArmor gap is a profile choice | conceded in the same sentence | yes | yes |
| D5 | stop calling it 800 trials | removed, all four occurrences | yes | yes |
| D6 | separate the three categories | separate columns throughout | yes | yes |
| D7 | classifier not designed for this | moved to limitations | yes | yes |
| D8 | label offline parser vs online prototype | all new results from the online prototype | yes | yes |
| D9 | narrow cross-framework claims | three agents, three vendors | yes | yes |
| D10 | distinction from the companion manuscript | stated | yes | yes |
| D11 | any-write baselines are straw men | removed from the table, the discussion and the results | yes | yes |

## E — related work

| # | concern | evidence | written | in paper |
|---|---|---|---|---|
| E1 | add Tetragon, KubeArmor, Falco | verified from primary docs; none matches on inode | yes | yes |
| E2 | add Landlock and ActPlane | Landlock measured in both configurations; ActPlane positioned | yes | yes |
| E3 | Table I "no" entries not credible | measured/cited split; every cited claim sourced | yes | yes |

## F — writing

| # | concern | evidence | written | in paper |
|---|---|---|---|---|
| F1 | organisation rated Poor | enforcement moved ahead of detection | yes | **in `main3`/`main4` only** |
| F2 | introduction rewrite | — | plan only | **no** |
| F3 | grammar, terminology | — | plan only | **no** |
| F4 | readability | — | — | **no** |

## Editor-level

| point | state |
|---|---|
| point-by-point response | done — `RESPONSE_FINAL.md` |
| clean unmarked manuscript as main file | done — `main.pdf` / `main3.pdf` |
| highlighted copy | done — `main2.pdf` / `main4.pdf` |
| say where recommended literature is judged irrelevant | done; no suggested literature was rejected |

---

## The nine concessions

These are the replies that are **not** positive, listed so you know what you
are conceding before you send it:

1. **A1 / R1.1** — the detection result is true by construction. Accepted
   without reservation; the headline detector claim is gone.
2. **A2** — the campaign-correlation contribution is withdrawn, not defended.
3. **D5 / R1.4** — the 800 trials were never 800 independent trials.
4. **R1.10 / C6** — the published overhead intervals understated the
   uncertainty by roughly 3×. We found this ourselves.
5. **B3** — `truncate(2)` destroyed the protected content with no log. A
   defect in the submitted prototype, found by our own audit.
6. **Location is not bound** — inode binding gives content integrity, not
   location stability. Found in our own live sessions.
7. **D4** — the AppArmor hard-link gap is partly a profile choice.
8. **D11** — the detector baselines were straw men.
9. **D1 / R2.1** — no advantage is claimed over label-based MAC.

Items 4, 5 and 6 were raised by **no reviewer**. Disclosing them is the
strongest signal in the package that the measurements are honest.

---

## What is still genuinely open

1. **Which pair ships.** `main`/`main2` keep the submitted order;
   `main3`/`main4` lead with enforcement. **The response letter already tells
   R1 the paper was restructured**, so shipping the original order means
   rewriting that reply.
2. **F2–F4.** The introduction rewrite and terminology pass are not done.
3. **`behavior` / `behavioural`** is inconsistent in the untouched text.
4. **Two superseded figures** — `bypass_matrix.pdf` and `online_timing.pdf`.
5. **Nobody has read the manuscript end to end.** Mechanical checks do not
   substitute for that.
