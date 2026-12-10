# starx — Universal Agent Performance Reverse-Engineering

A measurement-first research program: *what makes modern AI coding agents slow, how
much is avoidable, and can it be removed externally without hurting correctness?*

**This repo contains findings and a reusable measurement harness — not a product.**
No optimiser, gateway, or agent fork was built (by design).

## Headline results (2026-12-10)

- Benchmarked **OpenCode 1.19.0, Kilo 7.8.40, Pi 0.73.1** on 2 diagnostic tasks,
  **19 verified runs, 19/19 correct** (visible + hidden tests, no test tampering,
  exact data reconciliation).
- **Median wall time:** Pi 33.4 s < OpenCode 35.1 s < Kilo 58.2 s.
- **Hosted inference dominates.** Median TTFT 2.54 s/call, ~6 calls/task, one
  reasoning turn at 10 s. Provider prompt-cache hit only **24.6%** of input.
- **Verdict: NO-GO** for a standalone universal accelerator on this evidence.
  Conditional-GO only for a narrow, measured follow-up. See
  [`reports/09_FINAL_GO_NO_GO.md`](reports/09_FINAL_GO_NO_GO.md).
- **Blocked agents:** Goose (host Application Control policy blocks `goose.exe`),
  Hermes (repo ~1.68 GB, not installed in-session).

## Start here

| Report | Contents |
|---|---|
| [`reports/00_EXECUTIVE_FINDINGS.md`](reports/00_EXECUTIVE_FINDINGS.md) | answers + gate check |
| [`reports/01_NATIVE_BENCHMARKS.md`](reports/01_NATIVE_BENCHMARKS.md) | per-task/per-agent results |
| [`reports/02_BOTTLENECK_ENCYCLOPEDIA.md`](reports/02_BOTTLENECK_ENCYCLOPEDIA.md) | every measured bottleneck |
| [`reports/03_EXECUTION_COST_ANATOMY.md`](reports/03_EXECUTION_COST_ANATOMY.md) | time/token breakdown |
| [`reports/04_ACCELERATION_CEILINGS.md`](reports/04_ACCELERATION_CEILINGS.md) | Amdahl-style limits |
| [`reports/05_UNIVERSAL_COMPATIBILITY.md`](reports/05_UNIVERSAL_COMPATIBILITY.md) | cross-agent matrix |
| [`reports/06_INTERVENTION_EXPERIMENTS.md`](reports/06_INTERVENTION_EXPERIMENTS.md) | what was built/run |
| [`reports/07_MINIMAL_PRODUCT_ARCHITECTURE.md`](reports/07_MINIMAL_PRODUCT_ARCHITECTURE.md) | smallest defensible shape |
| [`reports/08_COMPETITION_AND_ADOPTION.md`](reports/08_COMPETITION_AND_ADOPTION.md) | landscape |
| [`reports/09_FINAL_GO_NO_GO.md`](reports/09_FINAL_GO_NO_GO.md) | the verdict |
| [`reports/architecture/`](reports/architecture) | per-agent architecture + cross comparison |

Machine-readable: `results.json`, `results.csv`, `bottlenecks.json`,
`compatibility.json`, `spend-ledger.json`, `source-evidence.json`,
`experiment-manifest.json`, `research.lock.json`, `reports/aggregate.json`.

## Harness

```
provider-tap/      OpenAI-compatible local proxy: injects OpenCode-Go session header,
                   logs per-request tokens/TTFT/cost; lets non-native agents use Go models
adapters/pi-tap/   Pi extension registering the tap as a provider
fixtures/          T01 (buggy pricing repo), T02 (sales reconciliation data)
verifiers/         independent, agent-agnostic verifiers (+ hidden tests, tamper hash)
scripts/
  run_matrix.py      headless N-agents x M-tasks runner, verifies, records telemetry
  aggregate.py       per-cell/per-agent stats
  export_artifacts.py machine-readable outputs
workloads/         task prompt definitions
traces/            provider-level telemetry (gitignored raw)
experiments/runs/  per-run workspaces, stdout/stderr, verdicts (gitignored)
```

### Reproduce

```powershell
# put OPENCODE_API_KEY (OpenCode Go) in .env, then:
python scripts/run_matrix.py --agents opencode,kilo,pi --tasks t01,t02 --model deepseek-v4-pro --reps 3
python scripts/aggregate.py
python scripts/export_artifacts.py
```

Requires: Node (for opencode/kilo/pi), Python 3.13. The tap is auto-started by the runner.

## Secrets

`.env` holds keys and is **gitignored**. Raw traces and run workspaces are gitignored.
No keys are committed. Rotate any key that has been shared in plaintext.

## Limitations (read before quoting numbers)

- Only 3/5 agents executed; Goose and Hermes are documented as blocked, not benchmarked.
- Tasks are small local diagnostics, not the full 5 hard workloads.
- `n = 3–4` per cell → directional, not p95/CI.
- Go is a flat subscription; `list_cost` is a metered equivalent, not a per-run charge.
- opencode/kilo ran native (no per-request tap telemetry); pi ran through the tap.
