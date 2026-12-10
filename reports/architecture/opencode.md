# Architecture — OpenCode (anomalyco/opencode @ da5e8f1, v1.19.0, MIT)

## Confidence legend
**Verified** = observed in this session (CLI/source/help/runtime). **Known** = widely
documented architecture, not re-verified line-by-line here. **Hypothesis** = inferred.

## Entry points  *[Verified]*
- `opencode [project]` — TUI (default)
- `opencode run [message..]` — headless single-shot (used for benchmarking)
- `opencode serve` / `opencode attach <url>` — headless server + client
- `opencode acp` — Agent Client Protocol server
- `opencode mcp | plugin | agent | models | providers | session | export | stats | db | debug`

## Runtime / loop  *[Known]*
Bun-compiled TypeScript agent. Session loop: build context → call model (stream) →
parse tool calls → execute tools with permission checks → append results → repeat
until terminal. Session state persisted (SQLite; `opencode.db` under
`~/.local/share/opencode`). **Verified** indirectly: `~/.local/share/opencode/opencode.db`
exists; CLI exposes `session`, `export`, `stats`.

## Provider layer  *[Verified]*
- Providers resolved from a models catalog (`~/.cache/opencode/models.json`), which
  defines `api` base URLs. Verified entries:
  - `opencode` → `https://opencode.ai/inference/openai/v1` (balance)
  - `opencode-go` → `https://opencode.ai/inference/go/openai/v1` (subscription)
- `opencode-go` requires request header `x-opencode-session` (verified: missing →
  HTTP 400 `MissingSessionID`; with header → 200 + usage/cost).
- `opencode models` enumerated 546 models incl. `opencode-go/*` and `opencode/*`.

## Tools  *[Verified/observed]*
Built-in read/write/edit/bash/grep/glob/list etc. In T01, OpenCode executed
`Get-ChildItem -Recurse -File` and per-file reads, then `python -m unittest` — i.e.
bash tool maps to host shell (PowerShell on Windows). Tools executed **sequentially**.

## Plugins / hooks  *[Verified CLI]*
`opencode plugin <module>` installs plugins; `--pure` disables external plugins.

## MCP  *[Verified CLI]*
`opencode mcp` manages MCP servers; tool-level integration only.

## Compaction / context  *[Known/Hypothesis]*
Automatic compaction exists in OpenCode. Context growth not directly measured for
OpenCode here (ran native, no tap). Pi's growth (3.0k→5.3k) is the measured analogue.

## Extension surfaces for an accelerator
1. **Custom provider block** in `opencode.json` → point at local tap (base URL/key).
2. **Plugin hooks** (deep, per-agent).
3. MCP (tool-level only).

## Performance notes
Median 35.1 s (28.1–59.0 s), fastest of the two OpenCode-family runtimes, and
noticeably faster/steadier than Kilo on identical tasks/model.
