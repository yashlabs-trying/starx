# Architecture — Hermes Agent (NousResearch/hermes-agent @ b9a2fbe)

## Execution status: **NOT INSTALLED / NOT BENCHMARKED**

### Blocker (verified)
- Repository size reported by GitHub API: **~1,678,502 KB ≈ 1.68 GB**.
- A shallow clone was attempted; the working tree did **not** materialise in-session
  (only a partial `.git` appeared). This is a bandwidth/time constraint on this host,
  not a code problem.
- There is no `pyproject.toml` or `requirements.txt` visible at the repo root in the
  partial checkout; install path unconfirmed.
- License: **NOASSERTION** (per GitHub metadata) — verify before redistribution.

### What would be required to run it
- Clone with high bandwidth / longer budget, or download a release artifact if one exists.
- Identify the Python install path (likely `uv`/`pip` once the tree is present).
- Provide OpenAI-compatible provider settings → point at local tap.

## Intended architecture (per brief — **not verified here**)
Marked `[Known, unverified]`:
- Conversation loop + model invocation pipeline.
- Tool execution/registration.
- Prompt assembly; **memory retrieval/persistence**; skill loading/selection.
- Auxiliary model calls; context compaction.
- Browser and terminal backends; MCP integration; delegation/subagents; retries.

## Why it matters to the research
Hermes is the agent most likely to exhibit **intelligence-feature overhead** (memory,
skills, auxiliary calls) vs more minimal agents. The key open question the brief poses
— *do memory/skills add measurable overhead, and is the quality worth it?* — is
**unanswered** here because it could not be installed. Any claim otherwise would be
fabrication.

## Integration surface (for when runnable)
- OpenAI-compatible base URL → local tap (expected).
- MCP + native tools.
- Auxiliary model calls would need their own telemetry (the tap already logs every call).

## Required follow-up
Install Hermes on a high-bandwidth Linux host (or WSL2), run the same two tasks, and
compare its **turn count and auxiliary-call count** against the flash/minimal agents —
that is the decisive measurement for the "intelligence overhead" question.
