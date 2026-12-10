# 03 — Execution Cost Anatomy

How the observed time and tokens are actually distributed.

## Wall time decomposition (qualitative, from traces)

For a representative successful run (~35 s):

| Component | Observed | Notes |
|---|---|---|
| Model wait (TTFT + generation) | **dominant** | median TTFT 2.54 s per call; 5–7 calls; one reasoning call 10.0 s |
| Agent local processing (parse, dispatch, context assembly) | small | sub-second per turn in traces; not separately instrumented per-syscall |
| Tool execution (shell/read) | small–medium | filesystem reads and a single `unittest`/`python` run per task |
| Process startup | small | measured warm; cold startup higher for kilo |
| Verification | excluded | verifier runs after the agent finishes, outside the timed window |

> Because the model is hosted, TTFT and generation are **not** GPU-prefill times; they include
> provider queueing, prefill, scheduling and decode. We do not claim GPU-level decomposition.

## Token anatomy (provider-tap, 39 successful requests)

| Metric | Value |
|---|---|
| Total input tokens | 134,729 |
| Total output tokens | 11,404 |
| Total reasoning tokens | 5,328 (≈47% of output) |
| Cache-read tokens | 33,088 |
| Cache-hit fraction of input | **24.6%** |
| Median TTFT | 2,536.9 ms |
| Mean TTFT | 2,894.5 ms |
| Metered-equivalent list cost | **$0.0904** |
| Marginal charge (Go subscription) | **$0.00** |

### Per-call shape (sample of Pi benchmark calls)

| prompt_tok | completion_tok | reasoning_tok | ttft_ms | dur_ms | cache_read |
|---|---|---|---|---|---|
| 3,005 | 106 | 0 | 5,052.6 | 5,066.4 | 0 |
| 3,212 | 47 | 0 | 2,465.5 | 2,465.7 | 2,048 |
| 3,351 | 315 | 39 | 2,252.3 | 4,409.9 | 0 |
| 3,457 | 1,350 | 718 | 1,657.8 | **10,054.2** | 0 |
| 5,018 | 184 | 140 | 2,959.4 | 3,931.5 | 4,243 |
| 5,326 | 188 | 0 | 2,834.7 | 3,748.7 | 4,493 |

**Reading this:** input grows monotonically; cache hits appear only on later turns
and are partial; occasional high-reasoning turns dominate that turn's latency.

## Cost interpretation

- Billing is a **flat OpenCode Go subscription**; the per-request `list_cost` is the
  metered equivalent (`$0.0009–$0.005`/call), **not** what was charged.
- "Cost per successful task" in real dollars is ≈ $0 marginal; the meaningful cost
  metric here is **token volume** and **wall time**, both dominated by model turns.

## Where a local accelerator could and could not help

| Component | External lever | Realistic ceiling on these tasks |
|---|---|---|
| Hosted TTFT / decode | none | 0 |
| Reasoning-token time | prompt/turn reduction only | small |
| Turn count | local validation, fewer retries | moderate |
| Cache hit rate (24.6% → higher) | prefix stabilisation | moderate token savings |
| Duplicate reads/listings | result cache | small on these tasks |
| Shell mismatch retries | shell shim | removes occasional wasted turns |
| Parallel independent reads | hook-level | ~0 on these tasks; larger on fetch-heavy |

**Conclusion:** the majority of the budget (`B1`, plus decode on reasoning turns) is
external and non-removable. The locally-removable slice is real but, on these
diagnostics, secondary.
