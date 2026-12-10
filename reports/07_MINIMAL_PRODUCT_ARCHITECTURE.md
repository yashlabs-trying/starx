# 07 — Minimal Product Architecture (evidence-constrained)

This is deliberately *not* a product proposal built on optimism. It is the
smallest architecture that the evidence could justify — and only conditionally.

## What the evidence supports

- A **thin local provider-tap** (OpenAI-compatible proxy) is cheap, works, and is
  the single universal surface (proven with Pi; OpenCode/Kilo are native).
- Real, controllable waste exists but is **secondary** to hosted inference:
  duplicate reads/listings, context growth, ~24.6% cache hit, shell mismatch.
- The only lever that materially moves wall time is **reducing model turns /
  context**, not local micro-optimisation.

## Recommended shape (if pursued)

```
agent process  ──HTTP──▶  starx tap (localhost)
                            ├─ inject provider headers (Go session)
                            ├─ stabilise prompt prefix  (cache-friendly)
                            ├─ exact read-result cache  (path+hash keyed)
                            ├─ shell alias normaliser
                            └─ emit uniform telemetry (JSONL)
                                    │
                                    ▼
                          provider gateway (unchanged)
```

- **One process, one dependency (Python stdlib).** No gateway, no daemon mesh.
- **Per-agent adapter is tiny**: Pi = ~30-line extension; OpenCode/Kilo = config
  provider; Goose/Hermes = OpenAI-compatible base URL.
- **Fails safe:** if the tap is down, agents fall back to their native provider
  directly (proven: OpenCode/Kilo don't need it at all).

## Data flow / behaviour

1. Agent sends `/v1/chat/completions` to localhost.
2. Tap injects required headers, optionally reorders/ dedupes the prompt prefix.
3. Tap serves cached read-tool results where safe (read-only, hash-validated).
4. Tap forwards upstream; streams back; logs tokens/TTFT/cost.

## Explicitly excluded

- ❌ New agent runtime / framework
- ❌ Generic routing gateway
- ❌ Observability dashboard
- ❌ Mandatory extra LLM calls to "optimise"
- ❌ Disabling any permission/approval mechanism
- ❌ Forking five agents

## Installation UX (proposed, not built)

```
starx install pi        # writes extension + config
starx install opencode  # writes provider block
starx install kilo      # writes provider block
starx uninstall <agent> # removes config; agent keeps working natively
```

## Maintenance / risk

| Concern | Assessment |
|---|---|
| Overhead | low (Pi stayed fastest with tap enabled) |
| Version drift | per-agent adapters must track CLI/config changes |
| Correctness risk | caching/summarising context can change answers — must be lossless or gated |
| Security | must never log prompts/keys; tenant-isolate any cache |
| Value vs effort | **weak on current evidence** — see verdict |

## Bottom line

The smallest defensible artifact is a **~300-line local proxy + 3 tiny adapters**
that does cache-friendly context + read caching + shell normalisation. It is
buildable and low-risk, but the measured upside on realistic local tasks is below
the Strong-GO bar. Build it only after a targeted follow-up shows ≥30% wall or
≥25% token-cost improvement on the full 5-workload set.
