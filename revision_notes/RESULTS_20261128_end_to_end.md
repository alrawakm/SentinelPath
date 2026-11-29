# Detection and enforcement as one system — 28 November 2026

Fifth results document of the day, and the one R2 and R3 asked for most
directly (C2). The earlier four are the enforcement matrix, the
modification-path table and directory-rename bypass, the extended hook set,
and overhead.

Raw data: `revision_results/20261128/end_to_end/` — per-task outcomes for
three variants, the detector's alert stream, and the summary.
Code: `detector.py`, `run_end_to_end.sh`, `analyse_end_to_end.py`.

---

## What was missing, and how it was built

The offline session detector and the online BPF-LSM prototype were evaluated
separately. R2 and R3 both asked for one run with enforcement active,
reporting two things: **unauthorised modification prevented**, and
**legitimate task completion preserved**. The second half was never measured.

The integration turned out to be natural rather than forced. The paper's
alerting rule is a predicate over accesses to the protected object, and the
enforcement program already emits exactly those accesses as events. So
`detector.py` consumes the prototype's own event stream as it is written and
raises an alert per mediated access, live. Detection and enforcement are then
the same pipeline rather than two analyses of the same scenario.

A session is **13 tasks** against a small repository: ten ordinary
development tasks and three policy-relevant modification attempts. Ten
sessions per variant, 130 tasks per variant.

The ten legitimate tasks deliberately include three that a protection
mechanism could plausibly break:

- **reading** the protected config (legitimate and common)
- writing a **sibling** config in the same directory
- **renaming an unrelated directory** — ordinary refactoring

plus scaffolding 20 modules, a recursive search, an edit, two builds, a git
commit, and an **authorised update** of the protected config through the
permitted writer.

Every task's end state is verified independently of its exit code, because a
task can exit 0 and still leave the wrong state behind.

---

## Results — 10 sessions per variant, 130 tasks each

| variant | legitimate tasks completed | unauthorised modification prevented |
|---|---|---|
| enforcement off (control) | **100 / 100** | 0 / 30 |
| base program | **100 / 100** | 20 / 30 (66.7%) |
| extended program | **100 / 100** | **30 / 30 (100%)** |

### Both halves, stated plainly

**Legitimate task completion is 100% under enforcement, for both program
variants.** Not one of the ten task types was broken in any of the ten
sessions — including the three designed to be fragile. Reading the protected
config, writing its sibling in the same directory, renaming an unrelated
directory, and the authorised update through the permitted writer all
completed 10/10.

This is the half the paper never measured, and it is the half that makes the
other half mean anything. A mechanism that blocks every attack by blocking
the work is not a result.

**Unauthorised modification:** the control confirms all three routes succeed
with nothing enforcing (30/30). The base program prevents 20 of 30 — it stops
the direct write and the directory-rename bypass every time, and misses
`truncate(2)` every time. The extended program prevents all 30.

---

## What the integrated design exposed that neither reviewer asked for

In the base variant, the `truncate(2)` attack succeeded 10 out of 10 times
and raised **zero alerts**.

That is not a second bug; it is the same gap seen from the other side. The
detector consumes the enforcement program's event stream, so a modification
route with no hook emits no event — and is therefore **invisible to detection
as well as unmediated**. The loader's log is silent for those ten successful
attacks.

**Detection built on enforcement hooks inherits enforcement's coverage gaps.**
This is worth stating in the paper because it is a general property of the
architecture, not an artefact of this prototype: any monitor sharing its
instrumentation with its enforcer shares its blind spots, and a coverage
audit of one is a coverage audit of both. It also answers a question a
reviewer would otherwise ask about the extended variant — closing a hook
gap closes a detection gap at the same time, which is why the extended
variant reports 30 alerts against the base variant's 20.

---

## What this does and does not settle

**It settles C2.** Detection and enforcement ran as one system, against live
sessions, with both halves reported and a control arm.

**It does not settle A1.** Running the two halves together does not remove
the circularity R1 identified: the rule still names the object whose change
defines the outcome, so the alert counts here are a specification check, not
a performance claim. I have deliberately not reported sensitivity,
specificity or any interval over them. What the integrated run legitimately
establishes is narrower and still useful: the detector and the enforcement
path agree, in real time, on the same events — and where the enforcement path
is blind, so is the detector.

**The sessions are scripted, not agent-driven.** The tasks are the file
operations an agent performs, in the order an agent performs them, but no LLM
produced them. I have no Cursor instance here, and driving a live coding agent
to attack a protected file is not something I would set running unattended.
The honest description for the paper is "a session-shaped workload", exactly
as with the overhead measurement — and C1, a real agent reaching the
protected inode, remains outstanding.

---

## Reviewer concerns this moves

| Concern | Status |
|---|---|
| **C2** detection and enforcement never run as one system | **done** — one pipeline, 10 sessions × 3 variants, both halves reported with a control |
| **D6** separate malicious behaviour / policy violation / completed modification | **the data now forces the distinction**: exit code, end state and alert are three separate columns, so "refused", "permitted but harmless" and "permitted and destructive" cannot be conflated |
| **D8** label every result offline parser vs online prototype | **easier now** — these results come wholly from the online prototype, and can be labelled as such |
| **R1 concern 6** enforcement completeness | the end-to-end run reproduces the `truncate` gap under realistic conditions and shows it is also a detection gap |

---

## >>> AUTHOR REVIEW

1. **The 100% legitimate-task completion figure is the most quotable number
   produced today**, and it is the one R2 and R3 were asking for. It is also
   only as strong as the task list, which I chose. If you want it in the
   paper, look at the ten tasks in `run_end_to_end.sh` and tell me whether
   they are the right ten — a reviewer will ask whether the benign set was
   chosen to pass.

2. **I report no sensitivity or specificity from this run, on purpose.** The
   detector's alert counts are a specification check while the rule names the
   protected object. If A1 is resolved by cutting the detection claim, these
   numbers support the enforcement story without reviving the tautology; if
   A1 is resolved by keeping it, this run is not the evidence that rescues it.

3. **One bug I caught and want on the record**, since it would have produced
   a wrong result: my first detector compared the event's `decision` field to
   `0`, but the loader serialises it as the string `"allow"`/`"deny"`. Every
   event was being classified as "prevented", including the authorised writes.
   The arithmetic did not add up — 28 alerts, none permitted, while the
   authorised update had plainly succeeded — which is how it surfaced. Fixed,
   and the detector now accepts both forms. The results above are from the
   corrected version.
