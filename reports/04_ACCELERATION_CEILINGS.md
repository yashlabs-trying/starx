# 04 — Theoretical Acceleration Ceilings

Amdahl-style reasoning over the measured run shape. These are **upper bounds on
paper**, not achieved savings. Nothing was implemented, so all figures are
theoretical unless labelled "measured".

## Baseline shape used

- Median task duration (across agents): ≈ 36–42 s.
- Median TTFT ≈ 2.54 s × ~6 turns ≈ 15 s of pure "wait for first token".
- Decode + reasoning on top (one turn observed at 10 s).
- Local tool + processing: a few seconds.
- ~24.6% of input is cache-served; the rest re-prefilled.

## Ceiling calculations

### C1 — Endpoint-only / gateway ceiling
A hypothetical perfect proxy (zero added latency, free header injection) changes
**nothing** about TTFT or decode. It can only:
- reduce duplicate calls (none observed to be wasted beyond normal),
- improve cache reuse.

**Ceiling ≈ 0–5%** on these tasks. **Verdict: not worth a gateway.**

### C2 — Exact tool-result reuse ceiling
Removes duplicate reads/listings and repeated `result.json` reads.
Observed duplicates are small (a handful of calls). Tool time is a small fraction.

**Ceiling ≈ 3–8%** wall time on T01/T02; larger (~15–25%) on read-heavy workloads
with big immutable files — unproven here.

### C3 — Safe parallelism ceiling
Only independent reads can overlap. Latency saved = (serial tool time − longest tool).
On these tasks tool time is small.

**Ceiling ≈ 0–5%** here; potentially **10–30%** on fetch-heavy (Composio/T02-large) tasks.

### C4 — Context / cache optimisation ceiling
Two levers: (a) shrink context, (b) raise cache-hit from 24.6% upward.
If prefix stabilisation lifts cache-hit to ~70–80% and input shrinks ~20%, prefill
token cost drops meaningfully, but **TTFT is not purely prefill** at a hosted
provider, so wall-time gain is less than token gain.

**Ceiling ≈ 8–18%** wall time; **~30–45%** token-cost reduction. Quality-sensitive
if any content is summarised rather than losslessly deduped.

### C5 — Deterministic execution substitution ceiling
Replace model-driven validation/parsing with code (e.g., the verifier already does
exactly this). Removes turns but risks quality if over-applied.

**Ceiling ≈ 10–25%** by cutting 1–2 turns; strongly task-dependent.

### C6 — Shell adaptation ceiling
Remove occasional wasted turns (e.g., `python3` stub). Low frequency here.

**Ceiling ≈ 0–5%** average; eliminates worst-case retry spikes (kilo t02 107 s).

### C7 — Self-hosted inference ceiling
Not measured (no local GPU). Could theoretically cut TTFT for small models, but
would likely reduce quality and is out of scope. **Unknown / not recommended.**

## Combining ceilings (do not naively add)

Bottlenecks overlap (context reduction also raises cache reuse; turn reduction
also reduces context). A realistic *stacked* bound on these small tasks:

```
Best plausible stacked ceiling ≈ 20–30% wall time, 35–45% token cost
Achieved (this program)         = 0% (no intervention built)
```

## Why 2×/3×/4× is not credible here

- >50% of wall time is hosted TTFT/decode — untouchable externally.
- Even perfect local elimination cannot exceed the model-wait floor.
- **A 2× claim would require changing the model, the provider, or the number/
  size of prompts — all of which are outside a "drop-in accelerator".**

## Decision-gate check

The brief's Strong-GO requires ≥30% median latency reduction **or** ≥25% lower
cost, measured. The theoretical stacked ceiling (20–30% wall, 35–45% tokens) sits
**at best on the edge** and only for token cost; wall-time acceleration is below
30% and unproven. **Strong-GO is not supported by this data.**
