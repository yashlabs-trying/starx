# 00 — Executive Findings

**Program:** starx — universal agent performance reverse-engineering
**Scope executed:** 3 of 5 agents (OpenCode, Kilo, Pi) on 2 local diagnostic tasks, 19 verified runs
**Model:** `deepseek-v4-pro` via OpenCode Go (`https://opencode.ai/inference/go/openai/v1`), flat subscription
**Date:** 2026-12-10

---

## TL;DR

1. **All executed agents are correct**: 19/19 runs passed independent verifiers (visible tests, hidden tests, no test tampering, exact data reconciliation). No correctness regression was observed because **no intervention was built** (per instruction: this is a measurement/report program only).
2. **Wall-clock ranking (median):** Pi 33.4 s < OpenCode 35.1 s < Kilo 58.2 s. Kilo is ~1.7× slower than Pi on identical model and hardware, and its variance is far larger (44–107 s vs 24–42 s).
3. **Hosted inference dominates.** Median time-to-first-token was **2.54 s**, average **2.89 s**. A single reasoning-heavy call took **10.0 s** (718 reasoning tokens). Local agent CPU work is a small fraction of the critical path.
4. **Provider prompt-cache reuse is only ~24.6% of input tokens** across observed requests. Context grows within a task (Pi: 3,005 → 5,326 prompt tokens in one session), so a large repeated prefix is being re-sent without full cache hits.
5. **Concrete host/runtime friction is real and measurable**: agents emit POSIX/PowerShell-ambiguous shell, one Kilo run wasted a turn discovering `python3` is a Windows Store stub, and OpenCode/Kilo performed full recursive `Get-ChildItem -Recurse -File` listings (including `__pycache__`) rather than targeted reads.
6. **Verdict: NO-GO for a standalone "universal accelerator" on this evidence** — the removable, externally-controllable critical-path work is small relative to hosted inference. **Conditional-GO** only for narrow, measurable mechanisms (tool-result/context reuse to lift cache hit rate, parallel independent tool calls, shell adaptation) that must be validated on the full workloads before any product claim. See `09_FINAL_GO_NO_GO.md`.

## What answered the original research question

> What makes modern agents slow, how much is avoidable, and can it be removed externally without hurting correctness?

- **Slow:** dominated by hosted model latency (TTFT + generation + reasoning), then by multi-turn loops, then by tool/shell friction and context re-transmission.
- **Avoidable (locally, externally):** duplicate reads/listings, redundant context growth, cache-unfriendly prompt churn, shell mis-adaptation, serial independent reads.
- **Not avoidable externally:** GPU prefill/queueing and model reasoning time at the hosted provider. These are the majority of the budget and cannot be accelerated from outside without provider cooperation.

## Comparison to the brief's decision gates

| Gate | Required | Observed | Result |
|---|---|---|---|
| ≥30% median latency reduction OR ≥25% lower cost | on a meaningful workload | No intervention built; no reduction claimed | ❌ not met |
| Benefit across ≥3 agents | 3+ | measurement only, no optimisation | ❌ |
| No correctness regression | required | 19/19 correct | ✅ (baseline) |
| Supported external integration path | required | provider-tap + OpenCode extension work; Go needs a session header | ✅ (partial) |
| Low optimizer overhead | required | n/a (none built) | — |

## Biggest surprises

- **Kilo (an OpenCode fork) is materially slower and noisier than OpenCode** on the same model/tasks — a runtime-overhead finding, not a model finding.
- **Pi is the fastest** despite being a different, lighter runtime — evidence that runtime choice matters more than language here.
- The **OpenCode Go gateway requires `x-opencode-session`**; even a correctly-authenticated third-party agent (Pi) is rejected (HTTP 400) without it. This is itself an integration-surface finding: external agents need a header-injecting intermediary.

## Deliberately not built

No optimizer, gateway, dashboard, or fork. This program only measured and documented, as instructed.
