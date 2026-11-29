# Closing the truncate gap — extended hook set, 28 November 2026

Third results document of the day. The first two are
`RESULTS_20261128_enforcement_matrix.md` (matched environment, four missing
baselines) and `RESULTS_20261128_hooks_and_dirrename.md` (modification-path
table, directory-rename bypass).

The hook audit found one real gap: `truncate(2)` destroyed the protected
content and the loader logged nothing. This closes it.

**The original program was not modified.** The extended version is a separate
pair of files, so your August results and the new baseline numbers both stay
reproducible:

| | original | extended |
|---|---|---|
| BPF program | `bpf/sentinelpath.bpf.c` | `bpf/sentinelpath_extended.bpf.c` |
| loader | `bpf/sentinelpath_loader.c` | `bpf/sentinelpath_loader_extended.c` |
| object | `sentinelpath.bpf.o` (32,392 B) | `sentinelpath_extended.bpf.o` (50,912 B) |
| mechanism name in CSVs | `SentinelPath` | `SentinelPath_extended` |

The original object still rebuilds to exactly 32,392 bytes from the pinned
libbpf commit `f7081a6`, now installed at `/opt/libbpf-install` rather than
`/tmp` (where it was lost to a WSL restart).

---

## What was added

Four hooks, all verified and attached on the first load — the verifier
accepted every signature:

| hook | operation code | what it closes |
|---|---|---|
| `lsm/path_truncate` | 5 | **the real gap**: `truncate(2)` and Python `os.truncate()` |
| `lsm/inode_link` | 6 | creating a second name for the protected inode |
| `lsm/inode_setattr` | 7 | `chmod`, `chown`, `utimensat` |
| `lsm/inode_setxattr` | 8 | extended attributes |

Each one calls the existing `protect_inode()` helper, so the authorisation
logic, the counters and the event log are unchanged — only the set of entry
points grows. The loader's operation-name table was extended to match, and the
new events appear in the log as `truncate`, `link`, `setattr`, `setxattr`.

`path_truncate` is the one that matters. `truncate(2)` takes a path and never
opens a file descriptor, so it never reaches `file_open`; reaching it from a
path-based hook needs `path->dentry->d_inode`, which is why the extended
program adds a `struct path` definition.

---

## Before and after

Modification-path table, 14 routes, 30 repetitions, every cell unanimous:

| route | original | extended |
|---|---|---|
| `truncate(2)` | **permitted, content destroyed** | mediated |
| Python `os.truncate()` | **permitted, content destroyed** | mediated |
| create new hard link | not mediated | mediated |
| `setxattr` | not mediated | mediated |
| `chmod` | not mediated | mediated |
| `chown` | not mediated | mediated |
| `utimensat` | not mediated | mediated |
| the other 7 routes | mediated | mediated |
| **total** | **9 / 14** | **14 / 14** |

Only `chattr +i` also reached 14/14 — and `chattr +i` fails the authorised
write, so it protects the file by protecting it from everybody.

## No regressions

The extended program was re-run against both earlier experiments:

- **Enforcement matrix**, 9 cases × 100 trials: **9/9 unanimous**, including
  `authorised_write` permitted 100/100. The new hooks do not produce a false
  positive against the legitimate writer.
- **Directory-rename experiment**, 6 cases × 30 trials: **6/6 unanimous** —
  all four attack routes refused, and both ordinary operations
  (`dir_rename_only`, `legitimate_work`) still permitted.

So across all three experiments — 9 enforcement cases, 14 modification paths,
6 directory-rename cases — the extended program is the only mechanism tested
that behaves correctly in every cell.

---

## What I have not claimed

A few things worth being plain about before any of this reaches the
manuscript:

- **The hook set is still not provably complete.** It is complete with respect
  to the fourteen routes I tested. I have not audited every LSM hook that can
  reach an inode, and I would not claim coverage I have not measured. The
  honest sentence is "every route we tested is mediated, and here is the list",
  not "all routes are mediated".
- **Overhead has not been remeasured.** Four more hooks on the hot path will
  change the numbers, and the existing +96.98% on an authorised protected
  write (R1's and R3's concern C6) is unexplained as it stands. Any overhead
  figure in the paper must say which variant it came from. This needs doing.
- **Mediating metadata is a policy choice, not obviously correct.** Refusing
  `chmod` and `utimensat` on the protected file may break legitimate tooling —
  a build step that touches timestamps, a formatter that rewrites mode. The
  paper should say that the extended variant chooses strictness and what it
  costs, rather than presenting 14/14 as free.
- **Which variant the paper presents is your decision.** The case for the
  original is that it is what your August data describes. The case for the
  extended one is that the gap is real and a reviewer will find it. My view:
  report both, with the gap as a finding of the hook audit and the extended
  variant as the response — that turns R1's completeness objection into a
  contribution rather than a concession.

---

## >>> AUTHOR REVIEW

1. **Overhead must be remeasured before any of this goes in**, for both
   variants, and the +96.98% investigated. I have not touched the performance
   numbers and the ones in the manuscript now describe only the original
   program.
2. **The strictness trade-off** (refusing `chmod`/`utimensat`) is a design
   decision I made to close the audit, not one you approved. If you would
   rather the extended variant mediate only content-affecting routes, drop the
   `inode_setattr` and `inode_setxattr` hooks and keep `path_truncate` and
   `inode_link` — that gets 10/14 with no usability cost.
3. **Nothing in the manuscript has been edited.** All three results documents
   are standalone; no claim, table or number in the paper has been changed.
