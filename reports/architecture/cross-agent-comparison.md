# Cross-Agent Comparison

## Summary table (measured, this host)

| Agent | Language/Runtime | Version | Benchmarked | Median wall | Range | Model calls/task | Correctness |
|---|---|---|---|---|---|---|---|
| Pi | TypeScript/Node | 0.73.1 (mariozechner) | ✅ | **33.4 s** | 24.3–42.0 | 5–7 | 6/6 |
| OpenCode | TS/Bun | 1.19.0 | ✅ | 35.1 s | 28.1–59.0 | (native) | 7/7 |
| Kilo | TS/Bun (OpenCode fork) | 7.8.40 | ✅ | **58.2 s** | 44.0–107.2 | (native) | 6/6 |
| Goose | Rust | (blocked) | ❌ | — | — | — | — |
| Hermes | Python | (not installed) | ❌ | — | — | — | — |

## Findings

1. **Runtime matters, independently of the model.** Kilo is an OpenCode fork on the
   same model yet ~1.7× slower. So a leaner runtime gives a real, if bounded, win.
2. **But hosted inference still dominates.** Even the fastest agent spends most wall
   time waiting on the model (TTFT median 2.54 s × multiple turns). No runtime
   optimisation removes that.
3. **Pi is the efficiency winner** on these tasks — minimal runtime + short loops.
4. **All executed agents are equally correct** on these tasks (19/19); differences are
   speed/overhead, not capability.
5. **Shell/host friction is shared** — every executor assumed some POSIX behaviour and
   hit PowerShell reality; Kilo hit the `python3` stub explicitly.

## Shared architectural pattern
All OpenAI-compatible agents can be redirected to a **local proxy** (proven with Pi;
native for OpenCode/Kilo). That proxy is the only truly universal control surface —
but its power is limited to headers, cache-friendly context, and local read caching,
not to inference speed.

## What differs enough to need separate adapters
- Provider registration: OpenCode/Kilo = config block; Pi = extension; Goose/Hermes = OpenAI-compatible env/config.
- Hook surfaces and session storage all differ.
- ⇒ A universal product needs **N thin adapters**, not one hook.

## Unverified cells
Goose (Rust) and Hermes (Python, memory/skills) were not executable here. Any claim
about their speed or overhead remains a hypothesis until installed and benchmarked
with the same harness.
