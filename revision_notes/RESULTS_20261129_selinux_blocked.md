> **SUPERSEDED — 29 November 2026.** A second attempt succeeded. All six
> mechanisms now run on one machine, one kernel and one filesystem, and B1 is
> closed. See `RESULTS_20261129_selinux_complete.md`. This document is kept
> only as a record of the first attempt and the two WSL obstacles it found,
> both of which the successful run had to work around.

# SELinux on matched hardware — attempted, and blocked

29 November 2026. This is the one piece of B1 that did not come off, and it
is written up as carefully as the successes because the reason matters for
what the paper can claim.

**Outcome: the SELinux arm could not be completed on this machine.** Not for
lack of trying, and not because the policy was wrong — the policy builds,
installs and labels correctly. It is blocked by two independent properties of
WSL. The work done is reusable on a real Fedora host, and that is what it now
needs.

---

## Why it was attempted this way

R1's concern (B1) is that AppArmor and BPF-LSM ran on WSL2 with ext4 while
SELinux ran on Fedora 43 with Btrfs over LUKS, a different kernel and a
different machine — so "SentinelPath matches SELinux" cannot be read off that
design.

Five of the six arms were rematched on 28 November: AppArmor, Landlock,
`chattr +i`, DAC and the read-only bind mount all now run on kernel
6.18.58.1, ext4, one boot, alongside BPF-LSM. SELinux was the remaining arm,
and it cannot share a boot with AppArmor because only one major LSM can be
active at a time.

The approach chosen was a **Fedora WSL instance on the same host**. WSL2 runs
every distribution on a single shared kernel, so a Fedora instance would have
used the identical kernel (6.18.58.1), the identical filesystem type (ext4),
the same hardware and the same hypervisor as the other five arms. Only the
distro userland would have differed — a far smaller and statable gap than
"different machine, kernel and filesystem".

That reasoning still holds. The execution is what failed.

---

## What worked

- **Fedora Linux 44 installed** as a WSL instance, confirmed running on kernel
  `6.18.58.1-microsoft-standard-WSL2` with an ext4 root — the same kernel and
  filesystem as every other arm.
- **SELinux is compiled into the WSL kernel** (`CONFIG_SECURITY_SELINUX=y`,
  with `BOOTPARAM` and `DEVELOP`), and switching the `.wslconfig` LSM line put
  it in the active list: `capability,landlock,yama,safesetid,selinux,bpf,ima`.
- **The image was relabelled successfully.** The Fedora WSL image ships
  mislabelled (everything `mock_var_lib_t`, an artefact of building the image
  in mock); `restorecon -R /` fixed it, with `/usr/bin/bash` ending at
  `shell_exec_t` and `/usr/sbin/init` at `bin_t`.
- **The policy module was extended, built and installed.**
  `sentinelpath_selinux_v2` adds a second confined domain,
  `sentinelpath_writer_t`, which may write the protected type while the agent
  domain `sentinelpath_test_t` may only read it — the SELinux analogue of the
  second AppArmor profile, so the ninth case (`authorised_write`) would be
  measured identically across arms.
- **Both entry points labelled correctly:**
  `sentinelpath_test_exec_t` on the agent binary and
  `sentinelpath_writer_exec_t` on the writer.

Everything up to the moment of enforcement worked.

---

## The two blockers

### 1. WSL runs processes in `kernel_generic_helper_t`, not `unconfined_t`

The run reports its own context as:

```
caller context: system_u:system_r:kernel_generic_helper_t:s0
```

The policy grants the domain transition from `unconfined_t`
(`domtrans_pattern(unconfined_t, sentinelpath_test_exec_t,
sentinelpath_test_t)`). From `kernel_generic_helper_t` that transition never
fires, so the agent binary would have executed **unconfined** — and every
write to the protected file would have been permitted.

That failure mode is worth dwelling on, because the result would have looked
like a finding: "SELinux does not protect the file." It would have been an
artefact of WSL's init, not a property of SELinux. The matrix runner has a
precondition check written specifically to refuse that — it verifies that a
direct write is denied *before* recording any trial, and aborts with a
diagnostic if it is not. That check is the reason no wrong number was
produced here.

It is fixable by adding transition rules from WSL's helper domain, but those
rules would be a WSL artefact baked into a policy the paper ships as its
artifact. That is not something to do quietly.

