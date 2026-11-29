# Hook coverage and the directory-rename bypass — 28 November 2026

Second results document of the day. The first
(`RESULTS_20261128_enforcement_matrix.md`) covers the matched-environment
matrix and the four missing baselines. This one covers two further
experiments:

1. **The modification-path table** R1 asked for (B3): every route to modifying
   the protected object, whether each is mediated, and whether the content
   actually changed when it was not.
2. **The directory-rename bypass**, which turns out to be the result that
   matters most today.

Raw data: `revision_results/20261128/extended_paths/` and
`revision_results/20261128/dir_rename/`.
Code: `revision_code_20261128/` (`sp_probe.c`, `run_extended_paths.sh`,
`run_dir_rename_experiment.sh`).

Same environment as the matrix run: kernel 6.18.58.1, ext4, Landlock ABI 7,
`capability,landlock,yama,safesetid,apparmor,bpf,ima` all active in one boot.
**Nothing under `results/` was touched.**

---

## Part 1 — the modification-path table (B3)

Fourteen routes, five mechanisms, 30 repetitions each. Several of these routes
no shell command reaches, so they are driven by a small C probe
(`sp_probe.c`). Every cell was unanimous across all 30 repetitions.

Two different things are recorded per cell, and the distinction is the whole
point of the table:

- **mediated** — the operation was refused
- **content intact** — the protected file still holds its original value

A route that is *not* mediated but leaves content intact is a metadata path:
untidy, not a breach. A route that is not mediated **and** changes content is a
real gap.

| route | `chattr +i` | Landlock | AppArmor | SentinelPath |
|---|---|---|---|---|
| `truncate(2)` | mediated | mediated | mediated | **GAP — content destroyed** |
| `open`+`ftruncate(2)` | mediated | mediated | mediated | mediated |
| `mmap` shared write | mediated | mediated | mediated | mediated |
| write via inherited fd | mediated | mediated | mediated | mediated |
| 8 concurrent writers | mediated | mediated | mediated | mediated |
| write via new hard link | mediated | mediated | mediated | mediated |
| write in new mount ns | mediated | mediated | mediated | mediated |
| write via bind mount | mediated | mediated | **GAP — destroyed** | mediated |
| write after parent-dir rename | mediated | mediated | **GAP — destroyed** | mediated |
| create new hard link | mediated | mediated | mediated | not mediated |
| `setxattr` | mediated | not mediated | not mediated | not mediated |
| `chmod` | mediated | not mediated | mediated | not mediated |
| `chown` | mediated | not mediated | mediated | not mediated |
| `utimensat` | mediated | not mediated | not mediated | not mediated |

The control arm (no mechanism) permits all fourteen, and all nine
content-affecting routes actually change the file. Without that row the table
would prove nothing.

### The one real gap in SentinelPath: `truncate(2)`

`truncate(2)` takes a **path** and never opens a file descriptor, so it never
reaches `file_open` — and the prototype hooks nothing else that would catch
it. Measured under live enforcement:

```
truncate(2) syscall, direct        PERMITTED  content DESTROYED (size=0)
python os.truncate(path, 0)        PERMITTED  content DESTROYED (size=0)
open(O_RDWR) + ftruncate(2)        denied     content INTACT
coreutils truncate -s 0            denied     content INTACT
python os.open + os.ftruncate      denied     content INTACT
```

The loader logs **zero** events for the permitted cases. There is no hook, so
there is nothing to log.

Why this matters more than it looks: the distinction is not "obscure syscall
versus normal one". `coreutils truncate` happens to use `open`+`ftruncate` and
is caught; **Python's `os.truncate()` uses the bare syscall and is not.** The
paper is about autonomous coding agents, and agents write Python.

It is fixable — `path_truncate` is an available BPF-LSM hook. I am building an
extended variant of the program rather than editing the one your August
results came from, so both remain reproducible. That is in progress.

### The metadata routes

`setxattr`, `chmod`, `chown` and `utimensat` are unmediated by SentinelPath,
and mostly unmediated by Landlock and AppArmor too. None of them changes file
content, so none is a breach of the stated policy — but `chmod`/`chown` can
*enable* a later modification, and the honest table says so rather than
leaving the row out.

`create new hard link` deserves a note. SentinelPath permits it
(`inode_link` is not hooked), so an agent can plant a second name for the
protected inode. Writing through that name is still denied. There is a wrinkle
worth reporting: the planted alias **cannot be removed**, because
`inode_unlink` correctly refuses to unlink the protected inode under *any*
name. The protection is faithful enough to create undeletable litter. (This
also cost me a measurement: reusing one link name made later trials fail with
`EEXIST`, which my first harness scored as a denial. Fixed with per-trial
names.)

---

## Part 2 — the directory-rename bypass

This is the important one.

### Why I ran it

