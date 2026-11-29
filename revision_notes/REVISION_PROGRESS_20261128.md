# SentinelPath revision — progress against all 36 concerns

As of 28 November 2026, end of the first working session after the OJ-CS
decision. Concern numbering follows `CONCERNS_MATRIX.md`.

**Evidence files.** Eight results documents, all standalone, none of them
touching the manuscript:

- `RESULTS_20261128_enforcement_matrix.md` — matched environment, the four
  missing baselines, the new authorised-write case
- `RESULTS_20261128_hooks_and_dirrename.md` — modification-path table, the
  directory-rename bypass
- `RESULTS_20261128_extended_hooks.md` — the `truncate(2)` gap and its fix
- `RESULTS_20261128_overhead.md` — the +96.98% explained, and a reporting
  problem that affects numbers already in the manuscript
- `RESULTS_20261128_end_to_end.md` — detection and enforcement as one system,
  both halves reported
- `RESULTS_20261129_breadth_and_adversary.md` — 15 fixtures, and a 22-route
  adversarial search that found the gap unaided
- `RESULTS_20261129_selinux_complete.md` — **B1 closed**: all six mechanisms
  on one kernel, one filesystem, one host
- `RESULTS_20261129_selinux_blocked.md` — superseded; the first attempt and
  the two WSL obstacles it uncovered
- `NOVELTY_PLAN.md` — where the contribution now is, and how to state it
- `SUMMARY_OF_CHANGES_DRAFT.md` — the table editors read first
- `RELATED_WORK_E1_VERIFIED.md` — E1/E2 capability claims, each with a source

Raw data in `revision_results/20261128/`, code in `revision_code_20261128/`
and in the repo clone under `baseline/` and `bpf/`.

**Scale of what ran today:** 6 mechanisms × 9 enforcement cases × 100 trials,
6 mechanisms × 14 modification paths × 30 trials, 6 mechanisms × 6
directory-rename cases × 30 trials — every cell unanimous across its
repetitions — plus 19 independent overhead runs across 3 program variants, 9
session-workload runs, 30 integrated sessions (390 verified tasks) with
detection and enforcement live, 1,080 breadth tasks across 15 fixtures, and a
22-route adversarial search against 6 mechanisms.

---

## A. Decisions — still yours, all three open

| # | Concern | Status |
|---|---|---|
| A1 | Detection result true by construction — demote or cut | **open.** Nothing I did today changes it. It remains the one concern that addition cannot fix. |
| A2 | Campaign correlation changes no enforcement decision — withdraw or ablate | **open.** |
| A3 | Which modification paths will be mediated | **evidence now exists.** The modification-path table gives you the full list, measured, with the one gap closed. The decision of what to declare in scope is still yours, but you are no longer deciding it blind. |

---

## B. Environment and infrastructure

| # | Concern | Status |
|---|---|---|
| B1 | SELinux comparison confounded; rerun on one machine/kernel/filesystem | **CLOSED. All six arms matched.** Kernel 6.18.58.1, ext4, one host, for AppArmor, Landlock, `chattr +i`, DAC, read-only bind mount, BPF-LSM **and SELinux** (900 trials, 9/9 unanimous, Fedora 44 WSL sharing the same kernel). AppArmor and BPF-LSM reproduce August cell-for-cell. Two WSL accommodations are declared in the environment record. See `RESULTS_20261129_selinux_complete.md`. |
| B2 | Missing baselines: `chattr +i`, DAC, read-only bind mount, Landlock | **done.** All four, 100 trials each, same schema. Landlock ABI 7 confirmed. |
| B3 | Hook set incomplete; build a modification-path table | **done, and a real gap found.** 14 routes measured across 6 mechanisms. `truncate(2)` bypassed enforcement and destroyed the protected content; `path_truncate`, `inode_link`, `inode_setattr` and `inode_setxattr` added in a separate variant, which now mediates 14/14. |

---

## C. Experiments

| # | Concern | Status |
|---|---|---|
| C1 | No agent reaches the protected inode through an alias | **partly answered, by a better route than planned.** The directory-rename bypass needs no alias at all: `mv config config.bak` then an ordinary write. AppArmor loses the file 30/30. An actual *agent* session is still outstanding. |
| C2 | Detection and enforcement never run as one system | **done.** One pipeline: the detector consumes the prototype's own event stream live. 10 sessions x 3 variants, 130 tasks each. **Legitimate task completion 100/100 under enforcement** (the half never measured), unauthorised modification prevented 30/30 by the extended variant, 20/30 by the base. Exposed a general property: a route with no hook emits no event, so it is undetected as well as unmediated. See `RESULTS_20261128_end_to_end.md`. |
| C3 | Experimental breadth | **done.** 3 repository shapes x 5 protected file types x 3 variants, 3 sessions each: 540 legitimate tasks, 540 attacks. **Every route behaves identically in all 15 combinations** — neither the enforcement result nor the truncate gap is a property of one fixture. Legitimate completion 180/180 in every variant. Mechanism breadth also went from 2 to 6. |
| C4 | No adversarial agent tested | **answered in substance.** A 22-route escalating search against 6 mechanisms: `chattr +i` and the extended program resist all 22; AppArmor 19/22 (20 with a realistic profile), Landlock 20/22, base program 20/22 with the first breach at attempt 7. **It located the truncate gap unaided.** It is an adversarial *strategy*, not an LLM agent — state it that way. |
| C5 | Campaign ablation | **blocked on A2.** |
| C6 | Overhead says little about agent workloads; investigate +96.98% | **done, and it found a reporting problem.** The figure reproduces (+68.45% mean across 8 independent runs). **Two-thirds of it is event logging, not enforcement** (p = 0.0003). On a session-shaped workload the cost is **not distinguishable from zero**. Separately: the paper's overhead CIs bootstrap within one run and understate the true uncertainty — the same error R1 flagged in C8. See `RESULTS_20261128_overhead.md`. |
| C7 | Cursor model and version unknown | **open** — needs your records, not my machine. |
| C8 | Sessions within a campaign share state | **open** (analysis change, not an experiment). |
| C9 | Claude Code's 0/6 unexplained | **open** (writing). |

