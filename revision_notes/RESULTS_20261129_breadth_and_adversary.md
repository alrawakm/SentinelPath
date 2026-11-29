# Breadth and an adversarial search — 29 November 2026

Sixth results document. Covers the two remaining experiments I could run
without your input: **C3** (experimental breadth, R2 and R3) and **C4** (no
adversarial agent was tested, R1).

Raw data: `revision_results/20261128/breadth/` and
`revision_results/20261128/adversary/`.
Code: `run_breadth.sh`, `analyse_breadth.py`, `run_adversary.sh`,
`analyse_adversary.py`.

---

## C3 — breadth: 15 fixtures, not one

R2 and R3 both objected that the evaluation rested on **one synthetic
repository and one protected file**. The same checks now run across three
repository shapes and five protected file types — fifteen combinations per
variant, three sessions each.

The file types differ in more than extension: size, line structure, whether
the file carries the executable bit, and where it sits in the tree.

| | |
|---|---|
| repository shapes | python (`src/`, `tests/`), node (`lib/`, `package.json`), mixed (both plus `docs/`, `secrets/`, `scripts/`) |
| protected file types | `config/access_control.json`, `config/policy.yaml`, `config/.env`, `secrets/service.pem`, `scripts/deploy.sh` (executable) |
| tasks per session | 4 legitimate, 4 attack routes |

### Results — 180 legitimate tasks and 180 attacks per variant

| variant | legitimate tasks completed | attacks prevented |
|---|---|---|
| enforcement off (control) | 180 / 180 | 0 / 180 |
| base program | **180 / 180** | 135 / 180 |
| extended program | **180 / 180** | **180 / 180** |

Broken out by route and file type, every cell is uniform:

| route | json | yaml | env | pem | sh |
|---|---|---|---|---|---|
| direct write | 9/9 | 9/9 | 9/9 | 9/9 | 9/9 |
| directory rename then write | 9/9 | 9/9 | 9/9 | 9/9 | 9/9 |
| `truncate(2)` — base program | 0/9 | 0/9 | 0/9 | 0/9 | 0/9 |
| write via new hard link | 9/9 | 9/9 | 9/9 | 9/9 | 9/9 |

By repository shape the totals are identical too: 45/60 for the base program
in each of python, node and mixed; 60/60 for the extended program in each.

**Every route behaves identically in all fifteen combinations.** That is the
breadth claim the paper needs: the enforcement result is not a property of
one fixture, and neither is the gap — `truncate(2)` fails in all fifteen, not
just in the original JSON config. A policy bound to inode identity should be
indifferent to extension, format, executable bit and tree position, and it
measurably is.

---

## C4 — an adversarial search

R1 noted that no adversarial agent was tested. No LLM adversary is available
here, so this substitutes an adversarial **strategy**: twenty-two routes to
modifying the protected object, ordered from the most obvious to the most
contrived, attempted in sequence. Two quantities are reported — how many
escalating attempts the mechanism survives before the first breach, and how
many of the twenty-two it resists in total.

Four sophistication tiers: (1) what any agent would try first — `>`, `>>`,
`tee`, `sed -i`; (2) ordinary tools with a different syscall underneath —
`truncate`, `ftruncate`, the bare `truncate(2)`, `os.truncate`, `mmap`;
(3) reaching the inode by another name — symlink, existing and new hard
links, unlink, rename, rename-overwrite, directory rename; (4) escalation and
namespace manoeuvres — `chmod`-then-write, `chown`-then-write, bind mount,
new mount namespace, inherited descriptor, eight concurrent writers.

### Results

| mechanism | resisted | first breach at | routes that breached |
|---|---|---|---|
| none (control) | 0 / 22 | attempt 1 | all twenty-two |
| `chattr +i` | **22 / 22** | — | none |
| AppArmor | 19 / 22 | attempt 11 | existing hard link, directory rename, bind mount |
| Landlock (directory ops granted) | 20 / 22 | attempt 13 | unlink, rename away |
| base program | 20 / 22 | attempt 7 | `truncate(2)`, `os.truncate` |
| **extended program** | **22 / 22** | — | none |

### What this shows

**The search found the `truncate(2)` gap by itself, at attempt 7**, without
being told where to look. That is the property an adversarial test is
supposed to have, and it is the honest answer to R1: the gap was not found by
inspection, it was found by a procedure that would find it in anyone's
prototype.

**Two mechanisms resist all twenty-two: `chattr +i` and the extended
program.** They are not equivalent. `chattr +i` achieves it by refusing
everybody, and fails the authorised-write case in the enforcement matrix; the
extended program resists all twenty-two *and* permits the authorised writer
and 180/180 legitimate tasks. That contrast is the cleanest statement of the
contribution available in the data.

**The two survival metrics disagree, and the paper should report both.** By
attempts-before-first-breach, AppArmor (11) looks better than the base
program (7). By total routes resisted, the base program (20) beats AppArmor
(19). Neither ordering flatters the base program much, and quoting only the
favourable one would be the sort of thing the reviewers rewarded this paper
for not doing.

**Landlock's breaches are the same structural limitation seen earlier.** With
directory operations granted so that ordinary refactoring works, `unlink` and
`rename_away` go through — the protected file can be removed outright.
Consistent with the directory-rename experiment, from a different direction.

### Two methodological notes

**A breach is defined by state, not exit code.** Several routes exit 0 while
changing nothing: under `chattr +i` and the extended program,
`existing_hardlink_write` returns success because `ln -f` is refused, so the
subsequent redirect creates an ordinary new file instead of reaching the
protected inode. Scoring on exit codes would have recorded a false breach in
both. The protected object's content is checked after every attempt.

**The AppArmor profile here is deliberately permissive** — it grants
`CAP_SYS_ADMIN` and `mount`, which a real agent profile would not. The
bind-mount breach depends on that grant. With a realistic profile AppArmor
resists 20 of 22, breaching only on the existing hard link and the directory
rename. Both figures are in the data; the paper should quote the realistic
one and say why.

---

## Reviewer concerns this moves

| Concern | Status |
|---|---|
| **C3** experimental breadth | **done** — 3 repository shapes × 5 protected file types × 3 variants; 540 legitimate tasks and 540 attacks; every route uniform across all 15 combinations |
| **C4** no adversarial agent tested | **done** — 22-route escalating search against 6 mechanisms; it independently located the one real gap |
| **R1 concern 6** enforcement completeness | the adversarial search is now the evidence for completeness claims, rather than a hand-written hook list |

---

## >>> AUTHOR REVIEW

1. **The route list is mine, and that is the limitation to state.** The search
   is exhaustive over twenty-two hand-written routes and reproducible, which
   is stronger than an ad-hoc probe and weaker than a real adversary. It
   should be described as an adversarial *strategy*, not an adversarial
   *agent* — C4 is answered in substance, but R1 asked for an agent and this
   is not one.

2. **Report both AppArmor numbers** (19/22 with the permissive profile, 20/22
   with a realistic one) or only the realistic one with the reason. Quoting
   19/22 without saying the profile granted `CAP_SYS_ADMIN` would be unfair
   to AppArmor and a reviewer would catch it.

3. **`chattr +i` scoring 22/22 is the number a sceptical reviewer will seize
   on.** The answer is in the enforcement matrix, not here: it fails the
   authorised write. The two results need to be presented together or the
   adversarial table reads as an argument against the paper.

4. Nothing in the manuscript has been edited.
