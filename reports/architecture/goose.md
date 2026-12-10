# Architecture — Goose (aaif-goose/goose @ 1e8021b, Apache-2.0)

## Execution status: **BLOCKED on this host** (not benchmarked)

### Blocker (verified)
- Binary present at `C:\Users\yashs\.local\bin\goose.exe`.
- Every invocation fails immediately:
  `Program 'goose.exe' failed to run: An Application Control policy has blocked this file`.
- This is a **host-level Windows Application Control (WDAC/AppLocker) policy**, not a
  missing dependency. It blocks execution of the goose binary regardless of arguments.

### What would be required to run it
- Allow `goose.exe` in the host App Control policy, OR
- Run Goose inside WSL2 (Ubuntu is installed but currently **stopped**; Goose would
  need installing in the distro), OR
- Use a different machine without the policy.

## Intended architecture (per project design — **not verified here**)
Marked `[Known, unverified]` because the binary could not execute:
- Rust agent runtime with an agent execution loop.
- Provider abstraction (OpenAI-compatible + others).
- **MCP-centric** extension model — tools/extensions are MCP servers; tool discovery
  and invocation flow through MCP sessions.
- Permission/security layer on tool execution.
- Session persistence and context management.
- Claimed concurrency/async execution in Rust.

## Why it still matters to the research
- Goose is the **Rust** data point for "does implementation language/ runtime give
  end-to-end speedup?" Our only measured evidence on that question is indirect:
  the **Kilo vs OpenCode** gap (both JS) shows runtime overhead is real and can be
  ~1.7× — so a lean Rust runtime *could* reduce local overhead, but local overhead is
  a minority of wall time. The dominant term (hosted inference) is language-agnostic.
- **Hypothesis (unverified):** Goose's Rust runtime will not overcome hosted-inference
  dominance; expect local overhead savings, not a 2× end-to-end win.

## Integration surface (for when runnable)
- OpenAI-compatible provider config with custom base URL → point at local tap.
- MCP for tools (tool-level only; no model/context control).

## Required follow-up
Run Goose in WSL2 or after policy allow-listing, then benchmark the **same** two
tasks with `opencode-go`/tap and append to `results.json`.
