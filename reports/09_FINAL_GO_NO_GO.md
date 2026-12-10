# 09 — Final GO / NO-GO

## Verdict: **NO-GO** for a standalone universal accelerator (as of this evidence)

This is a **successful research outcome**: it prevents building a heavy product on
an assumption the data does not support.

### Why NO-GO

1. **Most latency is inaccessible hosted inference.** Median TTFT 2.54 s per call,
   ~6 calls/task, one reasoning turn at 10 s. The provider-side prefill/decode is
   the dominant term and cannot be improved from outside.
2. **The removable critical-path work is small on realistic local tasks.** The
   stacked *theoretical* ceiling is ~20–30% wall / ~35–45% tokens; **achieved = 0%**
   (no intervention built, per instruction).
3. **Strong-GO thresholds are not met.** No ≥30% median wall reduction and no ≥25%
   measured cost reduction were demonstrated.
4. **Coverage is incomplete.** Only 3/5 agents were executable (Goose blocked by
   host policy; Hermes repo 1.68 GB, not installed). Cross-agent universality is
   unproven.
5. **The mechanism that most helps is reducing turns/context**, which is
   quality-sensitive and not a clean "install-and-forget" win.

### What would flip this to CONDITIONAL-GO

Run the **targeted follow-up** below and clear the bar on the full workload set:

- **Mechanism:** local tap doing (a) prompt-prefix stabilisation → cache-hit
  24.6% → ≥60%, (b) exact read-result cache, (c) shell normalisation.
- **Gate:** ≥25% reduction in token cost **and** ≥15% wall-time improvement,
  median, across ≥3 agents, with **zero** correctness regressions and low overhead.
- **Sample:** ≥5 reps/task, paired A vs D, random order, independent verifiers
  (already implemented in the harness).

### What to explicitly avoid building

- A generic model gateway / router.
- A new agent runtime or framework.
- An observability dashboard.
- Anything requiring forks of the five agents.
- Anything that adds mandatory model calls to "optimise".
- Any speedup that disables permissions/approvals or trades correctness silently.

### Secondary, still-valuable findings (independent of product)

- **Kilo is ~1.7× slower than OpenCode** on identical model/tasks — a runtime finding.
- **Pi is the fastest** observed runtime despite being a different codebase.
- **`x-opencode-session` is a hard integration gate** for non-OpenCode agents.
- **23.4% of runs exhibit shell/host friction** (1 of ~19 clearly; more latent),
  indicating a shell-shim opportunity.
- The **provider-tap + Pi extension + harness** built here is reusable measurement
  infrastructure for any future optimisation work.

### Confidence

- **High:** correctness of 19/19 runs; hosted-inference dominance; Kilo overhead.
- **Medium:** cache-hit fraction (small sample, mixed pilot runs).
- **Low:** any p95/CI claim; universality across 5 agents; product viability.

### Bottom line for the operator

The evidence says: **do not build the flagship accelerator yet.** Either (1) accept
the NO-GO and stop, or (2) fund the narrow follow-up experiment above. The harness
in this repo already runs it.
