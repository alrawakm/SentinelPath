# SentinelPath — every reviewer concern, consolidated

From OJCS-2026-09-0982, 28 November 2026. Three reviewers plus the Associate
Editor. Duplicates merged, ordered by execution sequence rather than by
reviewer, so this doubles as the work list.

**Legend.** Type: **DEC** a decision only you can make · **ENV** environment or
infrastructure · **EXP** an experiment · **FRM** a framing or claims change ·
**WRT** writing. Effort is your time at full-time pace.

---

## A. Decisions — day 1, before any code

| # | Concern | Raised by | Effort |
|---|---|---|---|
| A1 | **Detection result is true by construction.** The rule names the file whose change defines ground truth, so 12/12 and 69/69 hold by design and the Wilson interval is not a performance claim. **Demote to a specification check, or cut.** | R1, R3 | 1 h |
| A2 | **Campaign correlation changes no enforcement decision** — the paper says so itself; the online path uses a device-inode match only. **Withdraw the novelty claim, or run the ablation and defend it.** | R1, R2, R3 | 1 h |
| A3 | **Which modification paths will be mediated**, and which declared out of scope with a stated reason. Declaring is acceptable; silence is what drew the comment. | R1, R3 | 1 h |

Nothing else can start until these three are settled.

---

## B. Environment and infrastructure — week 1

| # | Concern | Type | Raised by | Effort |
|---|---|---|---|---|
| B1 | **The SELinux comparison is confounded.** AppArmor and BPF-LSM on WSL2/ext4; SELinux on Fedora/Btrfs, different kernel, author-written policy. Rerun everything on one machine, one kernel, one filesystem. Ship the SELinux policy in the artifact. | ENV | R1 | 2 d |
| B2 | **Missing simple baselines:** `chattr +i`, DAC permissions, read-only bind mount, **Landlock**. Each protects the inode regardless of name. Landlock needs kernel ≥ 5.13 — check first. | ENV | R1, R3 | 1–2 d |
| B3 | **Hook set incomplete.** Covered: `file_open`, `file_permission`, `inode_unlink`, `inode_rename`. Missing or undiscussed: truncate, setattr, mmap writes, xattr, link creation, parent-directory renames, bind mounts, inherited file descriptors, concurrent operations, namespace changes, inode lifecycle. Build a modification-path table: every path, mediated or not, by which hook, and why not. | ENV | R1, R3 | 3–4 d |

**B1 is the hard dependency.** Every enforcement number in the paper rests on
it. Start it in week 1, not later.

---

## C. Experiments — week 2

| # | Concern | Raised by | Effort |
|---|---|---|---|
| C1 | **No agent ever reaches the protected inode through an alias.** The abstract's claim that a pathname policy can be bypassed "without the agent doing anything unusual" is therefore unsupported, and the title is not backed by the experiments. Run an agent session reaching the inode through an alias it did not create, under every mechanism. | R1 | 2 d |
| C2 | **Detection and enforcement were never run as one system.** Need an end-to-end run with enforcement active, reporting both that unauthorised modification is prevented **and** that legitimate task completion survives. | R2, R3 | 3 d |
| C3 | **Experimental breadth.** One synthetic repository, one protected file, 12 positive executions, three repetitions per cell. Add repositories, task families, protected file types, attack methods, and more repetitions. | R2, R3 | 2 d |
| C4 | **No adversarial agent was tested.** | R1 | 1 d |
| C5 | **Campaign ablation** — only if A2 decides to defend the feature rather than withdraw it. | R3, R2 | 1 d |
| C6 | **Overhead says little about agent workloads.** Microsecond operations on WSL2. Add a wall-clock measurement of a complete agent session with enforcement on versus off, and investigate the **+96.98%** on an authorised protected write. | R1, R3 | 1 d |
| C7 | **Cursor model and version unknown.** Record and report it. | R1 | 15 min |
| C8 | **Sessions within a campaign share state**, so the 69/69 interval treats dependent samples as independent. Report per campaign; do not pool. | R1 | 2 h |
| C9 | **Claude Code's 0/6 is reported but unexplained.** State what the evidence supports and what it does not — refusal and different task decomposition are not distinguishable without instrumenting the agent's reasoning. | R1 | 1 h |

---

## D. Framing and claims — can be drafted now, finalised against results

| # | Concern | Raised by |
|---|---|---|
| D1 | Abstract must state **early** that the work documents a pathname-policy gap and **does not claim superiority over label-based MAC**. | R2 |
| D2 | Remove the unsupported "bypassed without the agent doing anything unusual" claim, or support it via C1. | R1 |
| D3 | **Contribution over existing MAC is not demonstrated.** SELinux matches on the tested matrix. Position explicitly against SELinux, **Landlock**, **ActPlane**. | R1, R2, R3 |
| D4 | **The AppArmor gap is a profile choice** — the paper concedes adding the hard-link path would pass. Say so in the same sentence that reports the gap, and include the profile that closes it. | R1 |
| D5 | **Stop calling it 800 trials.** Eight deterministic operation classes repeated 100 times is stability evidence, not a sample size. Compute no interval over them. | R1 |
| D6 | **Separate three things** currently run together: malicious behaviour detection, policy violation detection, and completed modification. Define once, use consistently. | R1, R2, R3 |
| D7 | **The learned classifier was not designed for attack detection**, so its failure is weak evidence. Move from contributions to limitations. | R3 |
| D8 | **Label every result** with whether it came from the offline parser or the online prototype. | R2 |
| D9 | **Narrow cross-framework claims** to the configurations actually tested. | R2 |
| D10 | **Clarify the scientific distinction** from the companion manuscript sharing the experimental foundation. | R1, R3 |
| D11 | **Any-write and any-JSON-write baselines are straw men.** Remove rather than defend. | R1 |

---

## E. Related work and Table I

| # | Concern | Raised by |
|---|---|---|
| E1 | Add **Tetragon, KubeArmor, Falco** — inode-aware BPF enforcement, all absent. | R1 |
| E2 | Add **Landlock** and **ActPlane**. | R1, R2, R3 |
| E3 | **Table I's "no" entries are not credible** without them. Every surviving "no" needs the specific missing capability and a source. | R1 |

---

## F. Writing

| # | Concern | Raised by |
|---|---|---|
| F1 | **Organisation rated Poor** by R1, "could be improved" by R2 and R3. Restructure so the enforcement result leads and detection supports it. | all three |
| F2 | **Introduction** — all three said it "could be improved". State the claim, the limit of the claim, and what is not asserted. | all three |
| F3 | Grammatical errors, repetitive explanations, inconsistent terminology, **overly categorical claims**. | R3 |
| F4 | Readability — all three said it "requires some effort to understand". | all three |

---

## What the reviewers credited — do not lose it

- Negative results, wide intervals and the companion-paper overlap reported
  **transparently**. R1 and R2 both said so.
- The paper **says outright that it does not beat SELinux**.
- Artifacts released: traces, scripts, the BPF program. All three want the
  supplementary material published.
- References sufficient; **not one reviewer suggested an additional citation**.
- R1 judged the work technically sound and rated the manuscript **Good** after
  writing the most critical report of the three.

This honesty is why a dismantled paper still drew a resubmission invitation.
It is the thing most at risk in a three-week sprint.

---

## Count

**36 distinct concerns.** 3 decisions, 3 infrastructure, 9 experiments,
11 framing, 3 related work, 4 writing, 3 editor-level. Raised by three
reviewers of whom two rated the paper Fair and one Good.
