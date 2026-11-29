# Where the novelty actually is — and how to make it strong

29 November 2026. Written because the revision now has the data to make a
novelty claim the original submission could not, and because the claim it
should make is **not** the one it currently makes.

---

## The problem, stated plainly

All three reviewers said the same thing in different words: the
inode-versus-pathname finding restates an established operating-system
security principle. R1 was blunt — SELinux matches SentinelPath on the tested
matrix, so no contribution over existing MAC is demonstrated.

**They are right about the claim as written.** "Pathname policies can be
bypassed through aliases" has been true since hard links existed. No amount of
extra trials makes that novel.

Arguing with that is how this paper gets rejected a second time. The way
through is to claim something else — something the new data supports and the
literature does not already contain.

---

## What the data actually supports

Across the 28–29 November experiments, three properties separate the
mechanisms. Each is measured, not asserted.

**P1 — object binding.** The policy follows the object through renaming and
aliasing, rather than naming a path.
*Measured by:* hard-link write, symlink write, directory rename then write,
bind-mount write, new-mount-namespace write.

**P2 — subject naming.** An authorised writer can still modify the object
while the agent cannot.
*Measured by:* the `authorised_write` case, which is why it was added.

**P3 — workflow permissiveness.** Ordinary directory operations on the
containing tree still work: renaming a directory, creating and removing
sibling files, building, committing.
*Measured by:* `dir_rename_only`, `write_sibling_config`,
`rename_unrelated_dir`, and 180/180 legitimate-task completion across 15
fixtures.

### The table that results

| mechanism | P1 object binding | P2 subject naming | P3 workflow | all three |
|---|---|---|---|---|
| DAC permissions | partial — fails rename, unlink | ✗ same uid as the agent | ✓ | ✗ |
| `chattr +i` | ✓ | ✗ refuses everyone | ✓ | ✗ |
| read-only bind mount | ✓ | ✗ | ✗ over-blocks siblings | ✗ |
| AppArmor, pathname profile | ✗ directory rename | ✓ second profile | ✓ | ✗ |
| Landlock, read-only directory | ✓ | ✓ unsandboxed writer | ✗ blocks the rename | ✗ |
| Landlock, directory ops granted | ✗ unlink succeeds | ✓ | ✓ | ✗ |
| SELinux, label-based | ✓ | ✓ second domain | ✓ expected | ✓ |
| **SentinelPath (extended)** | ✓ | ✓ | ✓ | **✓** |

Every cell except the SELinux P3 estimate comes from a measured run on
matched hardware, with a no-mechanism control arm.

---

## The three novel claims this supports

### 1. Landlock cannot satisfy all three, and the reason is structural

This is the strongest result in the revision and I believe it is genuinely new.

Landlock has **no deny rules**. Protecting one file inside a writable
directory must be expressed inside out: grant the directory read-only, then
allow-list every writable sibling. That yields two configurations and the
measurements show each fails a different property:

- **Read-only directory** — the file is safe, but `dir_rename_only` is
  refused. Ordinary refactoring breaks. (P3 fails.)
- **Directory operations granted** — refactoring works, and `unlink_protected`
  succeeds: **the protected file can be deleted outright.** (P1 fails.)

A grant of "may remove entries in this directory" cannot exclude one entry,
because Landlock rules attach to inodes and only ever add permissions. This is
not a configuration mistake that a better ruleset fixes; it is a property of
the model. I reconfigured Landlock twice specifically to avoid overstating
this, and both configurations are in the data under separate names.

**Claim:** *a grant-based sandbox without negative rules cannot simultaneously
protect an individual object and permit ordinary directory manipulation of its
container.* Measured at 30/30 in both directions.

This matters beyond this paper: Landlock is the mainline kernel's answer to
unprivileged sandboxing and is being adopted widely. A demonstrated
expressiveness limit in it is a contribution in its own right.

### 2. Detection built on enforcement instrumentation inherits its blind spots

From the integrated run (C2): under the base program the `truncate(2)` attack
succeeded **10 out of 10 times and raised zero alerts**. Not a second bug —
the same gap seen from the other side. The detector consumes the enforcement
program's event stream, so a route with no hook emits no event and is
invisible to detection as well as unmediated.

