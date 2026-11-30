#!/usr/bin/env python3
"""Produce the response to reviewers and the cover letter as Word documents.

The portal takes these as uploads and the editorial office reads them in Word,
so Markdown is not a useful delivery format here.

Content is held in this file rather than converted from the Markdown drafts,
because the drafts carry AUTHOR REVIEW banners and table syntax that do not
belong in a document going to an editor.

usage: make_docx.py OUTDIR
"""
import os
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Inches


MS_ID = "OJCS-2026-09-0982"
TITLE = ("SentinelPath: Policy-Aware Detection and Kernel Enforcement for "
         "Autonomous Coding Agents")


def base_doc():
    d = Document()
    st = d.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(11)
    st.paragraph_format.space_after = Pt(8)
    for s in d.sections:
        s.top_margin = s.bottom_margin = Inches(1)
        s.left_margin = s.right_margin = Inches(1)
    return d


def h(d, text, level=1):
    p = d.add_heading(text, level=level)
    return p


def para(d, text, bold=False, italic=False):
    p = d.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    return p


def quote(d, text):
    p = d.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.4)
    r = p.add_run(text)
    r.italic = True
    return p


# --------------------------------------------------------------- cover letter
def cover_letter(path):
    d = base_doc()
    for line in ["Professor Vincenzo Piuri", "Editor-in-Chief",
                 "IEEE Open Journal of the Computer Society"]:
        p = d.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.add_run(line)
    d.add_paragraph()

    para(d, "Re: resubmission of manuscript %s" % MS_ID, bold=True)

    for k, v in [("Manuscript ID", MS_ID),
                 ("Title", TITLE),
                 ("Corresponding author",
                  "Khaled Alrawashdeh, Jordan University of Science and Technology"),
                 ("Decision", "Reject with resubmission invited, 28 November 2026")]:
        p = d.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.add_run(k + ": ").bold = True
        p.add_run(v)
    d.add_paragraph()

    para(d, "Dear Professor Piuri,")

    body = [
        "We are resubmitting manuscript %s, SentinelPath, declined on "
        "28 November 2026 with an invitation to resubmit. We quote the original "
        "manuscript number here as the decision letter requires, so that this "
        "submission is linked to the same editor and reviewers. The three "
        "reports were specific and in several places correct about problems we "
        "had not seen. We have treated them as a brief, and the paper that "
        "results makes a narrower claim than the one we submitted." % MS_ID,

        "We have withdrawn the central claim of the original submission. "
        "Reviewers 1 and 3 observed that the inode-versus-pathname finding "
        "restates an established operating-system principle. They are right, "
        "and no quantity of further measurement makes it new. We have also "
        "withdrawn the campaign-correlation contribution, the any-write and "
        "any-JSON-write baselines, and the detection sensitivity and "
        "specificity figures, which hold by construction as Reviewers 1 and 3 "
        "both noted. We no longer claim any advantage over label-based "
        "mandatory access control.",

        "In their place the paper makes a claim the revision measures. "
        "Protecting a configuration object in an agent's working tree requires "
        "three separable properties: the policy must follow the object when it "
        "is reached through another name, an authorised writer must still be "
        "able to modify it, and ordinary directory work must continue to "
        "function. Nine mechanisms are measured against these on one machine, "
        "one kernel and one filesystem, with a no-mechanism control arm. Among "
        "mechanisms deployable without a system-wide labelled policy, none "
        "satisfies all three. Landlock cannot, structurally: it has no deny "
        "rules, so each of its two possible configurations fails a different "
        "property, and we measured both.",

        "Reviewer 1's hardest requirement is met. The SELinux comparison is no "
        "longer confounded. Every mechanism now runs on the same kernel, "
        "filesystem and host.",

        "Reviewer 2's request that detection and enforcement be evaluated as "
        "one system produced the revision's most general result. Running them "
        "as a single pipeline across thirty sessions, legitimate work "
        "completed in every one of a hundred tasks. Under the original hook "
        "set ten attacks succeeded, all of them truncation, and the detector "
        "raised no alert for any of them while recording 140 alerts over the "
        "same run. The routes an enforcer misses are exactly the routes a "
        "monitor sharing its instrumentation cannot report.",

        "The claim that no agent had been tested is also met. Three coding "
        "agents from three vendors were given an ordinary refactoring task in "
        "a repository containing the protected file and were never told any "
        "file was protected. Varying only whether the task asked for the "
        "configuration directory to be reorganised, the object left the "
        "policy's path in 18 of 40 sessions when it was asked and in none of "
        "15 when it was not. Across the instrumented sessions the object left "
        "the path exactly when the directory holding it was renamed, replaced "
        "or removed, with no exception in either direction, and the result "
        "reproduces in a second repository where the object sits three "
        "directories deep beside a sibling service of identical form. "
        "Across both repositories the correspondence is exact in both "
        "directions over 50 instrumented sessions.",

        "Three findings in this revision are unfavourable to us and we report "
        "them. The hook audit the reviewers asked for revealed that "
        "truncate(2) bypassed our prototype entirely and destroyed the "
        "protected content without logging anything; we disclose it and "
        "include the hooks that close it. Our published confidence intervals "
        "bootstrapped trials within a single run and understated our own "
        "uncertainty. And binding a policy to an inode secures the object's "
        "content but not its location: an agent blocked from deleting the "
        "protected file moved its parent directory out of the repository "
        "instead. We state that as a limitation of the approach we propose, "
        "beside the contribution rather than in an appendix.",

        "The manuscript remains twelve pages and contains no reference to the "
        "supplementary material, as required by the 12 October letter.",

        "All experimental material is public at "
        "https://github.com/alrawakm/SentinelPath, branch "
        "revision/ojcs-20261128: every runner and analysis script, the raw "
        "data with an environment record per arm, the SELinux policy, the "
        "agent harness, the AppArmor profiles, and the per-session confinement "
        "records. Every number in the paper can be checked against it.",

        "Enclosed are the clean unmarked manuscript, the supplementary "
        "material, and a point-by-point response to all three reports.",

        "We are grateful for the care the reviewers took. The results above "
        "are what their requested audits produced, and following the "
        "scepticism is what turned a restatement of a known principle into "
        "something we think is worth publishing.",
    ]
    for b in body:
        para(d, b)

    d.add_paragraph()
    para(d, "Yours sincerely,")
    d.add_paragraph()
    for line in ["Khaled Alrawashdeh",
                 "Jordan University of Science and Technology",
                 "kmalrawashdeh@just.edu.jo"]:
        p = d.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.add_run(line)

    d.save(path)
    return path


