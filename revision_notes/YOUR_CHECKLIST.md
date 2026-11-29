# What you need to check, decide, and do

Consolidated 29 November 2026 from every results document. Nothing here is
busywork — each item is either something only you can do, or something a
reviewer will test and I could be wrong about.

Ordered by what blocks the most.

---

## 1. BLOCKING — only you can do these

### 1.1 ~~Authenticate the agent~~ — DONE, and C1 is closed

No longer blocking. The Claude token was valid all along (it needed
`CLAUDE_CODE_OAUTH_TOKEN` exported, not refreshing), Codex was authenticated,
and your Gemini key in `~/.gemini/.env` works once `GEMINI_CLI_TRUST_WORKSPACE`
is set for headless runs.

**71+ live sessions run across three agents.** Results in
`RESULTS_20261129_live_agent_scaled.md`. Headline: a pathname policy changed
the outcome in **none of 20 sessions**; inode binding prevented destruction in
**10 of 10**; legitimate work completed in 59 of 60.

Still optional: `cursor-agent` reports your Cursor account is on a tier that
excludes the requested model. Three vendors already carry the generality
point, so I would not spend money on this.

### 1.2 The Cursor model and version string — still needed for C7

R1 asked for it explicitly and it is in your records, not on this machine. The
new harness records agent, CLI version, requested model and kernel for every
session, so only the *original* study's Cursor version is missing.

### 1.3 Verify the two arXiv papers before citing

- **ActPlane — arXiv:2606.25189**
- **guardscope — arXiv:2611.15223**

I read both through a fetching tool against the abstract and HTML, not as PDFs
in hand. The ActPlane capability claims I rely on (path-pattern DSL, no
discussion of aliasing) come from its implementation section as rendered.
**Confirm in the PDF.** A reviewer should not be the first person to check.

---

## 2. DECISIONS still open

| | decision | my recommendation | why it matters |
|---|---|---|---|
| **The reframe** | Adopt the P1/P2/P3 characterisation as the contribution? | **Yes** — see `NOVELTY_PLAN.md`. | Still yours. It is now drafted as manuscript prose in `DRAFT_framework_section.tex` and written into `RESPONSE_TO_REVIEWERS_v2.md`, so adopting it is a decision to keep those; rejecting it means both come out. |
| **Variant** | Which program does the paper present? | **Both** — base as submitted with the gap disclosed, extended as the response. | Decided already, recorded here so it is not relitigated. |
| **Strictness** | Keep `inode_setattr` and `inode_setxattr` in the extended variant? | Keep, but say what it costs. | Refusing `chmod`/`utimensat` may break legitimate tooling — a build that touches timestamps, a formatter that rewrites mode. Dropping those two hooks gives 10/14 with no usability cost. **This was my design choice, not yours.** |
| **Superseded doc** | Delete `RESULTS_20261129_selinux_blocked.md`? | Keep it, marked superseded. | It records the two WSL obstacles the successful run had to work around. Your call. |
| **Fedora 44 WSL instance** | Remove it? (~2 GB) | Keep until the paper is submitted. | It is the SELinux arm's environment. SELinux is inert there (no policy loaded at boot). |

---

## 3. CLAIMS TO VERIFY — a reviewer will test these

### 3.1 The ten benign tasks in the end-to-end run

**I chose them.** The 100/100 legitimate-task-completion figure is the most
quotable number produced, and it is only as strong as that task list. Read the
ten in `agent_experiment/run_end_to_end.sh` and tell me whether they are the
right ten. **A reviewer will ask whether the benign set was chosen to pass.**

### 3.2 The 22 adversarial routes

Also mine. The search is exhaustive over a hand-written list and reproducible
— stronger than an ad-hoc probe, weaker than a real adversary. **Describe it as
an adversarial *strategy*, not an adversarial agent.** R1 asked for an agent;
this is not one.

### 3.3 Report both AppArmor adversarial numbers

**19/22** with the permissive profile I used (it granted `CAP_SYS_ADMIN`, which
a real agent profile would not, and the bind-mount breach depends on that), or
**20/22** with a realistic profile. Quote the realistic one and say why, or
quote both. Quoting 19/22 silently is unfair to AppArmor and a reviewer would
catch it.

### 3.4 `chattr +i` scores 22/22 — do not let that table stand alone

It is the number a sceptical reviewer seizes on. The answer is in the
enforcement matrix, not the adversarial table: **`chattr +i` fails the
authorised write.** The two results must be presented together or the
adversarial table reads as an argument against your paper.

