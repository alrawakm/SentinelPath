# Submission package — what is here, and what you need to review

30 November 2026. **OJCS-2026-09-0982** must be quoted in the cover letter.

---

## What is in this folder

| path | what it is |
|---|---|
| `SentinelPath_Overleaf.zip` | upload this to Overleaf, it compiles as-is |
| `overleaf_project/` | the same files unzipped |
| `compiled_pdfs/main_clean.pdf` | 44 pages — **the main file, original section order** |
| `compiled_pdfs/main2_highlighted.pdf` | 46 pages — the same, changes marked |
| `compiled_pdfs/main3_restructured_clean.pdf` | 44 pages — **enforcement moved ahead of detection.** Read section 3 below, then pick one |
| `compiled_pdfs/main4_restructured_highlighted.pdf` | 46 pages — the same, changes marked |
| `COVER_LETTER_DRAFT.md` | cover letter |
| `RESPONSE_FINAL.md` | point-by-point response, novelty answer folded in |
| `SUMMARY_OF_CHANGES_DRAFT.md` | the change table editors read first |
| `COMPLETENESS_AUDIT.md` | all 33 concerns, honestly classified |

All four `.tex` files compile with **zero errors, zero undefined references
and zero overfull boxes**. Submit `main`+`main2`, or `main3`+`main4` — a
matched pair, never one from each. In `main2.tex` deleted text is red and new text is
blue; the two files are generated from one edit list by
`revise_manuscript.py`, so they cannot drift apart. If you edit, edit
`main.tex` and regenerate, or edit both.

---

## What I changed in the manuscript

Fourteen edits and seven insertions. Everything else is untouched.

**Abstract** — rewritten. It opens by affirming that label-based mandatory
access control mediates this correctly, at the cost of a system-wide labelled
policy and a relabelled filesystem, and makes what is deployable without one
the question the paper measures. Then the three properties, the live-agent
result, and both unfavourable findings.

**Introduction** — the four research questions are replaced; the
contributions list is rewritten; the scope paragraph now says what the paper
does *not* claim before what it does.

**Related work** — new subsection `What a mechanism must express` (P1/P2/P3,
the Landlock impossibility, and the four related enforcement systems).

**Results** — `Primary detector result` becomes `Detector conformance`. The
Wilson intervals are gone, the straw-man baseline table is gone, and the
detection contribution is now the coverage-coupling result.

**Online enforcement** — kernel updated to 6.18.58.1, matched-environment
statement added, plus four new subsections: modification routes and hook
coverage, adversarial route search, live agent sessions, and location is not
bound.

**Overhead** — the within-run bootstrap intervals are replaced by medians
with the range across eight independent runs; the event-logging attribution
is added; the negative figure is explained as a shorter code path.

**Five generated tables placed**, each read from the raw data by
`make_tables.py` rather than transcribed.

**One paragraph added late (30 November), in `Modification routes and hook
coverage`.** KubeArmor's v0.9 release notes record the same shape of defect in
their own BPF-LSM enforcer: file-open events mediated, inode-creation events
not, so `touch` succeeded on a blocked path. I verified the wording on the
page and cited it. It matters because a reviewer reading our self-reported
`truncate(2)` gap will otherwise wonder whether the prototype is just
careless; the precedent makes the disclosure an argument for measuring hook
coverage instead of an admission. **Cut it if you disagree** — it is one
`post_edit` in `revise_batch3.py` and one `.bib` entry.

---

## What you need to review — in priority order

### 1. I found the paper contradicting itself, and repaired the wording

**No number changed. Check that you agree with the wording.**

The revision replaces the within-run bootstrap intervals with medians and
ranges across eight runs, because the original intervals understated the
uncertainty. But the opening sentence of `Latency`, the latency table and the
timing figure are original text, and all three still presented the within-run
intervals as the uncertainty. The subsection asserted *"No interval is
computed within a run"* and then printed a column of them.

That is the exact spot R2 and R3 will check, and left alone it reads as though
the statistics were never actually fixed. I repaired the descriptions:

- the opening sentence now says the interval is dispersion inside one run and
  points to the overhead table for the overhead itself
- both captions say the same
- the sentence that read "No interval is computed within a run" now says the
  within-run intervals are retained as a description of trial-to-trial
  dispersion and are not read as uncertainty on the overhead
- the overhead caption no longer makes the absolute claim

Every figure in both tables is untouched. **The alternative is to cut the CI
column and the timing figure outright** — that is cleaner but throws away data,
so I did not choose it for you.

### 2. The voice is mine, not yours

I matched your register as closely as I could — measured, declarative, no
contractions, explicit scoping sentences. It will still read as someone
else's hand in places. **The passages most worth rewriting are the ones that
carry the argument:**

- the abstract, especially the opening two sentences
- the new `What a mechanism must express` subsection
- `Location is not bound` — this is the limitation, and it should sound like
  you conceding it, not like a report

### 3. Three claims I wrote that you should check against your own judgement

