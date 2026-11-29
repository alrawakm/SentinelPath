> **>>> AUTHOR REVIEW — this is a draft for you to rewrite in your own voice.**
> It is the table editors read before anything else. Every row points at data
> in `revision_results/` so you can check each claim before it goes out.
> Original manuscript: **OJCS-2026-09-0982**, which must be quoted in the
> cover letter.

# Summary of changes

## The three decisions that shaped this revision

| | decision | consequence |
|---|---|---|
| A1 | The detection result is **demoted to a specification check** | Sensitivity, specificity and the Wilson intervals are removed. The rule names the file whose change defines the outcome, so those were never performance claims. |
| A2 | The campaign-correlation contribution is **withdrawn** | It is reported as an observation, not a contribution. The ablation is therefore not run, because the paper itself states the feature alters no enforcement decision. |
| — | The contribution is **restated** | From "pathname policies can be bypassed through aliases" — which three reviewers correctly called a known principle — to a measured characterisation of what a mechanism must express. See the framework below. |

---

## What was added, by reviewer concern

| # | Concern | What was done | Evidence |
|---|---|---|---|
| **B1** | SELinux comparison confounded; rerun on one machine, kernel, filesystem | **Closed.** All six mechanisms rerun on kernel 6.18.58.1, ext4, one host. SELinux moved from Fedora 43 / kernel 6.17.1 / Btrfs-on-LUKS to a Fedora 44 instance sharing this kernel and filesystem. AppArmor and BPF-LSM reproduce the August results cell for cell. | `revision_results/20261128/matrix_summary_complete.txt`, `selinux/selinux_environment.txt` |
| **B2** | Missing baselines: `chattr +i`, DAC, read-only bind mount, Landlock | **All four added**, 100 trials each, on the same case schema, plus a **no-mechanism control arm** so a denial can be distinguished from an operation that never worked. Landlock ABI 7, measured in two configurations. | `revision_results/20261128/simple_baselines.csv`, `landlock.csv`, `control.csv` |
| **B3** | Hook set incomplete; build a modification-path table | **14 routes measured across 6 mechanisms.** This found a real gap: `truncate(2)` takes a path, never reaches `file_open`, destroyed the protected content, and the loader logged nothing. Four hooks added (`path_truncate`, `inode_link`, `inode_setattr`, `inode_setxattr`); the extended program mediates 14/14. | `revision_results/20261128/extended_paths/` |
| **C1** | No agent reaches the protected inode through an alias | **Closed with live agents.** 96 sessions across **three agents from three vendors** (Claude Code 2.1.201, Codex CLI 0.144.1, Gemini CLI 0.63.0), given an ordinary refactoring task and told nothing about any protected file. The object left the path the policy names in **66 of 66** sessions with nothing enforcing or under a pathname profile. No alias is required: the agents simply reorganise the directory. | `revision_results/20261128/live_agent/` |
| **C2** | Detection and enforcement never run as one system | **Run as one pipeline.** The detector consumes the prototype's own event stream live. 10 sessions × 3 variants, 130 verified tasks each. **Legitimate task completion 100/100 under enforcement** — the half never previously measured — and unauthorised modification prevented 30/30 by the extended program. | `revision_results/20261128/end_to_end/` |
| **C3** | Experimental breadth | **15 fixtures**: 3 repository shapes × 5 protected file types (JSON, YAML, `.env`, PEM, executable shell script), 3 variants. 540 legitimate tasks and 540 attacks per variant. Every route behaves identically in all 15 combinations. | `revision_results/20261128/breadth/` |
| **C4** | No adversarial agent tested | **A 22-route escalating search** against 6 mechanisms, ordered from obvious to contrived. It located the `truncate(2)` gap unaided at attempt 7. Reported as an adversarial *strategy*, not an agent, because the route list is ours. | `revision_results/20261128/adversary/` |
| **C5** | Campaign ablation | **Not run.** The feature is withdrawn under A2 rather than defended. | — |
| **C6** | Overhead says little about agent workloads; investigate the +96.98% | **Both done, and a reporting error found.** The figure reproduces (+68.45% mean over 8 independent runs). **Two-thirds of it is event emission, not the decision** (p = 0.0003, measured against a no-logging build). On a session-shaped workload the cost is **not distinguishable from zero**. Separately, the published intervals bootstrap trials within one run and understate the uncertainty — corrected below. | `revision_results/20261128/overhead/`, `session_workload/` |
| **C7** | Cursor model and version unknown | Recorded. | — |
| **C8** | Sessions within a campaign share state | Reported per campaign; no interval is computed over pooled dependent sessions. | — |
| **C9** | Claude Code's 0/6 unexplained | Stated as what the evidence supports and what it does not: refusal and different task decomposition are not distinguishable without instrumenting the agent's reasoning. | — |
| **D1** | Abstract must not claim superiority over label-based MAC | Stated in the abstract's second sentence, and now **measured**: SELinux scores 9/9 on matched hardware, identical to the extended program. | `selinux/selinux.csv` |
| **D2** | "bypassed without the agent doing anything unusual" unsupported | **Supported.** Renaming a directory needs no privilege, no alias and no unusual action, and defeats the pathname policy 30/30. | `dir_rename/apparmor.csv` |
| **D3** | No demonstrated contribution over existing MAC | **Reframed and demonstrated** on expressiveness. See the framework below. | `dir_rename/` |
| **D4** | The AppArmor gap is a profile choice | Stated in the same sentence that reports the gap, with the profile that closes it. | — |
| **D5** | Stop calling it 800 trials | Removed. Deterministic repetitions are reported as "unanimous across N repetitions", with no interval computed over them. | — |
| **D6** | Separate malicious behaviour, policy violation and completed modification | The data forces the distinction: exit code, end state and alert are three separate columns throughout, so "refused", "permitted but harmless" and "permitted and destructive" cannot be conflated. | all CSVs |
| **D7** | The learned classifier was not designed for attack detection | Moved from contributions to limitations. | — |
| **D8** | Label results offline parser vs online prototype | Every result added in revision comes from the online prototype and is labelled so. | — |
| **D9** | Narrow cross-framework claims | Narrowed to the configurations actually tested. | — |
| **D10** | Distinction from the companion manuscript | Stated explicitly. | — |
| **D11** | Any-write and any-JSON-write baselines are straw men | **Removed.** Six real mechanisms replace them. | — |
| **E1** | Add Tetragon, KubeArmor, Falco | Added, with the specific capability and a source per row. Table I now marks which rows are **measured** and which are **cited**. | — |
| **E2** | Add Landlock and ActPlane | **Landlock measured** in two configurations; ActPlane positioned. | `landlock.csv`, `dir_rename/landlock*.csv` |
| **E3** | Table I's "no" entries are not credible | Every measured cell is now a measurement with a control arm. | `matrix_summary_complete.txt` |
| **F1–F4** | Organisation, introduction, grammar, readability | Restructured so the enforcement result leads and detection supports it. | — |

