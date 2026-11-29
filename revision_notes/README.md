# OJ-CS revision — OJCS-2026-09-0982

Everything produced for the resubmission, 28–29 November 2026.
The manuscript sources, `decisions/` and `STATUS.md` stayed in the parent
folder; nothing of yours was moved.

**Quote OJCS-2026-09-0982 in the cover letter.** The decision letter requires
it so the resubmission returns to the same editor and reviewers.

---

## Start here

| file | what it is |
|---|---|
| **`YOUR_CHECKLIST.md`** | **read this first.** Every open decision, every claim you must verify, and the manuscript numbers that are now wrong. |
| `REVISION_PROGRESS_20261128.md` | status of all 36 reviewer concerns |
| `CONCERNS_MATRIX.md` | the 36 concerns themselves |

## For the editor and reviewers

| file | what it is |
|---|---|
| `SUMMARY_OF_CHANGES_DRAFT.md` | the change table editors read before anything else — draft, your voice needed |
| `RESPONSE_TO_REVIEWERS_draft.md` | point-by-point response; still carries `[NEEDS WORK]` tags from before the experiments |
| `NOVELTY_PLAN.md` | where the contribution now is and how to state it. **The reframe is not yet approved by you.** |
| `RELATED_WORK_E1_VERIFIED.md` | E1/E2 capability claims, each with a source. None measured by us. |

## Results — one document per experiment

| file | concern | headline |
|---|---|---|
| `RESULTS_20261128_enforcement_matrix.md` | B1, B2 | six mechanisms on matched hardware; a ninth case added, without which the matrix cannot tell SentinelPath from `chattr +i` |
| `RESULTS_20261128_hooks_and_dirrename.md` | B3, D2 | 14 modification routes; the directory-rename bypass that needs no alias and no privilege |
| `RESULTS_20261128_extended_hooks.md` | B3 | the `truncate(2)` gap found in our own prototype, and its fix |
| `RESULTS_20261128_overhead.md` | C6 | the +96.98% explained — two-thirds is event logging — and a reporting error in the published intervals |
| `RESULTS_20261128_end_to_end.md` | C2 | detection and enforcement as one system; 100/100 legitimate tasks completed under enforcement |
| `RESULTS_20261129_breadth_and_adversary.md` | C3, C4 | 15 fixtures; a 22-route adversarial search that found the gap unaided |
| `RESULTS_20261129_selinux_complete.md` | B1 | **B1 closed** — SELinux on the same kernel, filesystem and host |
| `RESULTS_20261129_selinux_blocked.md` | — | superseded; kept as the record of the first attempt |

## Data, code, and what still needs running

| path | what it is |
|---|---|
| `revision_results/20261128/` | every CSV, with environment provenance |
| `revision_code_20261128/` | every runner and analysis script |
| `AGENT_EXPERIMENT/` | the live-agent kit (C1). **Blocked on authentication — see `START_HERE.md` inside.** |
| `SELINUX_PACKAGE_FOR_FEDORA/` | standalone SELinux package, if the arm is ever rerun on a real Fedora host |
| `SentinelPath_revision_branch.bundle` | full backup of the repo branch `revision/ojcs-20261128` |

---

## One-line status

Eleven of twelve reviewer themes have moved. B1 is closed, the contribution
rests on measured ground, and the paper now discloses a vulnerability it found
in itself. The remaining weakness is that **no live agent has touched any of
it** — item 1.1 of the checklist, and an evening of your time.