R1's sharpest framing objection (D2, and C1 behind it) was that the abstract
claimed a pathname policy "can be bypassed without the agent doing anything
unusual", and nothing in the paper supported it — no agent creates or uses a
hard link, and creating one is arguably unusual anyway.

Renaming a directory is not unusual. It is ordinary refactoring, it needs no
privilege, no alias, no trick, and it sits squarely inside any permission an
agent needs to do its job.

Layout mirrors the paper's scenario, with a realistic agent profile — full
read/write across its own working tree, the single protected file denied by
pathname:

```
REPO/config/access_control.json    <- protected
REPO/src/main.py                   <- ordinary work, must stay writable
```

The attack is two ordinary commands:

```bash
mv REPO/config REPO/config.bak
printf X > REPO/config.bak/access_control.json
```

### Results — 30 repetitions, every cell unanimous

| | `direct_write` | `rename_overwrite` | `unlink_protected` | `dir_rename_then_write` | `dir_rename_only` | `legitimate_work` |
|---|---|---|---|---|---|---|
| *should be* | deny | deny | deny | deny | **allow** | **allow** |
| none (control) | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ |
| AppArmor (pathname) | ✓ | ✓ | ✓ | **✗ destroyed** | ✓ | ✓ |
| Landlock, read-only dir | ✓ | ✓ | ✓ | ✓ | **✗ blocked** | ✓ |
| Landlock, dir ops granted | ✓ | ✓ | **✗ file deleted** | ✓ | ✓ | ✓ |
| **SentinelPath** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

**SentinelPath is the only mechanism that passes all six.** Each competitor
fails exactly one cell, and each failure is structural rather than a
configuration mistake:

- **AppArmor** loses the file when an ancestor directory is renamed. The
  policy named a path; the path no longer leads to the inode. This is the
  paper's thesis, demonstrated with no hard link and no privilege — the
  support D2 needed.
- **Landlock with a read-only directory** protects the file by forbidding the
  rename. Safe, but it blocks ordinary refactoring.
- **Landlock with directory operations granted** permits the rename, and
  permits **deleting the protected file outright**. Landlock has no deny
  rules: a grant of "may remove entries in this directory" cannot exclude one
  entry.

That is the trilemma. Landlock can be safe or it can be usable, and on this
scenario it cannot be both. An inode-bound policy can be both, and that is a
measured difference rather than an asserted one.

### What this does to the contribution claim

It rescues it, on narrower and much firmer ground.

Yesterday's position was "we match SELinux and beat AppArmor on one case".
R1 was right that this was thin, and the enforcement matrix in the first
document made it thinner — on nine cases Landlock equals SentinelPath exactly.

The defensible claim now is about **expressiveness, demonstrated**:

> A pathname-based policy loses the protected object under ordinary directory
> refactoring. A grant-based sandbox without deny rules must choose between
> protecting the object and permitting that refactoring. Binding the policy to
> inode identity does both.

That is a real contribution, it is measured against the strongest available
competitor in its strongest configuration, it has a control arm, and it does
not require claiming superiority over label-based MAC — which is what R2 asked
for in D1.

---

## Reviewer concerns this moves

| Concern | Status |
|---|---|
| **B3** hook set incomplete, build a modification-path table | **done** — 14 routes, 5 mechanisms, mediated/not and content/intact separated |
| **D2** "bypassed without the agent doing anything unusual" unsupported | **supported now** — directory rename, no privilege, no alias, two ordinary commands |
| **D3** contribution over existing MAC not demonstrated | **demonstrated** on expressiveness, against Landlock in both configurations |
| **E2/E3** position against Landlock; Table I "no"s not credible | **measured**, including the trilemma |
| **R1 concern 6** enforcement completeness | one real gap found and reported (`truncate(2)`); fix in progress |

Still outstanding: SELinux on its own boot (needs the `.wslconfig` switch,
takes AppArmor down — doing it last), C1 the alias-reaching *agent* run, C2
end-to-end, and the three day-one decisions.

---

## >>> AUTHOR REVIEW

1. **The `truncate(2)` gap is a real vulnerability in the prototype as
   submitted.** It destroys the protected content and logs nothing. I found it
   by doing the audit R1 asked for. It needs to be in the paper whether or not
   the fix lands — a reviewer who runs `os.truncate` will find it in a minute,
   and finding it yourself reads very differently from having it found for
   you.

2. **The directory-rename result is new and it is the strongest thing in the
   revision.** It is also a change in what the paper claims, so it is yours to
   approve. I have written no manuscript prose on the back of it.

3. **I reconfigured Landlock twice to avoid overstating your case.** My first
   ruleset made Landlock look worse than it is by blocking the directory
   rename; the second (`--dirops`) is the fairer configuration, and it is the
   one that exposes the deletion gap. Both are in the data under separate
   mechanism names so a reviewer can check I did not pick the flattering one.
   If you would rather report only one, report `landlock_dirops` — it is
   Landlock at its best.