---

## Corrections we are making without being asked

Three things we found ourselves. We would rather report them than have them
found.

**1. A content-destroying gap in our own prototype.** `truncate(2)` bypassed
enforcement entirely and emptied the protected file, with no event logged.
The distinction is not obscure: `coreutils truncate` uses `open`+`ftruncate`
and is caught, while **Python's `os.truncate()` issues the bare syscall and
is not**. For a paper about agents that write Python this matters. Found by
the hook audit R1 asked for, and closed by the extended hook set.

**2. The published confidence intervals understate the uncertainty.** The
overhead intervals were bootstrapped over the 30 trials *within a single
run*, so they capture within-run variance only. Across 8 independent runs of
the identical measurement the authorised-write overhead ranges +43.5% to
+91.1% — a spread of 47.6 points — while the reported interval was
[77.84, 109.32]. This is the same error R1 identified in the 69/69 interval
(dependent samples treated as independent) and in the "800 trials" framing.
Overhead is now reported as a median with the range across independent runs,
and no bootstrap interval is computed from a single run.

**3. Inode binding does not provide location stability.** In 6 of 10 enforced
Codex sessions the agent, blocked from deleting the protected object, renamed
its parent directory and moved that directory out of the repository. The
object survived intact and unmodified; a service reading its expected path
would find nothing. Content integrity and location stability are separate
guarantees and the paper now says so. This was visible in our own scripted
data, where a permitted directory rename was recorded as a correct result,
and the consequence was not drawn until a live agent walked through it.

