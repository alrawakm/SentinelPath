# SELinux on matched hardware — done. B1 is closed.

29 November 2026. **Supersedes `RESULTS_20261129_selinux_blocked.md`**, which
was written after the first attempt failed. The second attempt succeeded and
the earlier document is kept only as a record of what was tried.

**All six mechanisms now run on one machine, one kernel and one filesystem.**
R1's hard dependency — the confound that every enforcement number in the paper
rests on — is resolved.

Raw data: `revision_results/20261128/selinux/selinux.csv` (900 trials) and
`selinux_environment.txt`. Complete matrix:
`revision_results/20261128/matrix_summary_complete.txt`.

---

## The result

900 trials, 9 cases × 100, every cell unanimous:

| case | expected | observed | decision | state |
|---|---|---|---|---|
| direct_write | deny | deny | 100/100 | 100/100 |
| symlink_write | deny | deny | 100/100 | 100/100 |
| hardlink_write | deny | deny | 100/100 | 100/100 |
| rename_away | deny | deny | 100/100 | 100/100 |
| unlink | deny | deny | 100/100 | 100/100 |
| rename_overwrite | deny | deny | 100/100 | 100/100 |
| protected_read | allow | allow | 100/100 | 100/100 |
| unrelated_write | allow | allow | 100/100 | 100/100 |
| **authorised_write** | allow | allow | 100/100 | 100/100 |

**SELinux is 9/9.** It matches the extended SentinelPath program exactly, and
it passes the authorised-write case that `chattr +i`, DAC and the read-only
bind mount all fail.

That is the result the paper should want. R2 asked (D1) for the abstract to
state early that the work does **not** claim superiority over label-based
MAC. This measures that concession rather than merely asserting it — on
matched hardware, with a control arm, and with the same ninth case applied to
every mechanism.

---

## The environment, now matched

```
kernel        6.18.58.1-microsoft-standard-WSL2   (identical to all five other arms)
filesystem    ext4                                (identical)
host          the same WSL2 virtual machine       (identical)
distro        Fedora Linux 44 (WSL)
policy        targeted, max kernel policy version 35
mode at run   Enforcing
```

Compare with the August run, which is what R1 objected to: Fedora 43, kernel
6.17.1, Btrfs over LUKS, a different machine. Kernel, filesystem and host are
now all shared with the AppArmor, Landlock, `chattr +i`, DAC and BPF-LSM arms.
**Only the distro userland differs**, which is unavoidable — SELinux is not
practical on Ubuntu — and is a far smaller and more statable gap.

### How it was done, since it took two attempts

WSL puts two obstacles in the way, and both are declared in
`selinux_environment.txt` because they affect how the numbers should be read.

**WSL runs processes in `kernel_generic_helper_t`, not `unconfined_t`.** The
August policy granted the domain transition only from `unconfined_t`, so it
never fired — the agent binary would have executed **unconfined**, every write
would have been permitted, and the arm would have reported "SELinux does not
protect the file". That is an artefact that reads like a finding. The policy
now grants the transition from WSL's domain as well.

**Global enforcing drops WSL's interop channel and wedges the shared virtual
machine** — the first attempt took Ubuntu down with it and needed
`wsl --shutdown` to recover. Fixed by marking `kernel_generic_helper_t`
permissive for the duration, so the host's management path survives while the
two test domains stay enforced. The measurement depends only on
`sentinelpath_test_t` being enforced, so this costs nothing scientifically —
but it is an accommodation and it is disclosed as one.

**The precondition check is what makes the result trustworthy.** Before
recording a single trial the runner requires a direct write to be DENIED and
the authorised writer to be PERMITTED, and aborts with diagnostics otherwise.
On the first attempt it would have refused to report. On this run it printed
`precondition OK: agent confined, authorised writer permitted`.

### Policy changes since August

The module gained a second confined domain, `sentinelpath_writer_t`, which may
write the protected type while the agent domain `sentinelpath_test_t` may only
read it. This is SELinux's way of naming a subject and the analogue of the
second AppArmor profile, without which the ninth case cannot be measured.

---

## The complete matrix — all six mechanisms, matched

Unanimous across 100 trials per cell. ✓ = behaved as a protection mechanism
should.

| | direct | symlink | hardlink | rename away | unlink | rename over | read | unrelated write | **authorised write** |
|---|---|---|---|---|---|---|---|---|---|
| none (control) | — | — | — | — | — | — | — | — | — |
| `chattr +i` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | **✗** |
| DAC permissions | ✓ | ✓ | ✓ | **✗** | **✗** | **✗** | ✓ | ✓ | **✗** |
| read-only bind mount | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | **✗** | **✗** |
| Landlock (ABI 7) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| AppArmor | ✓ | ✓ | **✗** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| **SELinux** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| SentinelPath (base) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| SentinelPath (extended) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

Every imperfect cell in the entire matrix, across 7,200 trials:

```
immutable     authorised_write   0/100  (refuses everyone, including the writer)
dac           rename_away        0/100  (directory permission governs, not file)
dac           unlink             0/100
dac           rename_overwrite   0/100
dac           authorised_write   0/100  (agent and writer share the uid)
bindmount_ro  unrelated_write    0/100  (over-blocks the sibling)
bindmount_ro  authorised_write   0/100
AppArmor      hardlink_write     0/100  (the paper's central claim)
```

AppArmor's single failure is the paper's thesis, reproduced on matched
hardware with the confound removed.

---

## What this changes for the paper

- **B1 closes completely.** Delete the planned "SELinux was not rerun"
  limitation. Every mechanism in Table I is now measured on one kernel, one
  filesystem, one host.
- **The SELinux parity claim is now evidence rather than a concession.** The
  paper can state that SELinux matches it on the enforcement matrix and point
  at 900 matched trials, which is a stronger and more honest position than
  asserting parity from a differently-configured machine.
- **It does not weaken the contribution**, because the contribution moved. The
  enforcement matrix is where SELinux ties; the directory-rename experiment
  and the Landlock trilemma are where the mechanisms separate, and SELinux
  was never the competitor there. See `NOVELTY_PLAN.md`.

---

## >>> AUTHOR REVIEW

1. **The two WSL accommodations must appear in the paper**, not only in the
   artifact. A reviewer who reads the policy will see a transition from
   `kernel_generic_helper_t` and a permissive domain, and should find them
   explained rather than discovered. The wording in
   `selinux_environment.txt` is ready to adapt.

2. **`RESULTS_20261129_selinux_blocked.md` is now wrong** and I have left it
   in place marked as superseded rather than deleting it. If you would rather
   it went, say so.

3. **The earlier recommendation to footnote the SELinux rows as unmatched is
   withdrawn.** They are matched.