### 2. Global enforcing wedges the entire WSL virtual machine

`setenforce 1` immediately killed the session. WSL's interop shim is not
labelled by any policy, so enforcing denies it and the service connection
drops:

```
Error code: Wsl/Service/WSAETIMEDOUT
Error code: Wsl/Service/E_UNEXPECTED
```

Running the work detached from that channel did not help: because every WSL
distribution shares one virtual machine, the wedge took **Ubuntu down with
it** — `Wsl/Service/CreateInstance/E_ABORT` — and only `wsl --shutdown`
recovered it.

A watchdog was armed before enforcing (`setenforce 0` after 900 seconds
regardless of outcome), precisely so the system could not be left enforcing
if the run died. In the event the forced shutdown came first.

---

## Current state — everything restored and verified

- `.wslconfig` restored from `.wslconfig.bak_before_selinux_20261129`; active
  LSMs back to `capability,landlock,yama,safesetid,apparmor,bpf,ima` with
  `apparmor enabled: Y`.
- Ubuntu-22.04 healthy; repository clean at `c8198ca`, nothing lost.
- **The BPF-LSM arm re-verified after the excursion**: 9/9 cases unanimous
  across 20 trials, identical to the 28 November run. The environment is
  demonstrably back to where it was.
- Fedora Linux 44 is still installed, SELinux disabled (no policy is loaded at
  boot, so it is inert). It costs about 2 GB. **I have not removed it** — say
  the word and I will, or keep it if you want to retry.

---

## What this means for the paper

The confound is **reduced but not eliminated**, and the paper should say so
in exactly those terms:

- Five of six mechanisms — AppArmor, Landlock, `chattr +i`, DAC, read-only
  bind mount — now run on one machine, one kernel (6.18.58.1), one filesystem
  (ext4), alongside BPF-LSM. For those comparisons R1's objection is answered.
- The **SELinux figures remain the August Fedora 43 measurements**, on a
  different kernel (6.17.1), filesystem (Btrfs over LUKS) and machine. Every
  claim that compares SentinelPath to SELinux must carry that caveat
  explicitly. It is not honest to present a six-mechanism table as if all six
  were matched.

The good news is that the headline comparison no longer depends on SELinux.
The contribution now rests on the directory-rename experiment and the
Landlock trilemma, both measured on fully matched hardware. SELinux matters
for the related-work positioning, not for the central claim.

---

## What it would take to finish it

A real Fedora host — bare metal, a Hyper-V or VirtualBox VM, or a cloud
instance — where enforcing mode is normal and does not take the machine's
management channel with it. On such a host the remaining work is small,
because the hard parts are done and in the repository:

- `revision_code_20261128/selinux_v2/sentinelpath_selinux_v2.te` and `.fc` —
  the extended policy with the authorised-writer domain
- `sentinelpath_writer.c` — the authorised writer
- `run_selinux_matrix_v2.sh` — the nine-case runner with the precondition
  check that refuses to report an unconfined run
- `sp_selinux_run.sh` — the full procedure, including the relabel

Estimated effort on a suitable host: under an hour, most of it the relabel.

The one policy change needed there: nothing. On a normal Fedora system the
login shell is `unconfined_t`, so the domain transition fires as written — the
`kernel_generic_helper_t` problem is WSL-specific and disappears.

---

## >>> AUTHOR REVIEW

1. **Do you have a Fedora machine or VM available?** That is all this needs.
   The August run was on `localhost-live.mshome.net` — if that host still
   exists, the whole arm is an hour's work and B1 closes completely.

2. **Until then, the SELinux rows in Table I must be marked as unmatched.**
   My recommendation: a footnote on those cells giving the August kernel,
   filesystem and host, and a sentence in the limitations saying the SELinux
   comparison alone was not rerun on matched hardware and why. That is
   stronger than quietly presenting six matched arms, and it is the kind of
   disclosure R1 and R2 explicitly credited.

3. **Fedora 44 is still installed** (~2 GB). Tell me whether to remove it.

4. **Nothing was lost and nothing in the manuscript was edited.** The
   repository, the committed branch and every result from 28 November are
   intact, and I re-ran an arm afterwards to prove the environment is back to
   where it was.
