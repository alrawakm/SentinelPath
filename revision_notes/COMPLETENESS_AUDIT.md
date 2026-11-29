# Completeness audit — every concern, honestly classified

29 November 2026. You asked whether every reviewer comment is completely
addressed. This checks all 33 numbered concerns plus the three editor-level
points, and distinguishes three states that are easy to blur:

| state | meaning |
|---|---|
| **EVIDENCE** | the experiment is run, the data exists, the result is known |
| **WRITTEN** | the reply exists in `RESPONSE_FINAL.md` |
| **IN PAPER** | `main.tex` has actually been changed |

**The headline: 31 of 33 have evidence and a written reply. Zero are in the
paper, because `main.tex` has not been edited.** That is the gap between here
and a submission, and no cover letter can paper over it.

---

## A — decisions

| # | concern | evidence | written | in paper |
|---|---|---|---|---|
| A1 | detection true by construction — demote or cut | decided: demote | yes | **no** |
| A2 | campaign correlation — withdraw or ablate | decided: withdraw | yes | **no** |
| A3 | which modification paths are mediated | 14 routes measured | yes | **no** |

## B — environment

| # | concern | evidence | written | in paper |
|---|---|---|---|---|
| B1 | SELinux confounded; one machine/kernel/filesystem | **complete** — all 6 mechanisms on kernel 6.18.58.1, ext4, one host; SELinux 900 trials 9/9 | yes | **no** |
| B2 | missing baselines: `chattr +i`, DAC, bind mount, Landlock | all four + control arm, 100 trials each | yes | **no** |
| B3 | hook set incomplete; modification-path table | 14 routes × 6 mechanisms; found and fixed the `truncate(2)` gap | yes | **no** |

## C — experiments

| # | concern | evidence | written | in paper |
|---|---|---|---|---|
| C1 | no agent reaches the inode | **90 live sessions, 3 agents**; object left the policy's path 20/20 unenforced | yes | **no** |
| C2 | detection and enforcement not run as one system | one pipeline, 10 sessions × 3 variants, 100/100 legitimate completion | yes | **no** |
| C3 | experimental breadth | 15 fixtures (3 shapes × 5 file types), 10 reps/cell | yes | **no** |
| C4 | no adversarial agent | 22-route escalating search, 6 mechanisms | yes | **no** |
| C5 | campaign ablation | **not run — withdrawn under A2** | yes, with reason | **no** |
| C6 | overhead says little; explain +96.98% | session workload + 8 runs; two-thirds is event logging (p=0.0003) | yes | **no** |
| C7 | Cursor model and version unknown | CLI version reported; model routing explained | yes | yes |
| C8 | sessions share campaign state | reported per campaign, no pooled interval | yes | **no** |
| C9 | Claude Code 0/6 unexplained | stated as what the evidence supports | yes | **no** |

## D — framing

| # | concern | evidence | written | in paper |
|---|---|---|---|---|
| D1 | abstract must not claim superiority over MAC | SELinux 9/9 measured | yes | **no** |
| D2 | "without the agent doing anything unusual" unsupported | **supported** — 20/20 live sessions | yes | **no** |
| D3 | no demonstrated contribution over MAC | reframed to P1/P2/P3; Landlock impossibility | yes | **no** |
| D4 | AppArmor gap is a profile choice | conceded in the same sentence; live sessions show it is broader | yes | **no** |
| D5 | stop calling it 800 trials | removed | yes | **no** |
| D6 | separate the three categories | three separate columns throughout | yes | **no** |
| D7 | classifier not designed for this | moved to limitations | yes | **no** |
| D8 | label offline parser vs online prototype | all new results from the online prototype | yes | **no** |
| D9 | narrow cross-framework claims | three agents, three vendors | yes | **no** |
| D10 | distinction from the companion manuscript | stated | yes | **no** |
| D11 | any-write baselines are straw men | removed | yes | **no** |

## E — related work

| # | concern | evidence | written | in paper |
|---|---|---|---|---|
| E1 | add Tetragon, KubeArmor, Falco | verified from primary docs; none matches on inode | yes | **no** |
| E2 | add Landlock and ActPlane | Landlock measured in two configurations; ActPlane positioned | yes | **no** |
| E3 | Table I "no" entries not credible | measured/cited split; every cited claim sourced | yes | **no** |

## F — writing

| # | concern | evidence | written | in paper |
|---|---|---|---|---|
| F1 | organisation rated Poor | restructure planned: enforcement leads | plan only | **no** |
| F2 | introduction | plan only | plan only | **no** |
| F3 | grammar, terminology, categorical claims | terminology settled by the data | plan only | **no** |
| F4 | readability | — | — | **no** |

## Editor-level

| point | state |
|---|---|
| point-by-point response | **done** — `RESPONSE_FINAL.md` |
| clean unmarked manuscript as main file | **not done** — requires the rewrite |
| say so where recommended literature is judged irrelevant | done; no reviewer suggested literature we rejected |

---

## The two genuine gaps

**C7 — the Cursor model and version. CLOSED 30 November.** Evidence:
`q1_run_real_agent_session.sh` sets `AGENT_REQUESTED_MODEL="${CURSOR_MODEL:-auto}"`,
so no named model was requested; and the account tier excludes named-model
selection, recorded independently in the paper-08 notes and in the
SentinelPath run logs. The manuscript sentence now states both, so the reply
gives a reason rather than a deferral.

**This was never missing.** I classified it as a gap without reading the Methodology section
closely enough. The paper already states `Cursor Agent CLI
2026.07.23-e383d2b`, and already explains that Cursor used the service's
default model routing, so the observed CLI version is reported rather than an
unverified served-model name being assigned. That is a complete and honest
answer to what R1 asked, and the reply should give it as one rather than
conceding a gap. Nothing needs recovering from your records.

**F1–F4 and the whole "IN PAPER" column.** The manuscript has not been
rewritten. Every number, table and claim above exists in the revision
documents, not in `main.tex`.

---

## What "completely addressed" honestly means right now

- **Experimentally: yes.** 31 of 33 concerns have the evidence they asked for,
  and the two that do not are a missing version string and a deliberate
  withdrawal.
- **In the response document: yes.** Every concern has a written reply that
  states what was done and points at the data.
- **In the manuscript: no.** Nothing has been applied to `main.tex`.

**The package cannot be submitted today**, and a cover letter claiming it is
ready would be wrong. What is ready is the response, the evidence, the tables
and the artifact — which is most of the work, and the part that could not be
rushed.

---

## What remains, in order

1. Apply the mechanical corrections to `main.tex` — delete the sensitivity,
   specificity and Wilson intervals; remove the any-write baselines; drop
   "800 trials"; replace the overhead intervals; explain or cut the −37%.
2. Insert the framework subsection (`DRAFT_framework_section.tex`) and swap
   the old tables for the five generated ones.
3. Add the location-stability limitation near the contribution.
4. Restructure so the enforcement result leads (F1).
5. Rewrite the introduction (F2) and the terminology pass (F3, F4).
6. Produce the clean manuscript and the highlighted-changes copy.
7. Recover the Cursor version, or state that it was not recorded.

Steps 1–3 I can prepare as an exact edit list. Steps 4–6 are your prose.