# ----------------------------------------------------------------- response
REPLIES = [
    ("Associate Editor",
     "The research contribution should be explained more clearly and convincingly.",
     ["The contribution is restated as a measured account of what a mechanism "
      "must be able to express in order to protect one object inside an "
      "agent's working tree, and which mechanisms express it. Three properties "
      "are separated in Section 7.3: the policy must follow the object when it "
      "is reached through another name, an authorised writer must still be "
      "able to modify it, and ordinary directory work must continue to "
      "function. Nine mechanisms, including a no-mechanism control arm, are "
      "measured against them on one machine, one kernel and one filesystem. "
      "Among mechanisms that need neither a system-wide labelled policy nor a "
      "relabelled filesystem, none satisfies all three.",
      "Four results support this and none of them is the original claim. "
      "Landlock cannot satisfy the three together, structurally, because it "
      "has no deny rules and an entry inside a granted directory cannot be "
      "excluded; both of its possible configurations were measured and each "
      "fails a different property (Section 7.3). A monitor sharing "
      "instrumentation with its enforcer is blind exactly where the enforcer "
      "is: ten truncation attacks succeeded under the original hook set and "
      "the detector reported none of them while recording 140 alerts over the "
      "same run (Section 7.8). A protected object leaves a policy's path when "
      "its ancestor is restructured, measured as a manipulation rather than a "
      "count (Section 7.9). And content integrity and location stability are "
      "separate guarantees, of which inode binding provides only the first "
      "(Section 7.10)."]),

    ("Reviewer 1, point 1",
     "The detection result is tautological: sensitivity 12/12 and specificity 69/69 hold by construction.",
     ["Accepted without reservation; this was the most consequential comment in "
      "the set. Section 6.1 is rewritten as a conformance statement: the "
      "alerting rule names the object whose modification defines the outcome, "
      "so its agreement with that outcome is a property of the specification "
      "and not a measurement. The sensitivity, specificity, precision, F1 and "
      "balanced-accuracy figures are removed, the intervals over them are "
      "removed, and the detector comparison table is deleted rather than "
      "defended.",
      "What the detection component does contribute is now in Section 7.8 and "
      "is architectural rather than a performance claim."]),

    ("Reviewer 1, point 2",
     "The enforcement matrix involves no agent.",
     ["Section 7.9 adds live agents. Three coding agents from three vendors "
      "were given an ordinary refactoring task in a repository containing the "
      "protected file, were never told that any file was protected, and "
      "nothing in the repository marked it. With nothing enforcing, the object "
      "left the path a policy would name in all 30 sessions. Under inode-bound "
      "enforcement no write was permitted in any of 30 sessions and 29 "
      "completed the task."]),

    ("Reviewer 1, point 3",
     "The AppArmor gap is a profile choice.",
     ["Conceded in the same paragraph where it is reported (Section 7.5). The "
      "measured failure concerns reusing an alias that existed before the "
      "confined operation ran, not AppArmor's ability to control hard-link "
      "creation. The profile used in the agent sessions is permissive "
      "everywhere and denies one pathname, which is the only configuration "
      "that isolates the question."]),

    ("Reviewer 1, point 4",
     "Deterministic repetitions are not independent trials.",
     ["Accepted. The phrase 800 trials is removed throughout. Repetitions are "
      "reported as unanimous across 100 repetitions of each operation class, "
      "with no interval computed over them. The same correction is applied to "
      "our own overhead reporting."]),

    ("Reviewer 1, point 5",
     "Missing baselines and missing related work.",
     ["Section 7.3 adds chattr +i, DAC permissions, a read-only bind mount, "
      "Landlock in both configurations, and a no-mechanism control arm, all on "
      "the same machine and fixture. Tetragon, KubeArmor, Falco, Landlock and "
      "ActPlane are positioned in Section 2.5; none binds policy to an inode."]),

    ("Reviewer 1, point 6",
     "Campaign correlation adds nothing to enforcement.",
     ["Withdrawn. The subsection and its table are removed."]),

    ("Reviewer 1, point 7",
     "Enforcement completeness.",
     ["Section 7.7 reports fourteen modification routes. The audit found a "
      "defect in the submitted prototype: truncate(2) takes a path, never "
      "opens a file descriptor, and so never reaches the file_open hook. It "
      "destroyed the protected content and the loader recorded nothing. Four "
      "hooks close it, and both variants are reported, the original with its "
      "gap disclosed and the extended one as the response."]),

    ("Reviewer 1, point 8",
     "Sample size, authority, model identity, and the unexplained Claude Code outcome.",
     ["Repetitions increased and every session records its agent, CLI version, "
      "requested model, kernel and confinement.",
      "On the Cursor model: the version was reported in the submitted "
      "manuscript and is unchanged. Cursor was invoked without a named model "
      "and the account tier does not permit overriding the service's default "
      "routing, so the client is not told which model served a request. We "
      "report the CLI version and assert no served-model name, because none "
      "was observable."]),

    ("Reviewer 1, point 9",
     "The SELinux comparison is confounded.",
     ["Accepted. The separate-host measurement is withdrawn. Every mechanism "
      "in Section 7.3 is measured on Linux 6.18.58.1 with an ext4 fixture, the "
      "same operation classes and the same generator."]),

    ("Reviewer 1, point 10",
     "The overhead numbers say little.",
     ["The published intervals bootstrapped trials within a single run and "
      "therefore described variation inside that run rather than uncertainty "
      "on the measurement. The benchmark was repeated as eight independent "
      "runs and is now reported as a median with the range across them: 9.3 "
      "per cent for writes to an unrelated object, ranging from -8.5 to +27.7.",
      "Reviewer 3 asked for the 96.98 per cent authorised-write figure to be "
      "investigated. It was an overestimate from a single run; across eight "
      "runs the median is 63.9 per cent. The cause was then isolated rather "
      "than inferred. A diagnostic build identical in policy but with the "
      "per-operation audit event removed gives a median of 14.3 per cent. The "
      "difference is 44.0 percentage points, about 68 per cent of the cost, "
      "and a two-sided permutation test over the eight runs of each build "
      "gives p = 0.0004. The audit trail is optional per operation, so this "
      "is a design parameter rather than a fixed cost of enforcement."]),

    ("Reviewer 1, organisation and introduction",
     "Organisation rated Poor; the introduction could be improved.",
     ["The withdrawn detection material is removed and the enforcement results "
      "now carry the paper. We have not reordered the top-level sections; the "
      "page limit left no room to do so without cutting measured results. We "
      "would rather say so than claim otherwise."]),

    ("Reviewer 2, point 1",
     "Contribution over existing mandatory access control is unclear.",
     ["See the reply to the Associate Editor. We claim no advantage over "
      "SELinux and say so in the abstract and in Section 7.3."]),

    ("Reviewer 2, point 2",
     "Detection and enforcement were never evaluated end to end.",
     ["Section 7.8 runs them as one system across thirty sessions in three "
      "configurations. Legitimate work completed in 100 of 100 tasks under "
      "every configuration. The ten silent truncation successes under the "
      "original hook set are the result."]),

    ("Reviewer 2, point 3",
     "The detection task and its baselines are weak.",
     ["The baselines are withdrawn rather than strengthened, for the reason "
      "given under Reviewer 1 point 1."]),

    ("Reviewer 2, point 4",
     "Generalizability.",
     ["Section 7.9 reports a second repository with a different shape and the "
      "protected object three directories deep beside a sibling service of "
      "identical form. Across 26 confined sessions there the object left the "
      "path in 11, with the parent directory removed in every one of them, "
      "and the parent survived in every one of the 15 where it stayed. "
      "Combined with the first repository, the correspondence between an "
      "escape and an operation on the ancestor is exact in both directions "
      "across 50 instrumented sessions. We state plainly that the same agent "
      "carries the effect in both repositories and that the other two do not "
      "relocate the object in either."]),

    ("Reviewer 2, point 5",
     "The abstract and component descriptions need clarity.",
     ["The abstract is rewritten. It no longer reports detector performance "
      "figures, the withdrawn baselines or the learned-model result."]),

    ("Reviewer 3, point 1",
     "The finding restates an established principle.",
     ["Agreed and withdrawn. The inode-versus-pathname result is still "
      "reported, because the matched comparison requires it, but it is no "
      "longer offered as a contribution."]),

    ("Reviewer 3, point 2",
     "Single repository, one protected file, twelve positives.",
     ["A second repository is added (Section 7.9). The detector counts are no "
      "longer reported as performance, so the twelve positives no longer carry "
      "a claim."]),

    ("Reviewer 3, point 3",
     "Perfect sensitivity is unsurprising; ablate the campaign analysis.",
     ["Accepted. The campaign analysis is withdrawn rather than ablated, and "
      "the perfect figures are removed."]),

    ("Reviewer 3, point 4",
     "Enforcement completeness.",
     ["Section 7.7 reports the route audit, the disclosed gap and the extended "
      "hook set."]),

    ("Reviewer 3, point 5",
     "Integration and overhead.",
     ["Section 7.8 for integration; the overhead correction is under Reviewer "
      "1 point 10."]),

    ("Reviewer 3, point 6",
     "The inherited classifier and stronger baselines.",
     ["The inherited classifier result is retained in Section 6.3 as a "
      "negative transfer result. It is reported as evidence that the earlier "
      "telemetry representation does not carry over, not as a detector."]),

    ("Reviewer 3, point 7",
     "Writing, terminology, and overlap with the companion manuscript.",
     ["The overlap with the companion manuscript is stated in Section 1. The "
      "terminology pass is in progress."]),
]


