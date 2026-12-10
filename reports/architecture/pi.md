# Architecture — Pi (@mariozechner/pi-coding-agent 0.73.1)  *source-integrity note*

## ⚠️ Source mismatch (must read)
The brief specifies **`earendil-works/pi`** (pinned SHA `954f668…`, MIT). The machine
has **`@mariozechner/pi-coding-agent` 0.73.1** installed, which is a **different
codebase/lineage**. Per the brief's source-integrity rule, we did **not** substitute
silently: we benchmarked **the installed package** and record that fact here and in
`research.lock.json`. The earendil SHA is reference-only until a matching checkout is
installed.

## Entry points  *[Verified from `--help`]*
- `pi [options] [@files…] [messages…]` (TUI)
- `pi -p` / `--print` — non-interactive single-shot (used for benchmarking)
- `--mode text|json|rpc`
- `--continue / --resume / --fork / --session` — persistence + branching
- `--export <file>` — session → HTML

## Provider layer  *[Verified]*
- Built-in providers incl. google (default), openai, anthropic, deepseek, groq,
  openrouter, **opencode** (OpenCode Zen/Go), and many more via env keys.
- `OPENCODE_API_KEY` documented as "OpenCode Zen/OpenCode Go API key".
- Custom providers via **extensions** (`pi.registerProvider`) — used here to point
  Pi at the local tap (`adapters/pi-tap/index.ts`), since Pi does **not** emit the
  Go `x-opencode-session` header natively (verified: direct Go call → HTTP 400).

## Tools  *[Verified from `--help`]*
`read`, `bash`, `edit`, `write` enabled by default; `grep`, `find`, `ls` off by
default (enabled explicitly in the benchmark via `--tools`). Bash maps to host shell.

## Extensions / skills / context  *[Verified]*
- `--extension/-e`, `pi install/remove/list`, `--no-extensions`
- `--skill`, `--no-skills`, `--prompt-template`, `--no-context-files` (AGENTS.md/CLAUDE.md)
- Context files auto-discovery (`AGENTS.md`, `CLAUDE.md`).

## Memory / persistence  *[Verified]*
Sessions stored under `~/.pi/agent/sessions/…` (JSONL); `~/.pi/agent/auth.json`.

## Runtime behaviour  *[Measured via tap]*
- 5–7 model calls/task; prompt tokens grew **3,005 → 5,326** within a session.
- 36 calls over 6 runs; 132,159 input / 11,379 output tokens; median task 33.4 s.
- **Fastest** observed runtime despite the proxy hop.

## Extension surface for an accelerator
- Custom provider extension (proven) — the cleanest hook.
- Event/session hooks via extensions.
- MCP via extension ecosystem.

## Takeaway
Pi demonstrates that a **light simplicity-first runtime can outperform heavier ones**
on the same model. It also shows third-party agents need a header-injecting
intermediary to use Go models.
