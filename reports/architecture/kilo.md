# Architecture — Kilo Code (Kilo-Org/kilocode @ ab82cc1, v7.8.40, MIT)

## Relationship to OpenCode  *[Verified]*
Kilo's CLI is a near-superset of OpenCode's. Verified from `kilo --help`:
same verbs (`run`, `attach`, `serve`, `mcp`, `plugin`, `session`, `export`, `stats`,
`db`, `github`, `pr`, `agent`, `models`) plus extras (`cloud`, `roll-call`, `profile`,
`auto`, `remote`, `daemon`, `config`, `worktree`). Same option surface
(`--pure`, `-m provider/model`, `--auto`, `--agent`, `--prompt`, …).
Startup log even tags `process_role=main … opencode`.

**Implication:** one OpenCode-family adapter can plausibly serve both, but their
*performance* diverges sharply (see below) and must be tested separately.

## Entry points  *[Verified]*
`kilo run` (headless, used), `kilo`, `kilo serve/attach`, `kilo acp`, `kilo mcp`,
`kilo plugin`, `kilo agent`, `kilo session`, `kilo cloud`, `kilo daemon`.

## Provider layer  *[Verified]*
- Uses the same `opencode-go` provider (benchmarked with
  `-m opencode-go/deepseek-v4-pro`, succeeded).
- Reads the same models catalog (models.json entries shared with OpenCode).

## Runtime / loop  *[Known/observed]*
OpenCode-derived; additional Kilo orchestration layers are visible in the CLI
surface (`cloud`, `daemon`, `remote`, `auto` routers). In T02, Kilo:
read README → recursive `Get-ChildItem` → read 3 data files → `python --version;
python3 --version` (python3 stub failed) → wrote `reconcile.py` → **edited its own
file to fix a dedupe-order bug it introduced** → ran it → re-read `result.json`.

## Tools  *[Verified]*
Same built-in tool set as OpenCode, executed sequentially, host shell = PowerShell.

## Performance  *[Measured]*
- T01 median 51.0 s (44.0–55.7); T02 median 83.6 s (60.6–**107.2**).
- Per-agent median 58.2 s — **~1.7× slower than OpenCode (35.1 s)** on identical
  model and tasks, with much higher variance.
- Self-introduced bug + fix (extra edit turn) in T02 partly explains one slow run;
  the systemic gap remains across runs.

## Extension surfaces
Same as OpenCode: config provider block → local tap; plugin hooks; MCP (tool-only).

## Notable finding
Kilo is the clearest example of **runtime overhead** mattering independently of the
model — a strong argument that "accelerate the agent runtime" is a real axis, even
if the biggest single term is still hosted inference.