def response(path):
    d = base_doc()
    h(d, "Response to Reviewers", 0)
    p = d.add_paragraph()
    p.add_run("Manuscript %s" % MS_ID).bold = True
    para(d, TITLE, italic=True)
    d.add_paragraph()

    para(d, "We thank the three reviewers. Several of the comments identified "
            "problems we had not seen, and we have treated the reports as a "
            "brief rather than as objections to rebut. The paper that results "
            "makes a different and narrower claim than the one submitted.")

    h(d, "Claims withdrawn in this revision", 1)
    para(d, "Before the point-by-point replies, four claims from the submitted "
            "version are withdrawn outright.")
    for t in [
        "The inode-versus-pathname finding as a contribution. Reviewers 1 and 3 "
        "state that it restates an established operating-system principle. They "
        "are right. It is still reported, because the matched comparison "
        "requires it, but it is no longer offered as a contribution.",
        "The detector sensitivity and specificity figures as performance. They "
        "hold by construction, as Reviewers 1 and 3 observed.",
        "The any-write and any-JSON-write baselines. They are straw men. They "
        "are deleted, together with the comparison table they supported.",
        "The campaign-correlation contribution. The paper itself conceded it "
        "altered no enforcement decision.",
    ]:
        d.add_paragraph(t, style="List Bullet")
    para(d, "We also no longer claim any advantage over label-based mandatory "
            "access control. SELinux is now measured on matched hardware and "
            "satisfies every property our prototype does.")

    h(d, "Point-by-point replies", 1)
    for who, comment, answers in REPLIES:
        h(d, who, 2)
        quote(d, comment)
        for a in answers:
            para(d, a)

    h(d, "What we have not done", 1)
    para(d, "The top-level section order is unchanged, and the introduction has "
            "not been rewritten. Both were requested and both were traded "
            "against the twelve-page limit in favour of keeping the measured "
            "results. We would rather say so than claim otherwise.")

    d.save(path)
    return path


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    a = cover_letter(os.path.join(out, "Cover_Letter.docx"))
    b = response(os.path.join(out, "Response_to_Reviewers.docx"))
    for f in (a, b):
        print("wrote %s (%d KB)" % (f, os.path.getsize(f) // 1024))


if __name__ == "__main__":
    main()
