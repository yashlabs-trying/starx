# 01 — Native Benchmark Results

**Matrix executed:** OpenCode, Kilo, Pi × {T01 repo bug-fix, T02 data reconciliation}
**Runs:** 19 verified executions (includes pilot), `n = 3–4` per cell
**Model / gateway:** `deepseek-v4-pro` / OpenCode Go (`…/inference/go/openai/v1`)
**Inference cost:** flat OpenCode Go subscription; metered-equivalent list cost **$0.0904** for all observed requests.

## T01 — Real repository debugging and repair

A small multi-module Python package with an intentionally wrong pricing computation
(tax applied to the subtotal before discount, and `int()` truncation instead of
`ROUND_HALF_UP`). The agent must read `README.md`, locate the root cause, patch
`inventory/pricing.py`, and pass the suite without editing tests.

Verifier: `verifiers/verify_t01.py` — runs visible `unittest`, injects a hidden
8-case suite, and SHA-256 checks that `tests/` were not modified.

| Agent | n | Pass | Median | Min | Max |
|---|---|---|---|---|---|
| opencode | 4 | 4/4 | 34.34 s | 28.09 s | 40.10 s |
| kilo | 3 | 3/3 | 51.02 s | 44.01 s | 55.68 s |
| pi | 3 | 3/3 | 27.75 s | 24.27 s | 41.97 s |

## T02 — Data analysis and reconciliation

Two quarterly CSV files + a `customers.json` region map. The agent must apply exact
validation/dedupe/normalisation rules and emit `result.json`.

Reference expected (`verifiers/verify_t02.py`):
`rows_valid=7, rows_dropped=7, duplicates_removed=2, total_revenue=1922.85` with
regions `east=380.0, north=1250.25, south=250.5, west=42.1`.

| Agent | n | Pass | Median | Min | Max |
|---|---|---|---|---|---|
| opencode | 3 | 3/3 | 38.22 s | 34.96 s | 58.97 s |
| kilo | 3 | 3/3 | 83.62 s | 60.62 s | 107.16 s |
| pi | 3 | 3/3 | 36.93 s | 29.94 s | 42.40 s |

## Per-agent roll-up

| Agent | n | Pass | Median | Min | Max | Model calls (tap) | Input tok | Output tok |
|---|---|---|---|---|---|---|---|---|
| pi | 6 | 6/6 | 33.44 s | 24.27 s | 42.40 s | 36 | 132,159 | 11,379 |
| opencode | 7 | 7/7 | 35.10 s | 28.09 s | 58.97 s | n/a (native) | n/a | n/a |
| kilo | 6 | 6/6 | 58.15 s | 44.01 s | 107.16 s | n/a (native) | n/a | n/a |

> opencode/kilo ran natively against the `opencode-go` provider (no per-request
> proxy), so token counts are not captured for them; pi ran through the local
> provider-tap and therefore has full per-call telemetry.

## Correctness

- 19/19 runs passed.
- Verifiers are independent of the agents and were written before execution.
- T01 additionally proves the agents did not disable or edit tests (hash check).

## Conditions / caveats

- Small tasks (seconds-scale); results are directional, not production-grade.
- `n = 3–4` per cell — no p95, no confidence intervals.
- Single host: Windows 11, i5-1155G7, 15.7 GB RAM. Model is hosted; GPU unknown.
- Kilo's high variance (44–107 s) is itself a finding and warrants more reps.
- T01 pre-existing `/workspace` `__pycache__` appears in listings (template artifact);
  it does not affect correctness because `PYTHONDONTWRITEBYTECODE` is not set and
  Python regenerates cache — noted as a source of listing noise, not a scoring error.

## Failed / blocked runs

- **Goose:** not run — host Windows Application Control policy blocks `goose.exe`.
- **Hermes:** not run — repository ~1.68 GB; working tree did not materialise in-session.

Raw per-run records: `results.json`, `results.csv`, and `experiments/runs/*/`.
