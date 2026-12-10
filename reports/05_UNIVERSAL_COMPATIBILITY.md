# 05 — Universal Compatibility Matrix

Machine-readable: `compatibility.json`. This matrix is restricted to what was
**actually verified** on this host; unknown cells are marked `?` rather than guessed.

## Agent execution status

| Agent | Installed | Runs on host | Gateway (Go) access | Benchmarked |
|---|---|---|---|---|
| OpenCode 1.19.0 | ✅ | ✅ | ✅ native (`opencode-go/*`) | ✅ |
| Kilo 7.8.40 | ✅ | ✅ | ✅ native (`opencode-go/*`) | ✅ |
| Pi 0.73.1 (`@mariozechner/pi-coding-agent`) | ✅ | ✅ | ⚠️ only via header-injecting tap | ✅ |
| Goose | ✅ (`goose.exe`) | ❌ blocked by Windows Application Control | ❌ | ❌ |
| Hermes | ❌ (repo 1.68 GB, not installed) | ❌ | ❌ | ❌ |

## Optimisation / capability matrix (verified subset)

| Capability | OpenCode | Kilo | Pi | Goose | Hermes |
|---|---|---|---|---|---|
| Native prompt cache in use | ✅ partial (provider-side) | ✅ partial | ✅ partial (via tap) | ? | ? |
| Sends `x-opencode-session` (Go) | ✅ | ✅ | ❌ (needs tap) | ? | ? |
| Headless run mode | ✅ `opencode run` | ✅ `kilo run` | ✅ `pi -p` | ? | ? |
| Custom provider / base URL | ✅ config provider | ✅ (fork of opencode) | ✅ extension `registerProvider` | ? | ? |
| Plugin / hook surface | ✅ plugins | ✅ plugins | ✅ extensions | ? | ? |
| MCP support | ✅ `opencode mcp` | ✅ `kilo mcp` | ✅ (extensions/MCP) | ? | ? |
| Session persistence | ✅ | ✅ | ✅ | ? | ? |
| Parallel tool calls (observed) | ❌ sequential | ❌ sequential | ❌ sequential | ? | ? |
| Shell = PowerShell on Windows | ✅ (observed) | ✅ (observed) | ✅ | ? | ? |
| Exact tool-result cache | ❌ | ❌ | ❌ | ? | ? |

## Shared integration surfaces

1. **OpenAI-compatible `/v1/chat/completions`** — the one surface that every agent
   can be pointed at (OpenCode/Kilo natively; Pi via extension; Goose/Hermes via
   their OpenAI-compatible provider config). **Best universal lever = a local
   provider-tap**, proven with Pi.
2. **MCP** — tool-level only. Cannot observe or control model calls, context
   assembly, prompt caching, scheduling, or turn boundaries. Useful for adding
   tools, not for accelerating inference.
3. **Native plugin/extension hooks** — deepest control but **per-agent**, so a
   universal product would need N adapters (OpenCode, Kilo, Pi, Goose, Hermes).

## Kilo ↔ OpenCode adapter reuse

Kilo's CLI is a near-superset of OpenCode's (same `run/attach/mcp/plugin/session`
verbs, same option surface, same `opencode-go` provider). **A single OpenCode-family
adapter plausibly covers both** — but their *performance* differs sharply (Kilo ~1.7×
slower), so correctness of a shared adapter must be tested separately per runtime.

## Coverage classification of the top opportunities

- **Universal (all 5):** none demonstrated end-to-end (2 agents unrunnable here).
- **Broad (≥4):** OpenAI-compatible base-URL interception (OpenCode, Kilo, Pi proven; Goose/Hermes config-supported by design).
- **Common (≥3):** context/cache optimisation, duplicate-read caching, shell adaptation.
- **Agent-specific:** Kilo runtime overhead; Pi extension-only provider hook; OpenCode native provider.

## What MCP cannot do (explicit)

- Cannot see or alter model requests or prompt-cache behaviour.
- Cannot reduce turn count or reasoning tokens.
- Cannot parallelise the agent's own tool scheduler.
- Cannot improve TTFT.
It can only add/observe tools — insufficient for a performance product.
