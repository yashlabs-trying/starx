# 06 — Intervention Experiments

**Per instruction, no optimisation was implemented.** This section documents the
measurement infrastructure that *would* run interventions, and the honest status
of each candidate.

## What was actually built and run (measurement only)

| Item | Status | Path |
|---|---|---|
| Local provider-tap (OpenAI-compatible proxy, header injection + telemetry) | ✅ built, used | `provider-tap/tap.py` |
| Pi adapter (custom provider extension) | ✅ built, used | `adapters/pi-tap/index.ts` |
| Matrix runner (headless, per-run isolation, verifiers, tap deltas) | ✅ built, used | `scripts/run_matrix.py` |
| Independent verifiers (T01 with tamper hash, T02 reference impl) | ✅ built, used | `verifiers/` |
| Aggregator + artifact export | ✅ built, used | `scripts/aggregate.py`, `scripts/export_artifacts.py` |

## Ablation status (A–E from the brief)

| Arm | Meaning | Status |
|---|---|---|
| A — Native agent | baseline | ✅ measured (19 runs) |
| B — Native + instrumentation | tap on Pi; wall-clock on all | ✅ (Pi tap, others wall-clock) |
| C — Native + native optimisations | provider cache already on | ✅ implicitly |
| D — Candidate intervention | — | ❌ not built (instructed not to) |
| E — Intervention disabled | — | ❌ n/a |

## Candidate experiments (designed, not executed)

These are the smallest valid follow-ups, each paired and correctness-gated:

1. **Exact tool-result cache** (key: path+mtime+size+hash; read-only ops only).
   - Expected: 3–8% wall on T01/T02; larger on read-heavy tasks.
   - Risk: stale reads; must invalidate on mtime/hash change.
2. **Context prefix stabilisation → cache-hit lift.**
   - Metric to move: cache-hit fraction 24.6% → target ≥60%.
   - Expected: 30–45% token-cost cut; 8–18% wall (prefill is not all of TTFT).
3. **Shell adaptation shim** (`python3`/`ls`/`cat`/`grep` → host).
   - Expected: removes occasional retry spikes; low average.
4. **Parallel independent reads** (hook-level, per agent).
   - Expected: ~0 here; 10–30% on fetch-heavy tasks.
5. **Deterministic substitution** for validation/parsing.
   - Expected: 10–25% by cutting turns; quality-sensitive.

## What we can already state without building

- Instrumentation overhead was small: the tap added proxy hops yet Pi still posted
  the **fastest median** (33.4 s). So a thin local proxy is affordable.
- The mechanism that most reliably reduces time is **fewer/smaller model turns**,
  because TTFT × turns is the dominant term — not micro-optimising local code.

## Required controls for any future run

- Randomised order, fresh workspaces, independent verifiers (already in runner).
- Paired A vs D per task, ≥5 reps, report median + IQR.
- Correctness gate before speed: a faster wrong answer is a failure.
- Track `list_cost` and token volume, not just wall time (Go is flat-rate).

## Reproduce

```powershell
$env:OPENCODE_API_KEY = (your Go key)   # or rely on .env
python scripts/run_matrix.py --agents opencode,kilo,pi --tasks t01,t02 --model deepseek-v4-pro --reps 3
python scripts/aggregate.py
python scripts/export_artifacts.py
```
