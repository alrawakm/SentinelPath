# Overhead — the +96.98%, and a problem with how it was reported

Fourth results document of 28 November 2026. Addresses C6 (R1 and R3): the
microbenchmarks "say little about agent workloads", and R3's request that the
**+96.98% on an authorised protected write** be investigated.

Raw data: `revision_results/20261128/overhead/` (8 independent runs each of the
base and no-logging variants, 3 of the extended variant, 30 trials per
condition per run) and `revision_results/20261128/session_workload/`.
Code: `run_overhead.sh`, `analyse_overhead.py`, `compare_variants.py`,
`run_session_workload.sh`, `analyse_session.py`.

Three findings. The third is the one that needs acting on.

---

## 1. The +96.98% reproduces, and roughly two-thirds of it is event logging

The recorded figure reproduces: **+93.11%** on the first run, mean **+68.45%**
across 8 independent runs.

To find out what the cost actually is, I built a diagnostic variant
(`sentinelpath_nolog.bpf.c`) that is byte-for-byte the same policy with the
per-operation ringbuf event removed — nothing else changed. It gives up the
audit trail, so it is a measuring instrument, not a proposed configuration.

Authorised-write overhead, 8 independent runs each:

| variant | per-run overhead % | mean |
|---|---|---|
| base | +65.4, +68.8, +91.1, +43.5, +57.6, +75.6, +89.5, +56.1 | **+68.45** |
| no logging | +14.4, +17.8, +45.2, +13.6, +43.4, +13.1, +17.2, +25.6 | **+23.80** |

Difference **+44.65 points, permutation p = 0.0003**.

So about **two-thirds of the authorised-write cost is emitting the event, not
making the decision.** That is the answer to R3's question, and it has a
design consequence: the expensive part is the audit trail, which is optional
per-operation and could be sampled, batched, or restricted to denials.

The method passes its own control. On `monitored_unrelated_write` and
`protected_read` the two variants execute *identical* code — neither logs,
because the inode does not match or the access is not a write — and the test
correctly finds no difference (p = 0.51 and p = 0.86). It detects a
difference where one must exist and none where none should.

### Related: the −37% on a denied write is an artefact, not a speedup

`protected_unauthorized_write` measures **−36.99%** — enforcement appears to
make it *faster*. It does not. The `open` is refused, so the `pwrite` and
`close` never execute; the benchmark is timing a shorter code path. This must
not be reported as a benefit, and if it is left in the paper unexplained a
reviewer will reasonably ask what else was measured carelessly.

---

## 2. At session scale the cost disappears into the noise

R1's objection was that microsecond operations on WSL2 say little about agent
workloads. So I measured a session-shaped workload instead: scaffold a
200-file source tree, recursive grep, read and rewrite every file, compile the
tree, `git add` and commit — with the protected file sitting inside the tree
throughout but never touched by the work. That last point matters: this
measures the realistic steady-state cost of having the program *attached*,
with hooks firing on every file operation and returning early at the inode
check.

Mean wall-clock across 3 independent runs of 10 repetitions each:

| phase | enforcement off | base | extended |
|---|---|---|---|
| create tree (200 files) | 26.0 ms | 28.4 ms | 27.3 ms |
| recursive grep | 11.1 ms | 11.1 ms | 11.3 ms |
| read + rewrite all | 100.2 ms | 152.2 ms | 98.1 ms |
| compile | 196.9 ms | 210.5 ms | 264.2 ms |
| git commit | 342.9 ms | 333.7 ms | 302.3 ms |
| **session total** | **677.2 ms** | **735.9 ms** | **675.9 ms** |

Point estimates: base **+8.67%**, extended **−0.20%**.

A negative point estimate for the variant with *more* hooks is the clearest
possible sign that the difference is below the measurement floor. Run-to-run
spread on the session total is ±103 ms — about 15% — and the range across
run-pairings spans −11% to +50%.

**The honest statement is that enforcement overhead on a session-shaped
workload is not distinguishable from zero on this machine.** Not "overhead is
zero" — below the noise floor of this setup. That is a more useful and more
defensible answer to R1 than any single-figure percentage, and it is good news
for the paper: the microsecond figures overstate what a real workload pays.

---

## 3. The reported confidence intervals understate the uncertainty — the same error R1 found elsewhere

This is the finding that needs acting on, because it affects numbers already
in the manuscript.

The paper reports overhead as **4.93% from means, 6.12% from paired ratios, CI
[0.65%, 11.98%]**, and **+96.98%** for the authorised write. Those intervals
come from bootstrapping the 30 trials *within a single run*. They therefore
capture only within-run variance.

The dominant variance is **between** runs. Across 8 independent runs of the
identical measurement, the authorised-write overhead ranges **+43.5% to
+91.1%** — a spread of 47.6 points. The baseline itself drifts from 8,819 to
11,754 ns per operation between runs.

So a reported interval of [77.84, 109.32] from one run is not wrong
arithmetic; it is answering a narrower question than the one the paper asks.
The trials within a run are not independent replications of the measurement —
they share a kernel state, a page cache and a scheduler regime.

**This is structurally the same error R1 identified in C8**, where the 69/69
interval "treats dependent samples as independent", and in D5, where 8
deterministic classes repeated 100 times were called 800 trials. Three
instances of one habit: treating repetitions inside a correlated block as
independent samples.

### What to report instead

- Authorised write: **median ~68% across 8 independent runs, range 44–91%**.
  No two-significant-figure point estimate, no bootstrap CI from one run.
- Aggregate overhead: re-derive from between-run spread, or state the range.
- Session workload: **not distinguishable from zero**, with the ±15% run-to-run
  spread quoted so the reader can see why.
- The −37% on denied writes: explain it as a shorter code path, or drop it.

Getting ahead of this is worth doing. The paper's credit from all three
reviewers was for transparent reporting; finding and fixing this ourselves is
consistent with that, and having a reviewer find a third instance of the same
statistical habit would not be.

---

## The extended variant costs nothing measurable

Three runs of the extended variant give authorised-write overheads of +109.9,
+78.6 and +51.9% — straddling the base variant's range (43.5–91.1). On the
session workload it is indistinguishable from enforcement off. The four extra
hooks (`path_truncate`, `inode_link`, `inode_setattr`, `inode_setxattr`) are
not on the write hot path, so this is the expected result, but it needed
measuring rather than assuming. Three runs is thin; if the paper claims
equivalence, run more.

---

## >>> AUTHOR REVIEW

1. **Numbers in the manuscript need changing.** Not because they were computed
   wrongly, but because the intervals describe within-run variance while the
   text reads as though they describe the uncertainty on the measurement. My
   recommendation is in "What to report instead" above. **I have changed
   nothing** — this is a change to reported results and it is yours.

2. **The −37% on denied writes** is currently in the paper as a measurement.
   It is an artefact of a shorter code path. It should be explained or removed.

3. **The event-logging finding is usable as a design point**, not just a
   limitation: two-thirds of the authorised-write cost buys the audit trail,
   and that is a knob. If you want, the next step is a sampled-logging variant
   — but that is new design work, so I have not started it.

4. **Three replicates of the extended variant is not enough** to claim
   equivalence in print. Say "no measurable difference across three runs" or
   let me run more.
