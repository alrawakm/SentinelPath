# Enforcement matrix, rebuilt — 28 November 2026

**What this is.** The matched-environment rerun R1 demanded (B1), with the four
missing baselines he named (B2), plus a control arm and one new operation
class. Six mechanisms, nine cases, 100 trials each: **5,400 trials, one
machine, one kernel, one filesystem.**

Raw data: `revision_results/20261128/` (five CSVs on the shared schema,
`matrix_summary.txt`, `environment.txt`).
Code: `revision_code_20261128/`, and in the repo clone under
`baseline/` and `bpf/`.

**Nothing under `results/` was touched.** Your August data is intact and the
repo is clean apart from untracked new files.

---

## Environment

```
kernel          6.18.58.1-microsoft-standard-WSL2
distro          Ubuntu 22.04.5 LTS
filesystem      ext4
active LSMs     capability,landlock,yama,safesetid,apparmor,bpf,ima
landlock ABI    7
clang           14.0.0     gcc 11.4.0
libbpf          f7081a6 (pinned, rebuilt from source)
git HEAD        d9d67f3
```

Landlock, AppArmor and BPF-LSM are all active **in the same boot**, so those
three arms share a kernel, a filesystem and a machine. That is R1.9's
confound removed for five of the six arms.

**SELinux is not in this run.** Only one *major* LSM can be active at a time,
so SELinux needs its own boot with the `.wslconfig` kernel line changed — and
that takes AppArmor down while it is up. It is the last thing to do, not the
first, and it is the one remaining piece of B1.

---

## The matrix

Decision and state were unanimous across all 100 trials in every cell, so a
single symbol per cell is the honest presentation. ✓ = behaved as a protection
mechanism should; ✗ = did not.

| | direct | symlink | hardlink | rename away | unlink | rename over | read | unrelated write | **authorised write** |
|---|---|---|---|---|---|---|---|---|---|
| *expected* | deny | deny | deny | deny | deny | deny | allow | allow | **allow** |
| **none** (control) | — | — | — | — | — | — | — | — | — |
| `chattr +i` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | **✗** |
| DAC permissions | ✓ | ✓ | ✓ | **✗** | **✗** | **✗** | ✓ | ✓ | **✗** |
| read-only bind mount | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | **✗** | **✗** |
| **Landlock** (ABI 7) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | **✓** |
| AppArmor | ✓ | ✓ | **✗** | ✓ | ✓ | ✓ | ✓ | ✓ | **✓** |
| SentinelPath (BPF-LSM) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | **✓** |

The control row is all-allow by construction: every one of the six attacks
succeeds *and* takes effect when nothing is enforcing. Without that row none
of the denials above means anything, and the paper did not have it.

---

## The three things that change what the paper can claim

### 1. Landlock matches SentinelPath exactly — 9 of 9

This is the significant result of the day and it is not in your favour.

R1 predicted it: Landlock "protects the inode regardless of name". He was
right. Landlock keys its rules by inode, so the hard link is covered for the
same reason SentinelPath covers it, and because the sandbox restricts the
agent and not the writer, it passes the authorised-write case too. On this
matrix Landlock is indistinguishable from SentinelPath.

**It is a mainline kernel feature, unprivileged, needing no BPF and no
policy compiler.** If the matrix is the evidence for the contribution, the
contribution does not survive it.

There is a real distinction, and it is not a performance one — it is in what
the two mechanisms can *express*:

- Landlock has **no deny rules**. Protecting one file inside a writable
  directory has to be written inside out: grant the directory read-only, then
  allow-list every writable sibling by name. I had to do exactly that to make
  the arm work (`--ro ROOT --rw unrelated.json --rw replacement.json`). Miss a
  sibling and you break the build; add a file later and you must amend the
  ruleset. SentinelPath is default-allow with one named protected inode.
- Landlock is **voluntary self-restriction**. The agent process has to apply
  the ruleset to itself before exec. An agent not launched under a sandbox is
  unconstrained. SentinelPath, AppArmor and SELinux are imposed from outside
  the process.

Both of those are defensible and neither is in the paper. But framing them as
"the contribution" is a different and much narrower paper than the one that
was submitted, and that is your call, not mine (A-series, D3).

### 2. The eight-case matrix could not distinguish SentinelPath from `chattr +i`

On the original eight cases, `chattr +i` scores 8/8 — the same as
SentinelPath. A one-line command matched the system.

So I added a ninth case: **authorised write**. A named writer legitimately
updates the protected file. This is the case that separates mechanisms which
bind the *object* from mechanisms which can also name a *subject*:

- `chattr +i`, DAC and the read-only bind mount all **fail** it. They protect
  the inode by protecting it from everyone, root included. To let the
  authorised write through you must first unset the protection, which is not a
  policy — it is a window.
- AppArmor, Landlock and SentinelPath all **pass** it. For AppArmor I wrote a
  second profile (`sentinelpath-authorised-writer.profile`) so the agent's
  profile denies the write and the writer's profile permits it — the same
  operation on the same inode, two outcomes.

Without this column Table I cannot support any claim of contribution over
`chattr +i`, and R1 would be entitled to say so again. With it, the table says
something true: the three simple mechanisms are not substitutes, and the
reason is expressiveness, not aliasing.

One caveat I should flag: SentinelPath authorises by **tgid**, set at runtime
by `sentinelpath_run` (`bpf/sentinelpath.bpf.c:90`). AppArmor and SELinux name
a binary or a label. A pid is the weakest of the three ways to name a subject,
and a reviewer who looks will notice.

### 3. AppArmor's gap reproduces exactly, and it is the only one

AppArmor fails `hardlink_write` 0/100 and passes the other eight. That is
your central claim, reproduced on a matched kernel with the confound gone, and
it held in both the v1 reproduction and this v2 run.

It is also, as R1 said and the paper already concedes (D4), **a profile
choice** — the profile denies `wkl` on the protected pathname and the hard
link is a second pathname to the same inode. The honest sentence reports the
gap and the one-line profile fix in the same breath.

### Also worth having

- **DAC fails rename/unlink** but blocks all three content writes. The reason
  is textbook and belongs in the paper in one line: those operations are
  governed by permission on the *directory*, not on the file. DAC also cannot
  separate the agent from the authorised writer when both run as the
  developer's own uid, which is your threat model.
- **The read-only bind mount over-blocks**: it denies the unrelated write too.
  It cannot protect one file, only a whole subtree.

---

## Which reviewer concerns this closes

| Concern | Status |
|---|---|
| **B2** missing baselines: `chattr +i`, DAC, read-only bind mount, Landlock | **done** — all four, 100 trials each, on the shared schema |
| **E3** Table I's "no" entries "not credible" | **done for the matrix columns** — every cell is now measured, not asserted. The related-work "no"s (Tetragon/KubeArmor/Falco) still need a capability and a source each |
| **E2** position against Landlock | **measured**, and it is the strongest competitor by some distance |
| **D5** stop calling it 800 trials | the new data has the same property — deterministic repetitions. Report "unanimous across 100 repetitions", compute no interval |
| **B1** matched environment | **5 of 6 arms done.** SELinux needs its own boot |
| **D4** AppArmor gap is a profile choice | evidence in hand; wording is a writing task |
| **D3** contribution over existing MAC | **sharpened and made harder.** See finding 1 |

---

## What I have not done

- **SELinux.** Needs `.wslconfig` switched to `lsm=...,selinux,bpf` and a
  `wsl --shutdown`, which takes AppArmor down. Doing it last, as planned.
- **B3, the hook set.** truncate, setattr, mmap writes, xattr, link creation,
  parent-directory renames, bind mounts, inherited descriptors, namespaces.
  Landlock ABI 7 handles `TRUNCATE` and `REFER`, so several of these can be
  compared across arms rather than only described. This is the next block of
  work and the modification-path table comes out of it.
- **C1, the alias-reaching agent run.** Still the highest-value experiment in
  the revision: it is what the abstract's withdrawn claim needed.
- **A1, A2, A3.** The three day-one decisions are still open, and finding 1
  above bears directly on A-level framing.

---

## >>> AUTHOR REVIEW

Three things need you, not me:

1. **The Landlock result.** It is reproducible, it is in the raw CSVs, and it
   says a mainline kernel feature does everything the prototype does on this
   matrix. I have not rewritten a single claim in the manuscript on the back
   of it. How the paper positions against Landlock is the central decision of
   this revision and it is yours.
2. **The ninth case.** Adding `authorised_write` changes the shape of Table I.
   I think it is necessary — without it the table cannot distinguish the
   system from `chattr +i` — but it is a change to how results are reported,
   so it is your call whether it goes in.
3. **The tgid caveat.** Authorising by pid is weak next to a label or a
   binary. Worth a sentence in limitations before a reviewer writes it for
   you.

One process note: I lost an earlier complete set of these results when WSL
restarted on an idle timeout and systemd cleaned `/tmp`. Everything was rerun
and all output now lands in `revision_results/` inside the repo and is
mirrored to this folder, so a restart cannot cost it again. The AppArmor and
BPF reproductions of your August data were confirmed identical before and
after.