**Claim:** *a monitor that shares instrumentation with its enforcer cannot
detect what its enforcer cannot mediate; a hook-coverage audit of one is a
coverage audit of both.*

That is architectural, generalises past this prototype, and is a far better
use of the detection half of the paper than the tautological sensitivity
numbers being cut under A1.

### 3. The gap was found by a procedure, not by inspection

The 22-route escalating search located the `truncate(2)` gap at attempt 7
without being told where to look, and it is the route an agent writing Python
would take (`os.truncate` bypasses; `open(p,'w')` does not). The same search
scores every mechanism: `chattr +i` and the extended program resist all 22,
AppArmor 19–20, Landlock 20, base 20.

**Claim:** a reproducible audit procedure for inode-level enforcement
completeness, which found a content-destroying gap in our own prototype and
which we report rather than having had found for us.

---

## What the paper should now claim

> Binding a policy to inode identity is **necessary but not sufficient** for
> protecting a configuration object in an autonomous agent's working tree. A
> mechanism must also name the authorised subject and permit ordinary
> directory manipulation of the container. We characterise this three-property
> space, measure seven mechanisms against it on matched hardware, and show
> that among mechanisms deployable without a system-wide labelled policy,
> none satisfies all three — including Landlock, which provably cannot.

Note what this does **not** claim: superiority over label-based MAC. SELinux
satisfies all three. That concession is exactly what R2 asked for in D1, and
it is now a positioning statement rather than a defeat, because the axis of
comparison has moved to **deployability**: SELinux needs a system-wide
labelled policy and a relabelled filesystem; this needs one pinned inode and
a ~200-line BPF program, loadable into a running developer machine.

---

## Honest assessment of how strong this is

**Strengths.** The Landlock result is new, structural and measured in both
configurations. The detection-coupling result is architectural and
generalises. Both come with a control arm and unanimous repetitions. The paper
also now reports a vulnerability it found in itself, which is the kind of
disclosure R1 and R2 explicitly credited.

**Weaknesses, stated so they are not discovered.**

- This is a **characterisation** contribution, not a new mechanism. The BPF
  program is an existence proof, not the novelty. Some reviewers rate
  characterisation below mechanism. That is a real risk and it should be
  owned in the introduction rather than disguised.
- **P3 for SELinux is an estimate, not a measurement.** The SELinux arm could
  not be rerun on matched hardware. That cell must be marked, not quietly
  filled in.
- **No real agent has touched any of this.** Every workload is scripted. Until
  the C1 experiment runs, the title's "for Autonomous Coding Agents" remains
  exactly as unsupported as R1 said. **This is the single largest remaining
  risk to acceptance**, and it is larger than SELinux.

---

## What I would do, in order

1. **The agent experiment (C1).** Harness is in `AGENT_EXPERIMENT/`. It is the
   difference between a paper about mechanisms and a paper about agents, and
   R1 named it twice. Ten Cursor sessions under `none` and `apparmor` would
   answer it; it also closes C7.
2. **Write the framework section** — P1/P2/P3, the table, the Landlock
   impossibility argument. The data is in hand; this is writing, and I can
   draft it for your review.
3. **Restructure so enforcement leads** (F1 — R1 rated organisation Poor).
4. **Response document and summary-of-changes table.** Editors read that first.
5. **SELinux**: mark unmatched with a footnote. Do not spend more on it.

---

## >>> AUTHOR REVIEW

This reframes the paper's contribution. It is the most consequential
suggestion in any of these documents and it is not mine to adopt.

What I am confident of: the claim as currently written — that pathname
policies can be bypassed through aliases — will not survive a second review,
because three reviewers already said it restates a known principle.

What I am less certain of: whether a characterisation contribution clears
this journal's novelty bar. It is defensible, it is supported by every number
in `revision_results/`, and it concedes to SELinux rather than fighting it.
But it is a different paper from the one submitted, and that is your call to
make.

Nothing in the manuscript has been edited.
