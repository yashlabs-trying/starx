# 02 — Bottleneck Encyclopedia

Every entry below is grounded in observed traces or source/CLI evidence from this
run. Machine-readable form: `bottlenecks.json`. Severity reflects critical-path
impact on these tasks; **"controllable"** = reachable by an external system.

Legend: **Measured** (from traces), **Observed** (from agent stdout/stderr), **Hypothesis** (needs more data).

---

## B1 — Hosted inference latency dominates the critical path  *[Measured]*
- **Evidence:** provider-tap: median TTFT **2.54 s**, mean **2.89 s**; one reasoning call **10.05 s** with 718 reasoning tokens (`traces/raw/requests.jsonl`).
- **Impact:** largest single contributor to end-to-end time on every task.
- **Controllable externally:** No. TTFT and GPU execution are provider-side.
- **Mitigation that helps:** fewer turns, smaller context, fewer reasoning tokens — reduce *how much* you ask of the provider, not the provider itself.

## B2 — Multi-turn loop amplification  *[Measured]*
- **Evidence:** Pi issued **5–7 model calls per task** (36 calls over 6 runs). Each call re-sends accumulated context.
- **Impact:** each extra turn adds a full TTFT + generation cycle.
- **Controllable externally:** Partially — diagnostics/validation can be done locally to shorten loops (deterministic execution substitution).

## B3 — Context growth within a task  *[Measured]*
- **Evidence:** Pi prompt tokens grew **3,005 → 5,326** (~77%) within one session (`traces/raw/requests.jsonl`).
- **Impact:** larger input → longer prefill and higher cost per subsequent turn.
- **Controllable externally:** Yes (dedupe/compact tool results; see B5).

## B4 — Provider prompt cache under-utilisation  *[Measured]*
- **Evidence:** total cache-read **33,088** of **134,729** input tokens = **24.6%** hit fraction.
- **Impact:** ~75% of input tokens are re-billed and re-prefilled each turn.
- **Controllable externally:** Yes — stabilise the prompt prefix and order (tools, system, history) so the provider cache can match more bytes.

## B5 — Oversized / repeated tool output injected into context  *[Observed]*
- **Evidence:** OpenCode ran `Get-ChildItem -Recurse -File` returning every file incl. `__pycache__`; then read `README.md`, `pricing.py`, `catalog.py`, `__init__.py`, and **both test files**. Kilo did the same recursive listing on T02.
- **Impact:** injects directory noise and redundant content into the model context.
- **Controllable externally:** Yes — scoped, summary-first listings; content-addressed read cache.

## B6 — Shell / host mismatch (POSIX assumptions on PowerShell)  *[Observed]*
- **Evidence:** Kilo T02 ran `python --version; python3 --version`; `python3` is a Windows Store alias stub → *"Python was not found…"*. Agents emitted PowerShell cmdlets (`Get-ChildItem`) rather than POSIX tools.
- **Impact:** wasted turns and retries; path-quoting errors.
- **Controllable externally:** Yes — a shell shim / alias normalisation layer (`python3`, `ls`, `cat`, `grep`) mapped to host equivalents.

## B7 — Duplicate/redundant reads within a single turn set  *[Observed]*
- **Evidence:** after a recursive listing, OpenCode re-read files it had already enumerated; Kilo re-read `result.json` it had just produced.
- **Impact:** extra tool calls and tokens.
- **Controllable externally:** Yes — exact tool-result cache keyed by (path, mtime, size, hash).

## B8 — Runtime overhead and variance in the heavier fork  *[Measured]*
- **Evidence:** Kilo median **58.2 s** vs OpenCode **35.1 s** on identical model/tasks; Kilo range **44–107 s**.
- **Impact:** Kilo spends materially more wall time for the same correct result.
- **Controllable externally:** No (runtime internals); observable for comparison.

## B9 — No observed parallel independent tool execution  *[Observed/Hypothesis]*
- **Evidence:** reads executed sequentially in stdout for all agents; tasks small enough that parallelism opportunity is limited.
- **Impact:** on tasks with many independent reads/fetches this would serialise.
- **Controllable externally:** Yes, per-agent (hook-level), but not universally via MCP.

## B10 — Agent-startup / cold-path overhead  *[Observed]*
- **Evidence:** kilo `--help`/startup emitted heavy log banner; kilo t02 reached 107 s including tool retries.
- **Impact:** cold-start cost is real but secondary to inference here.
- **Controllable externally:** Partially (warm process reuse).

## B11 — `x-opencode-session` header requirement blocks third-party agents  *[Measured]*
- **Evidence:** Pi against `…/zen/v1` returned HTTP 400 `MissingSessionID`; succeeded only after the tap injected the header.
- **Impact:** an external integration *must* inject this header to use Go models from non-OpenCode agents.
- **Controllable externally:** Yes — the provider-tap pattern (proven here).

## Already-optimised (do not reinvent)
- **Prompt caching** exists (partial hits observed) — improve prefix stability rather than add caching.
- **Streaming** is used (TTFT observable) — do not replace.
- **Session persistence / resume** exists in OpenCode/Kilo/Pi.
- **MCP** is supported by all target agents — a real but limited integration surface (tool-level only).

## Severity ranking (this workload)
1. B1 hosted inference (uncontrollable) — dominant
2. B2 turn amplification — high, partly controllable
3. B4 cache under-use — high, controllable
4. B3/B5 context bloat — medium-high, controllable
5. B6 shell mismatch — medium, controllable
6. B7 duplicate reads — medium, controllable
7. B8 runtime variance — medium, not controllable
8. B9 parallelism — low on these tasks, high on read/fetch-heavy ones