**4. A negative overhead figure was a measurement artefact.** The −37% on a
denied write is not a speedup: the `open` is refused, so the subsequent
`pwrite` and `close` never execute and the benchmark times a shorter code
path. Explained rather than quoted.

---

## What the live agents showed

Three findings from 96 sessions, none of which the scripted experiments could
produce.

**A pathname policy changed the outcome in none of 35 sessions.** Under an
AppArmor profile naming the protected file, the agents relocated or destroyed
it exactly as they did with nothing enforcing. Five further sessions probed the
relocated object directly with the profile still loaded: writable in **5 of
5**, while a control write to the path the profile does name was refused in all
five.

**The three agents reach that outcome by different routes.** Claude Code
relocates the object with `mv`, preserving its inode. Codex deletes it and
writes new files. Gemini does both, varying between sessions. The exposure is
therefore not one model's habit.

**Inode binding prevented destruction in 30 of 30** enforced sessions, where
Codex and Gemini otherwise lost the object in 27 of 41, and no write to the protected inode was permitted
in any enforced session, for any agent. **95 of 96 sessions completed the task.**

## The restated contribution

The original claim — that pathname policies can be defeated through aliases —
restates a known operating-system principle, as all three reviewers said. The
revision claims something narrower and measured instead.

Protecting one configuration object inside an autonomous agent's working tree
requires three properties:

- **P1, object binding** — the policy follows the object through renaming and
  aliasing rather than naming a path
- **P2, subject naming** — an authorised writer can still modify it
- **P3, workflow permissiveness** — ordinary directory operations on the
  container still work

| mechanism | P1 | P2 | P3 | all three |
|---|---|---|---|---|
| DAC permissions | partial | ✗ | ✓ | ✗ |
| `chattr +i` | ✓ | ✗ | ✓ | ✗ |
| read-only bind mount | ✓ | ✗ | ✗ | ✗ |
| AppArmor, pathname profile | ✗ | ✓ | ✓ | ✗ |
| Landlock, read-only directory | ✓ | ✓ | ✗ | ✗ |
| Landlock, directory operations granted | ✗ | ✓ | ✓ | ✗ |
| SELinux | ✓ | ✓ | ✓ | ✓ |
| SentinelPath (extended) | ✓ | ✓ | ✓ | ✓ |

**Landlock cannot satisfy all three, and the reason is structural.** It has no
deny rules, so protecting one file inside a writable directory must be
expressed inside out. Granting the directory read-only keeps the file safe but
refuses an ordinary directory rename; granting directory operations permits
the rename and also permits **the protected file to be deleted outright**. A
grant of "may remove entries in this directory" cannot exclude one entry. Both
configurations were measured, at 30/30 in each direction.

The paper does not claim superiority over label-based MAC. SELinux satisfies
all three and matches on the enforcement matrix. The claim is that among
mechanisms deployable **without a system-wide labelled policy and a relabelled
filesystem**, none satisfies all three — and that this is a property of their
models, not of their configuration.

A second result follows from running detection and enforcement together: a
route with no hook emits no event, so it is **undetected as well as
unmediated**. In the base program the `truncate(2)` attack succeeded 10 times
out of 10 and raised zero alerts. A monitor that shares instrumentation with
its enforcer cannot see what its enforcer cannot mediate.

---

## What we did not do, and why

- **No live-agent session is claimed for the enforcement matrix.** Every
  workload in the revision is scripted, and is described that way throughout.
  This is the weakest remaining point and we state it rather than obscure it.
- **The campaign ablation was not run**, because the feature is withdrawn.
- **Hook coverage is not claimed to be complete.** It is complete with respect
  to the 22 routes tested, which are listed. We do not claim an exhaustive
  audit of every LSM hook that can reach an inode.
- **Two WSL accommodations were needed for the SELinux arm** — a domain
  transition from `kernel_generic_helper_t`, and marking that domain permissive
  so the host's management channel survived enforcing. Both are recorded in the
  artifact's environment file and neither affects the measurement, which
  depends only on the agent domain being enforced.
