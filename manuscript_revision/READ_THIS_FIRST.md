# Submission package — what is here, and what you need to review

30 November 2026. **OJCS-2026-09-0982** must be quoted in the cover letter.

---

## What is in this folder

| path | what it is |
|---|---|
| `SentinelPath_Overleaf.zip` | upload this to Overleaf, it compiles as-is |
| `overleaf_project/` | the same files unzipped |
| `compiled_pdfs/main_clean.pdf` | 43 pages — **the main file for submission** |
| `compiled_pdfs/main2_highlighted.pdf` | 45 pages — changes marked, upload separately |
| `COVER_LETTER_DRAFT.md` | cover letter |
| `RESPONSE_FINAL.md` | point-by-point response, novelty answer folded in |
| `SUMMARY_OF_CHANGES_DRAFT.md` | the change table editors read first |
| `COMPLETENESS_AUDIT.md` | all 33 concerns, honestly classified |

Both `.tex` files compile with **zero errors, zero undefined references and
zero overfull boxes**. In `main2.tex` deleted text is red and new text is
blue; the two files are generated from one edit list by
`revise_manuscript.py`, so they cannot drift apart. If you edit, edit
`main.tex` and regenerate, or edit both.

---

## What I changed in the manuscript

Ten edits and six insertions. Everything else is untouched.

**Abstract** — rewritten. It now opens by stating the paper claims no
advantage over label-based mandatory access control, sets out the three
properties, reports the live-agent result, and discloses both unfavourable
findings.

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

### 1. The voice is mine, not yours

I matched your register as closely as I could — measured, declarative, no
contractions, explicit scoping sentences. It will still read as someone
else's hand in places. **The passages most worth rewriting are the ones that
carry the argument:**

- the abstract, especially the opening two sentences
- the new `What a mechanism must express` subsection
- `Location is not bound` — this is the limitation, and it should sound like
  you conceding it, not like a report

### 2. Three claims I wrote that you should check against your own judgement

**"This paper does not claim an advantage over label-based mandatory access
control"** now appears in the abstract's second sentence. That is what R2
asked for, and it is supported by the matched SELinux measurement. But it is
a strong concession to put that high, and it is yours to place.

**"The trilemma has a third horn and this approach sits on it"** — the
location-stability limitation. I put it in the results rather than in
limitations, because a reviewer who finds it after reading "the object is
protected" will call the claim overstated. You may prefer it later.

**The contribution framing (P1/P2/P3)** is now load-bearing across the
abstract, introduction, related work and the response document. If you reject
it, those four come out together.

### 3. Things I could not do

- **The Cursor model and version (C7)** is still missing. R1 asked
  explicitly. It is in your records. If it cannot be recovered, say in the
  response that it was not recorded at the time.
- **Sections F1–F4** — the restructure so enforcement leads, the introduction
  rewrite, and the terminology pass. I inserted the new material in the right
  places but did **not** reorder the existing sections. R1 rated organisation
  Poor, so this is the one substantive reviewer request still outstanding.
- ~~Verify arXiv 2606.25189 and 2611.15223~~ — **done, 30 November.** Both
  exist and both match. The author lists were incomplete in the `.bib` and are
  now correct: ActPlane is Zheng, Wu, Fu, Yu, Mao, Ma, Williams, Wang and
  Quinn (v2, 30 June 2026); guardscope is Toyoda, Leung and Bhuvaneswari
  (11 November 2026). Neither has a venue yet.

### 4. Smaller things worth a look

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

- both files compile clean, bibliography resolves, no missing references
- every number in the new text traces to a file under `revision_results/`
- the five tables are generated from the raw CSVs, not typed
- the artifact is public: `github.com/alrawakm/SentinelPath`, branch
  `revision/ojcs-20261128`

## What is not

- the manuscript has not been read end to end by a human
- the restructure R1 asked for has not been done
- nothing has been sent