**The abstract's second sentence** now affirms SELinux rather than
disclaiming an advantage over it: label-based access control mediates this
correctly, at a stated cost. It still gives R2 the concession asked for, but
it spends the opening on establishing the axis instead of on a disclaimer.
Affirming the competitor is the stronger move; check that you agree it is not
too generous.

**"The trilemma has a third horn and this approach sits on it"** — the
location-stability limitation. I put it in the results rather than in
limitations, because a reviewer who finds it after reading "the object is
protected" will call the claim overstated. You may prefer it later.

**The contribution framing (P1/P2/P3)** is now load-bearing across the
abstract, introduction, related work and the response document. If you reject
it, those four come out together.

### 4. Things I could not do

- **C7, the Cursor model and version — closed. I was wrong to call it
  missing, twice.** The version was never absent: the submitted manuscript
  already reported `Cursor Agent CLI 2026.07.23-e383d2b`, and already said
  Cursor ran under the service's default routing. What was missing was the
  *reason*, which made it read as a deferral. The reason is in your own lab
  records, in two independent places:

  - `q1_run_real_agent_session.sh` sets `AGENT_REQUESTED_MODEL="${CURSOR_MODEL:-auto}"`
    — the invocation names no model and defaults to `auto`
  - the paper-08 notes and the SentinelPath run logs both record that the
    account is on a tier that excludes named-model selection

  I have expanded the sentence to say this: Cursor was invoked without a named
  model, the account tier does not permit overriding the default routing, and
  under that routing the client is not told which model served a request —
  so the CLI version is reported and no served-model name is asserted,
  *because none was observable*. That is a complete answer to R1, not a
  concession.

  **One thing to confirm:** the tier constraint is documented from the
  October-2026 work onward, on the same machine and account. If the account
  was on a different plan during the original 81-session collection, the
  sentence needs softening. You will know; I cannot.
- **F1, the restructure — now done, as a separate pair of files.** `main3` /
  `main4` move the enforcement section to sit directly after the threat model
  and before the detection methodology, so the body runs in the order the
  abstract promises instead of reaching the contribution five sections late.
  I checked it mechanically: every cross-reference that section makes is
  either internal to it or points back into the related work, and no
  directional phrase ("as described above", "the following section") breaks
  across either seam. The section is also retitled **Mechanism Comparison and
  Enforcement**, because "Online Enforcement Results" reads oddly before any
  methodology has been given and the section carries its own methodology
  subsections. `python3 restructure.py main.tex main3.tex --keep-title` leaves
  the old title.

  **This is yours to accept or reject — but the two are coupled.**
  `RESPONSE_FINAL.md` under *R1 organisation and introduction* already tells
  the reviewer *"The paper is restructured so the enforcement result leads and
  the detection work supports it."* That sentence is true of `main3` and false
  of `main`. **If you ship `main`/`main2`, you must rewrite that reply** —
  otherwise you are telling R1 you did something you did not do, on the one
  point he rated Poor. Shipping `main3`/`main4` needs no change to the
  response.
- **F2–F4** — the introduction rewrite and the terminology pass are not done.
- ~~Verify arXiv 2606.25189 and 2611.15223~~ — **done, 30 November.** Both
  exist and both match. The author lists were incomplete in the `.bib` and are
  now correct: ActPlane is Zheng, Wu, Fu, Yu, Mao, Ma, Williams, Wang and
  Quinn (v2, 30 June 2026); guardscope is Toyoda, Leung and Bhuvaneswari
  (11 November 2026). Neither has a venue yet.

### 5. Smaller things worth a look

- The old figures `bypass_matrix.pdf` and `online_timing.pdf` describe
  superseded experiments. They are still in the project and still referenced
  by the untouched parts of the paper. **Decide whether to regenerate or cut
  them.**
- `tables/detector_comparison.tex` and `code/tables/policy_detector_metrics.tex`
  are the straw-man detector tables. The text no longer uses them; the files
  are left in the project in case you want the numbers.
- Spelling is inconsistent in the original between `behavior` and
  `behavioural`. I did not normalise it. Worth one pass.
- The paper grew from 38 to 43 pages. If OJ-CS has a limit, the detection
  sections are now the least load-bearing material.

---

## What is verified

- all four files compile clean, bibliography resolves, no missing references
- every number in the new text traces to a file under `revision_results/`
- the five tables are generated from the raw CSVs, not typed
- the artifact is public and reachable without signing in:
  `github.com/alrawakm/SentinelPath`, branch `revision/ojcs-20261128`
- both arXiv citations checked against the arXiv abstract pages; author lists
  corrected
- the KubeArmor quotation checked on the page it is cited from
- the scripts in `manuscript_revision/` reproduce the shipped `main.tex` and
  `main2.tex` byte for byte from the original manuscript

## What is not

- the manuscript has not been read end to end by a human
- the restructure is built but not chosen — that decision is yours
- F2–F4 (introduction rewrite, terminology pass) are not done
- `behavior` / `behavioural` is still inconsistent in the original text
- nothing has been sent
