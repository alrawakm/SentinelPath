# Revision for OJCS-2026-09-0982

Started 30 November 2026. **This folder replaces the revision work that was
done in `09_SentinelPath/REVISION_OJCS_20261129/`.** That work was applied to
the Springer `sn-jnl` manuscript, which is not what was submitted. Only 10 of
33 edits there even have an anchor in the real text. The experiments are
unaffected and have been carried over; the manuscript revision starts again
from the file the reviewers actually read.

## The base, and it is not negotiable

| file | what it is |
|---|---|
| `base/main_submitted.tex` | the reviewed manuscript, IEEEtran, **12 pages** |
| `base/supplement_submitted.tex` | the supplement, **5 pages** |
| `base/Manuscript_reviewed.pdf` | what the three reviewers read |
| `base/Submission_Package_flat_CLEAN.zip` | what the portal currently holds |
| `base/Cover_Letter_submitted.txt` | the cover letter that went with it |

Taken from `Submit_2026-10-24/`, which `OJCS_SUBMISSION_STATE.md` records as
the files uploaded on 26 October after the editorial office returned the
record to Draft.

## Three constraints the editorial office has already enforced

These come from the 10 and 12 October letters, not from guesswork.

1. **Twelve pages.** The limit is real and the office checks it.
2. **The body may not refer to the supplement at all.** Soham Basu's 12 October
   letter states that any reference makes the supplement an extension that
   bypasses the page limit. Six sentences were removed for this once already.
   New results therefore cannot be parked in the supplement and cited from the
   body.
3. **The paper must be self-contained,** and tables must not overlap text.

The practical consequence: **every addition to `main.tex` needs a matching
cut.** There is no spare room and no supplement escape hatch.

## What carried over

`results/revision_results/` — every experiment, all valid:

- six mechanisms on one machine, one kernel, one filesystem, with a control arm
- the modification-route audit that found the `truncate(2)` gap
- the integrated detector-and-enforcer run, thirty sessions
- the live agent corpus, and the confined AppArmor rerun: two fixtures, three
  task families, three vendors, every session recording
  `sentinelpath-agent (enforce)`

`drafts/` — the response document and the new section text, written against the
wrong manuscript and needing to be refitted to twelve pages.

`scripts/` — the runners, profiles, task prompts and table generators.

## What has to be redone

The manuscript revision itself. The edit list does not port.