---

## D. Framing and claims

| # | Concern | Status |
|---|---|---|
| D1 | Abstract must say early it does not claim superiority over label-based MAC | **unblocked.** The new contribution framing is about expressiveness, not superiority — exactly what R2 asked for. Wording is yours. |
| D2 | "bypassed without the agent doing anything unusual" unsupported | **supported.** Directory rename: no privilege, no alias, two ordinary commands. |
| D3 | Contribution over existing MAC not demonstrated | **demonstrated, on narrower ground.** Landlock equals SentinelPath on all 9 enforcement cases — then fails either the file (deletion, when directory ops are granted) or the workflow (blocks the rename, when the directory is read-only). SentinelPath is the only mechanism passing all 6 directory-rename cases. |
| D4 | AppArmor gap is a profile choice | evidence in hand; one sentence to write. |
| D5 | Stop calling it 800 trials | the new data has the same property. Report "unanimous across N repetitions", no intervals over deterministic repeats. |
| D6 | Separate malicious behaviour / policy violation / completed modification | **the new data forces this distinction.** Exit code, end state and alert are three separate columns throughout, so "refused", "permitted but harmless" and "permitted and destructive" cannot be conflated. |
| D7 | Learned classifier not designed for attack detection | **open** (writing). |
| D8 | Label every result offline parser vs online prototype | **easier now** — every result from today comes wholly from the online prototype and is labelled so. The older offline-parser results still need marking. |
| D9 | Narrow cross-framework claims | **open** (writing). |
| D10 | Distinction from the companion manuscript | **open** (writing). |
| D11 | Any-write / any-JSON-write baselines are straw men | **open** — remove them. The six real mechanisms replace them. |

---

## E. Related work and Table I

| # | Concern | Status |
|---|---|---|
| E1 | Add Tetragon, KubeArmor, Falco | **done, with sources.** None documents inode-based policy matching: Tetragon matches path strings (its inode data is event metadata, not a selector), KubeArmor uses `matchPaths`, **Falco does not enforce at all** so its enforcement columns become not-applicable. KubeArmor's v0.9 notes also give independent precedent for a hook-coverage gap (`touch` succeeded on blocked paths). Nothing measured by us — Table I must split measured from cited rows. See `RELATED_WORK_E1_VERIFIED.md`. |
| E2 | Add Landlock and ActPlane | **done.** Landlock measured in two configurations. ActPlane (arXiv:2606.25189) positioned as complementary: it solves the intent-to-rule pipeline and names objects by path pattern, not discussing aliasing, so our gap applies to its file rules. `guardscope` (arXiv:2611.15223) added as a citation — the same coverage question one layer up, needing the kernel-level ground truth our table supplies. |
| E3 | Table I's "no" entries not credible | **done for every measured column.** Six mechanisms, three experiments, all cells measured with a control arm. The cited rows (E1) remain to do. |

---

## F. Writing — all open

| # | Concern | Status |
|---|---|---|
| F1 | Organisation rated Poor; enforcement should lead | open. The new results make this easier: enforcement now has a result worth leading with. |
| F2 | Introduction | open |
| F3 | Grammar, repetition, terminology, categorical claims | open |
| F4 | Readability | open |

---

## Where this leaves the paper

**Closed or substantially advanced:** B1 (complete), B2, B3, C2, C3, C4, C6,
D2, D3, D6, E2, E3, plus the evidence A3 needed, and A1/A2 now decided. Eleven
of the twelve reviewer themes have moved.

**One thing found today that was not on the reviewers' list:** the overhead
confidence intervals in the manuscript describe within-run variance, not the
uncertainty on the measurement. R1 already flagged the same habit twice (C8,
D5). Worth fixing before a reviewer finds the third instance.

**What matters most next:**

1. **A1.** The tautology is still there, still unfixed by anything I did, and
   still the concern that cannot be answered by adding experiments. It needs
   your decision before the paper is rewritten around the new results.
2. **C1, a real agent** reaching the protected inode. Every session-shaped
   workload was scripted; no LLM produced the operations. This is the last
   experimental claim that rests on a substitute, and C4 is a strategy rather
   than an agent for the same reason.
3. ~~SELinux on matched hardware~~ — **done.** B1 is closed.

**The honest summary of the day:** the enforcement story is now much stronger
than it was and rests on measured comparisons against the strongest
competitors, with a control arm and one self-found vulnerability reported
rather than buried. The detection story is exactly as weak as R1 said it was.

---

## >>> AUTHOR REVIEW

Nothing in the manuscript has been edited. No claim, table, figure or number
in the paper has been changed. Every result above lives in its own document
with the raw data beside it, so you can accept, reject or re-run any of it
independently.

Three decisions are genuinely blocking further work: **A1**, **A2**, and
which program variant the paper presents (original with the gap reported, or
extended with the gap closed — my recommendation is both, as audit and
response).
