# Submission package — OJCS-2026-09-0982

1 December 2026. **The original manuscript ID must be quoted in the cover
letter.** The decision letter requires it so the records link to the same
editor and reviewers. The Word cover letter quotes it three times.

## What to upload, and into which slot

The portal slots are the ones used on 26 October.

| Slot | File |
|---|---|
| Main Document — LaTeX | `Submission_Package_flat_REVISED.zip`, main file `main.tex` |
| Main Document — PDF | `01_MANUSCRIPT/Manuscript_REVISED_NEW.pdf` |
| Supplementary Material for Review | `04_SUPPLEMENT/Supplementary_Material_REVISED.pdf` |
| Cover letter / Comments | `03_COVER_LETTER/Cover_Letter.docx` |
| Point-by-point response | `02_RESPONSE_TO_REVIEWERS/Response_to_Reviewers.docx` |

`Overleaf_Project_REVISED.zip` is for your own editing, not for the portal. It
holds `main.tex` and `supplement.tex` and both compile from it unchanged.

**Two PDFs in `01_MANUSCRIPT/`.** `Manuscript_REVISED.pdf` was open in a viewer
and could not be overwritten, so the current build was written as
`Manuscript_REVISED_NEW.pdf`. **That is the one to upload.** Once the viewer is
closed, rename it over the other.

**Do not upload** `RESPONSE_FINAL.md`, `DRAFT_novelty_response_v3.md`,
`Response_to_Reviewers.md` or `Cover_Letter.txt`. The two Markdown drafts were
written against the Springer-formatted manuscript that was never submitted and
their section references do not match this paper. The `.md` and `.txt` versions
of the response and cover letter are superseded by the Word files.

## The manuscript

**12 pages**, IEEEtran, built from `01_MANUSCRIPT/main.tex`. Zero LaTeX errors,
zero undefined references, zero overfull boxes.

**It contains no reference to the supplementary material.** The 12 October
letter from the editorial office treats any such reference as using the
supplement to bypass the page limit, and six sentences were removed for that
once already. Nothing added here reintroduces one. If you edit the paper, keep
it that way.

## What changed

**Removed**, because the response withdraws them: the detector comparison table
and its sensitivity, specificity, precision, F1 and balanced-accuracy figures;
the any-write and any-JSON-write baselines; the campaign-level learned-model
subsection and table; cross-session feasibility; alert timing; the alias
figure, which argued a conceded point and was never referenced; and "800
trials" throughout.

**Replaced:** the separate-host SELinux comparison, which Reviewer 1 said was
confounded. Nine mechanisms now run on one machine, one kernel and one
filesystem, with a no-mechanism control arm.

**Added:** the three-property framing and the Landlock impossibility
(Section 7.3); modification routes and the `truncate(2)` hook gap
(Section 7.7); detection and enforcement run as one system (Section 7.8); agent
sessions and the ancestor route with the task-family table (Section 7.9); and
location is not bound (Section 7.10). The abstract and conclusion are
rewritten.

The page count is unchanged at twelve. Everything added was paid for by
something withdrawn.

## What you need to check before sending

1. **Read the twelve pages end to end.** Nobody has. Seven measurement defects
   were caught during this revision and every one of them passed a summary
   check and failed only when the underlying thing was examined. One of them —
   a hardcoded path in the collector — had already been written into the
   manuscript, the abstract, the cover letter and the response before it was
   found. The same risk applies to prose.
2. **The cover letter and the response are drafts in my words, not yours.**
   Rewrite them.
3. **Section order is unchanged.** Reviewer 1 rated organisation Poor. The
   withdrawn detection material is gone and the enforcement results now carry
   the paper, but the top-level order is as submitted. The response says so
   plainly rather than claiming otherwise.
4. **The introduction rewrite and terminology pass are not done.** Also
   requested, also stated as not done.
5. **The supplement is revised, not unchanged.** It had never been touched and
   still reported the detector sensitivity and specificity with their
   intervals and the 0.758 bound, the learned-model analysis, and the separate
   Fedora and Btrfs environment. Because the body may not reference it, a
   reader meets the two documents independently, so they must not disagree.
   It is now 5 pages and builds with no errors.
   `04_SUPPLEMENT/PREVIOUS_supplement.pdf` is the superseded version, kept for
   comparison. **Do not upload it.**
6. **Confirm the GitHub branch is public** on the day you submit:
   `github.com/alrawakm/SentinelPath`, branch `revision/ojcs-20261128`.

## Where the evidence is

`REVISION_OJCS_20261130/results/revision_results/`, and the same content on the
branch above. Every number in the new text traces to a file there, including a
per-session confinement record for every agent session in the pathname arm.

## Rebuilding

`REVISION_OJCS_20261130/scripts/build_all.py`, run in a directory holding the
submitted `main.tex`, applies every stage and then reports the page count,
LaTeX errors, any surviving withdrawn claim and any reference to the
supplement.
