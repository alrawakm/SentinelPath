> **>>> AUTHOR REVIEW.** Every claim below is sourced from primary
> documentation or the paper itself, with the URL given. **None of it is
> measured by us** — that distinction has to survive into Table I, because
> R1's complaint was precisely that uncited "no" entries are not credible.
> Verify the two arXiv identifiers before citing; I read them through a
> fetching tool, not as PDFs in hand.

# Related work, E1 and E2 — verified capability claims

R1: Table I's "no" entries for related work "are not credible without them",
naming **Tetragon, KubeArmor and Falco** as inode-aware BPF enforcement that
is absent. R1, R2 and R3 together also named **Landlock** and **ActPlane**.

The finding, stated up front: **of the four enforcement systems the reviewers
named, none documents inode-based policy matching.** Three match on path
strings and one does not enforce at all. That is good news for the paper's
claim, and it is now citable rather than asserted.

---

## The rows

| system | how it names the protected object | enforces? | aliasing addressed? | source |
|---|---|---|---|---|
| **Tetragon** | **path strings.** `matchArgs` on a `file` argument supports `Equal`, `NotEqual`, `Prefix`, `Postfix`, `Mask`, `FileType`, `NotFileType`. No inode or device+inode operator is documented. | yes, BPF-LSM, pre-operation | **no** — no mention of hard links, bind mounts or renamed parents in the selector reference | [selectors reference](https://tetragon.io/docs/concepts/tracing-policy/selectors/) |
| **KubeArmor** | **path.** Policies use `matchPaths` / `matchDirectories`. | yes — translates policy into AppArmor, SELinux or BPF-LSM | **no** documented inode matching | [policy specification](https://github.com/kubearmor/KubeArmor/blob/main/getting-started/security_policy_specification.md), [runtime enforcer](https://docs.kubearmor.io/kubearmor/quick-links/kubearmor_overview/runtime_enforcer) |
| **Falco** | n/a | **no — detection only.** It observes, evaluates against rules and alerts; it does not block pre-syscall. Enforcement requires pairing it with something else. | n/a | [Falco vs Tetragon discussion](https://github.com/cilium/tetragon/issues/701), [Falco project](https://falco.org/) |
| **ActPlane** (arXiv:2606.25189) | **path patterns.** The DSL grammar is `"write" "file" PATTERN` with quoted string matching. | yes, BPF-LSM pre-operation on exec, open, read, write, unlink, connect, fork | **not discussed** — hard links, symlinks, bind mounts, renamed parents and path TOCTOU do not appear | [arXiv:2606.25189](https://arxiv.org/abs/2606.25189) |
| **Landlock** (ABI 7) | **inode-keyed grants, with no deny rules** | yes, unprivileged self-restriction | **yes for naming** — rules attach to inodes, so aliases are covered. But see the trilemma below. | measured by us; see `revision_results/20261128/dir_rename/` |
| **guardscope** (arXiv:2611.15223) | n/a — a measurement study | n/a | n/a, different layer | [arXiv:2611.15223](https://arxiv.org/abs/2611.15223) |

---

## Why each row says what it says

### Tetragon — the one that needed care

Secondary sources describe Tetragon as having "inode-based file integrity
monitoring", which would have been a direct hit on our P1 claim. It does not
hold up against the primary reference, and the distinction matters:

- Tetragon **reports** inode information in event metadata — `FileProperties`
  carries an inode number and link count, and rename events include inode,
  device and filesystem.
- Tetragon **matches** policy on path strings. The selector reference lists
  the operators available for a `file` argument and none of them takes an
  inode.

So Tetragon can tell you afterwards which inode was touched, but a Tetragon
policy cannot be written to protect an inode. That is observability, not
inode-bound enforcement, and conflating the two is exactly the error the
secondary sources make. **The paper should state it in those terms**, because
a reviewer who has read the marketing material will otherwise think the row
is wrong.

The FIM feature request ([issue #2409](https://github.com/cilium/tetragon/issues/2409),
closed as completed) is entirely path-based in its design discussion.

### KubeArmor — and a useful independent precedent

Path-based (`matchPaths`), with enforcement delegated to AppArmor, SELinux or
BPF-LSM. Two things worth taking from it:

1. Its **"Limitations of AppArmor based Enforcement"** wiki page is a
   project-maintained statement of the same weakness our paper measures, and
   is worth citing in support of D4.
2. Its v0.9 release notes record that the BPF-LSM enforcer previously
   **handled file-open events but not inode-creation events, so operations
   such as `touch` succeeded even on a blocked path.**

That second point is independent precedent for the kind of gap our hook audit
found. Our `truncate(2)` gap is not an isolated implementation slip in our
prototype: a production BPF-LSM enforcer shipped with a structurally
identical hole and had to close it. **This strengthens B3 considerably** and I
would cite it in the same paragraph that discloses our own gap.

### Falco — the row that was wrong to begin with

Falco does not enforce. A Table I row giving Falco a column of "no" answers
on enforcement properties is misleading in the other direction: the honest
entry is **"detection only; no enforcement"**, with the enforcement columns
marked not applicable. Fixing this is a credibility gain, not a loss.

### ActPlane — the closest neighbour, and complementary

ActPlane is the nearest work: eBPF OS-level policy enforcement for agent
harnesses, with agent-declared policies loaded as higher-authority rules
before the agent starts, evaluated on 361 personal-assistant tasks and
preventing 74% of baseline-unsafe behaviours.

It is **complementary rather than competing**, and the paper should say so
plainly:

- ActPlane's contribution is the **policy pipeline** — bridging
  natural-language intent to kernel-enforceable rules, with a trust boundary
  between agent-authored and higher-authority policy.
- Its object naming is **path patterns**, and aliasing is not discussed. So
  the gap our paper measures applies to ActPlane's file rules as written.
- It does have a trust boundary that resembles subject naming (a privileged
  process loads higher-authority policy before the agent starts), but that is
  **temporal separation, not a subject identity** — it does not express "this
  writer may modify the object while the agent may not", which is what our
  P2 case tests.

The right sentence is something like: ActPlane solves the problem above ours —
getting from intent to a kernel rule — and inherits the object-naming
weakness our measurements characterise. Neither paper substitutes for the
other.

### guardscope — the same question, one layer up

`guardscope` measures which of an agent's 15 action paths a runtime control
can actually check, validating against "kernel-level ground truth". It
operates at the **tool-call abstraction layer**, not the kernel mechanism
layer, and does not touch filesystem routes or kernel security frameworks.

This is a strong citation for the introduction rather than a competitor: it
establishes that *coverage of agent action paths* is a live question in the
literature, and our modification-path table is the kernel-layer answer to the
same question. It also supplies a ready framing for why the work matters —
guardscope needs kernel-level ground truth, and that is what the 14-route
table provides.

---

## What this does to Table I

Three changes, all of which make it more credible:

1. **Split the table into measured rows and cited rows**, and label them. Six
   mechanisms are measured by us on matched hardware (`none`, `chattr +i`,
   DAC, read-only bind mount, Landlock, AppArmor, SELinux, SentinelPath).
   Four are characterised from documentation (Tetragon, KubeArmor, Falco,
   ActPlane). Presenting those as one undifferentiated table is what drew
   R1's objection in the first place.
2. **Every cited "no" now carries the specific capability and a URL** — the
   operator list for Tetragon, `matchPaths` for KubeArmor, the DSL production
   for ActPlane, detection-only for Falco.
3. **Falco's enforcement columns become not-applicable**, not "no".

---

## >>> AUTHOR REVIEW

1. **Verify the two arXiv papers yourself before citing.** ActPlane
   (2606.25189) and guardscope (2611.15223) were read through a fetching tool
   against the arXiv abstract and HTML. The capability claims I drew from
   ActPlane come from its implementation section as rendered; confirm them in
   the PDF. I would not want a reviewer to be the first person to check.

2. **The Tetragon row is the one a reviewer will challenge**, because
   secondary sources say "inode-based FIM". Pre-empt it in the text: report
   that Tetragon carries inode data in its *events* and matches policy on
   *paths*, cite the selector reference, and the objection dies.

3. **The KubeArmor `touch` precedent is worth real space.** It is independent
   evidence that hook-coverage gaps occur in production BPF-LSM enforcers,
   which turns our self-found `truncate(2)` gap from an embarrassment into an
   instance of a known class.

4. Still unmeasured: none of these four systems was run. The paper should not
   imply otherwise, and the measured/cited split in Table I is how to make
   that unmissable.
