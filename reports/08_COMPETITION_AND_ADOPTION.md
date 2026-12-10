# 08 — Open-Source Competition and Adoption

> This section is a **research summary with source-level claims kept conservative**.
> Anything not verified in this session is marked as needing confirmation. No claim
> is made that "nobody has built this".

## The agent landscape (as pinned)

| Agent | Repo | Pinned SHA | License | Note |
|---|---|---|---|---|
| OpenCode | anomalyco/opencode | `da5e8f1…` | MIT | baseline; native `opencode-go` provider |
| Kilo | Kilo-Org/kilocode | `ab82cc1…` | MIT | OpenCode-derived fork; heavier runtime |
| Pi | earendil-works/pi | `954f668…` | MIT | installed pkg is `@mariozechner/pi-coding-agent` 0.73.1 (different lineage) |
| Hermes | NousResearch/hermes-agent | `b9a2fbe…` | NOASSERTION | 1.68 GB repo; not installed |
| Goose | aaif-goose/goose | `1e8021b…` | Apache-2.0 | Rust; binary blocked on this host |

## Direct competitors to a "drop-in accelerator"

Categories that already exist and overlap with the plan:

1. **Prompt/response proxies** (OpenAI-compatible gateways, caching proxies).
   They help with caching/routing but generally **do not** understand agent tool
   loops, shell friction, or agent-specific context assembly.
2. **Agent-native plugin ecosystems** (OpenCode/Kilo plugins, Pi extensions).
   Deep control, but **per-agent** and not universal.
3. **MCP servers** (tool add/observe). Cannot touch model/context/turn behaviour.
4. **Observability tools** (Langfuse-style). Measure, don't accelerate.
5. **Model routers** (OpenRouter-style). Change provider, not agent efficiency.

## Differentiation the evidence could support

- A **single thin local tap** that (a) speaks OpenAI-compatible so it is universal,
  (b) injects provider headers so non-native agents work, and (c) does cache-friendly
  context + read caching. That combination is not obviously packaged today — **but
  proving "not already done" requires a deeper source review than this session**.
- The **only** durable moat would be measurable, correctness-safe speedups across
  agents — which this run did **not** establish.

## Adoption signals (to verify before investing)

Not collected here (would require GitHub API sweep + issue mining). Before building,
collect: stars/forks/contributors, open issues about latency/token cost, and whether
maintainers already ship the target optimisations. **Do not build on unverified
novelty.**

## Honest competitive verdict

The space is crowded with adjacent tools. A new entrant must show a **clear,
measured** edge (≥30% wall or ≥25% cost) that existing proxies/plugins don't already
give. On current evidence that edge is **not yet demonstrated**.
