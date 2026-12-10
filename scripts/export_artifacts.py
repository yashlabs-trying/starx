#!/usr/bin/env python3
"""Emit root-level machine-readable artifacts from runs + tap telemetry."""
import csv
import glob
import json
import os
import statistics
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = "deepseek-v4-pro"
GATEWAY = "https://opencode.ai/inference/go/openai/v1"


def now():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()


def load_runs():
    rows = []
    for p in glob.glob(os.path.join(ROOT, "experiments", "runs", "*", "results.json")):
        try:
            rows.extend(json.load(open(p, encoding="utf-8")))
        except Exception:
            pass
    return rows


def tap_records():
    p = os.path.join(ROOT, "traces", "raw", "requests.jsonl")
    out = []
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def main():
    runs = load_runs()
    # de-dup identical pilot repeats by (run_id, agent, task, rep)
    seen = set()
    uniq = []
    for r in runs:
        k = (r.get("run_id"), r["agent"], r["task"], r.get("rep"))
        if k in seen:
            continue
        seen.add(k)
        uniq.append(r)

    json.dump({"generated": now(), "model": MODEL, "gateway": GATEWAY,
               "n_runs": len(uniq), "runs": uniq},
              open(os.path.join(ROOT, "results.json"), "w", encoding="utf-8"), indent=2)

    with open(os.path.join(ROOT, "results.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["run_id", "agent", "task", "rep", "model", "passed", "duration_s",
                    "exit_code", "timed_out", "tap_calls", "tap_input_tokens", "tap_output_tokens"])
        for r in uniq:
            w.writerow([r.get("run_id"), r["agent"], r["task"], r.get("rep"), r.get("model"),
                        r["passed"], r["duration_s"], r.get("exit_code"), r.get("timed_out"),
                        r.get("tap_calls", 0), r.get("tap_input_tokens", 0), r.get("tap_output_tokens", 0)])

    tap = tap_records()
    ok = [t for t in tap if t.get("status") == 200]
    in_tok = sum((t.get("usage") or {}).get("prompt_tokens") or 0 for t in ok)
    out_tok = sum((t.get("usage") or {}).get("completion_tokens") or 0 for t in ok)
    reason = sum(((t.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens") or 0 for t in ok)
    cache = sum(((t.get("usage") or {}).get("opencode") or {}).get("tokens", {}).get("cache_read") or 0 for t in ok)
    list_cost = sum(((t.get("usage") or {}).get("opencode") or {}).get("list_cost") or 0 for t in ok)
    ttfts = [t["ttft_ms"] for t in ok if t.get("ttft_ms")]

    spend = {
        "generated": now(),
        "billing_mode": "OpenCode Go subscription (flat allowance)",
        "marginal_charge_usd": 0.0,
        "note": "Model access is a flat OpenCode Go subscription; list-cost shown is the metered equivalent, not an amount charged per run.",
        "requests_observed": len(ok),
        "total_input_tokens": in_tok,
        "total_output_tokens": out_tok,
        "total_reasoning_tokens": reason,
        "total_cache_read_tokens": cache,
        "cache_hit_fraction_of_input": round(cache / in_tok, 4) if in_tok else None,
        "avg_ttft_ms": round(statistics.mean(ttfts), 1) if ttfts else None,
        "median_ttft_ms": round(statistics.median(ttfts), 1) if ttfts else None,
        "list_cost_equivalent_usd": round(list_cost, 6),
        "caps": {"MAX_TOTAL_SPEND_USD": 5, "MAX_RUN_SPEND_USD": 1},
    }
    json.dump(spend, open(os.path.join(ROOT, "spend-ledger.json"), "w", encoding="utf-8"), indent=2)

    lock = {
        "schema": "baton.research.lock.v1",
        "generated": now(),
        "host": {"os": "Windows 11 Home Single Language", "cpu": "11th Gen Intel i5-1155G7",
                 "ram_gb": 15.7, "shell": "PowerShell 5.1", "wsl": "Ubuntu (installed, stopped)"},
        "model_gateway": {"base_url": GATEWAY, "provider_id": "opencode-go",
                          "requires_header": "x-opencode-session", "primary_model": MODEL,
                          "key_source": ".env (gitignored)"},
        "agents": [
            {"id": "opencode", "repo": "anomalyco/opencode", "default_branch": "dev",
             "pinned_sha": "da5e8f154c3dd382ac84016bd6efefdeb9ca3f47", "license": "MIT",
             "installed_version": "1.19.0", "install_method": "winget/npm global (opencode-ai)",
             "benchmarked": True, "gateway_path": "native opencode-go provider"},
            {"id": "kilo", "repo": "Kilo-Org/kilocode", "default_branch": "main",
             "pinned_sha": "ab82cc1e44dedcca6280cf30f57e539e9ffa266b", "license": "MIT",
             "installed_version": "7.8.40", "install_method": "npm global (@kilocode/cli)",
             "benchmarked": True, "gateway_path": "native opencode-go provider (opencode fork)"},
            {"id": "pi", "repo": "earendil-works/pi", "default_branch": "main",
             "pinned_sha": "954f668ed9ba90b875d667bf08e1a04029237d2f", "license": "MIT",
             "installed_package": "@mariozechner/pi-coding-agent", "installed_version": "0.73.1",
             "install_method": "npm global", "benchmarked": True,
             "gateway_path": "custom provider extension -> local provider-tap",
             "note": "Installed package is @mariozechner/pi-coding-agent 0.73.1, which is NOT the brief's earendil-works/pi. Benchmarked the installed package. earendil-works/pi SHA recorded for reference only."},
            {"id": "hermes", "repo": "NousResearch/hermes-agent", "default_branch": "main",
             "pinned_sha": "b9a2fbea71ba5c75f98137e6a733c3f0f9a119dd", "license": "NOASSERTION",
             "installed_version": None, "install_method": "not installed",
             "benchmarked": False,
             "blocker": "Repository is ~1.68 GB; shallow clone did not complete the working tree in-session."},
            {"id": "goose", "repo": "aaif-goose/goose", "default_branch": "main",
             "pinned_sha": "1e8021b9d08d997240476e260dbf1ffa71e63626", "license": "Apache-2.0",
             "installed_version": "present (~/.local/bin/goose.exe)", "install_method": "pre-installed binary",
             "benchmarked": False,
             "blocker": "Host Windows Application Control policy blocks execution of goose.exe (verified)."}
        ],
    }
    json.dump(lock, open(os.path.join(ROOT, "research.lock.json"), "w", encoding="utf-8"), indent=2)

    manifest = {
        "generated": now(),
        "experiment": "starx local diagnostic matrix",
        "agents_benchmarked": sorted({r["agent"] for r in uniq}),
        "agents_blocked": ["goose", "hermes"],
        "tasks": ["t01_repo_bugfix", "t02_data_reconcile"],
        "matrix": f"{len(uniq)} runs",
        "model": MODEL, "gateway": GATEWAY,
        "instrumentation": ["provider-tap (model-level)", "process wall clock", "independent verifiers", "test-tamper hashing"],
        "verifiers": {"t01": "verifiers/verify_t01.py", "t02": "verifiers/verify_t02.py"},
        "run_root": "experiments/runs/",
        "env": {"node": "26.7.0", "python": "3.13", "go": "present", "gh": "authenticated"},
        "limitations": [
            "Only 3 of 5 agents executed (goose blocked by host policy; hermes repo too large to install in-session).",
            "Tasks are intentionally small/local diagnostics, not the full 5 hard workloads.",
            "opencode/kilo ran native opencode-go (no per-request tap telemetry); pi ran through the tap (full telemetry).",
            "Go is a flat subscription; list_cost is a metered equivalent, not a per-run charge.",
            "n=3-4 per cell; insufficient for p95 or definitive claims.",
        ],
    }
    json.dump(manifest, open(os.path.join(ROOT, "experiment-manifest.json"), "w", encoding="utf-8"), indent=2)
    print("wrote results.json, results.csv, spend-ledger.json, research.lock.json, experiment-manifest.json")
    print(f"runs={len(uniq)} tap_ok={len(ok)} list_cost=${list_cost:.4f} cache_hit={spend['cache_hit_fraction_of_input']}")


if __name__ == "__main__":
    main()