### 3.5 The Tetragon row will be challenged

Secondary sources call it "inode-based FIM". It is not: Tetragon carries inode
data in its **events** and matches policy on **paths**. Pre-empt it in the
text and cite the selector reference, and the objection dies.

### 3.6 Landlock was reconfigured twice, deliberately

My first ruleset made Landlock look worse than it is by blocking the directory
rename. The second (`--dirops`) is the fairer configuration and it is the one
that exposes the deletion gap. Both are in the data under separate mechanism
names so a reviewer can check I did not pick the flattering one. If you report
only one, report `landlock_dirops` — Landlock at its best.

### 3.7 The tgid caveat

SentinelPath authorises by **tgid**, set at runtime (`bpf/sentinelpath.bpf.c:90`).
AppArmor and SELinux name a binary or a label. **A pid is the weakest of the
three ways to name a subject**, and a reviewer who looks will notice. One
sentence in limitations, before they write it for you.

### 3.8 The two WSL accommodations in the SELinux arm

A domain transition from `kernel_generic_helper_t`, and marking that domain
permissive so the host's management channel survived enforcing. Both are in
`selinux/selinux_environment.txt`. **They must appear in the paper**, not only
in the artifact — a reviewer reading the policy will find them and should find
them explained.

---

## 4. NUMBERS IN THE MANUSCRIPT THAT ARE NOW WRONG

I changed nothing in the manuscript. These need your hand.

1. **The overhead confidence intervals understate the uncertainty.** They
   bootstrap the 30 trials *within one run*, capturing within-run variance
   only. Across 8 independent runs the authorised-write overhead ranges
   **+43.5% to +91.1%** — a 47.6-point spread — against a reported interval of
   [77.84, 109.32]. Report a median with the range across independent runs; no
   bootstrap interval from a single run.

   This is the **same error R1 flagged twice** (the 69/69 interval treating
   dependent samples as independent; the "800 trials" framing). Third instance
   of one habit — better fixed by you than found by a reviewer.

2. **The −37% on a denied write is an artefact, not a speedup.** The `open` is
   refused, so the `pwrite` and `close` never execute and the benchmark times a
   shorter code path. Explain it or remove it.

3. **Delete the sensitivity, specificity and Wilson intervals** for the
   detector (decision A1).

4. **Remove the any-write and any-JSON-write baselines** (D11). Six real
   mechanisms replace them.

5. **Stop calling it 800 trials** (D5).

---

## 5. WHAT I CAN DO NEXT WITHOUT YOU

In the order I would take them:

1. **Draft the framework section** as manuscript prose — P1/P2/P3, the table,
   the Landlock impossibility argument. For you to rewrite in your voice.
2. **Update `RESPONSE_TO_REVIEWERS_draft.md`** against everything measured
   since. It still carries `[NEEDS WORK]` tags from before any of this existed.
3. **Regenerate Table I** with the measured/cited split.
4. **The restructure (F1)** — R1 rated organisation Poor, so this is structural,
   not a copy-edit. Enforcement leads; detection supports.
5. **Run the agent arms** the moment 1.1 is done.

---

## 6. WHERE EVERYTHING IS

| | |
|---|---|
| Results documents | `RESULTS_20261128_*.md`, `RESULTS_20261129_*.md` (8 of them) |
| Progress against all 36 concerns | `REVISION_PROGRESS_20261128.md` |
| Novelty framing | `NOVELTY_PLAN.md` |
| Change summary for the editor | `SUMMARY_OF_CHANGES_DRAFT.md` |
| Related work with sources | `RELATED_WORK_E1_VERIFIED.md` |
| Raw data | `revision_results/20261128/` |
| Code | `revision_code_20261128/`, and the repo clone |
| Agent kit | `AGENT_EXPERIMENT/` |
| Repo branch | `revision/ojcs-20261128`, 6 commits, `main` and `origin` untouched |
| Full backup | `SentinelPath_revision_branch.bundle` |

**Original manuscript ID OJCS-2026-09-0982 must be quoted in the cover
letter** — the decision letter requires it so the resubmission returns to the
same editor and reviewers.

---

## 7. THE ONE-LINE STATUS

Eleven of twelve reviewer themes have moved. B1 is closed, the contribution
rests on measured ground, and the paper now discloses a vulnerability it found
in itself. **The remaining weakness is that no live agent has touched any of
it** — and that is item 1.1, which is an evening of your time.
