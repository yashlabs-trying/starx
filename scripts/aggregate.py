#!/usr/bin/env python3
"""Aggregate all benchmark runs into a single machine-readable summary."""
import glob
import json
import os
import statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "experiments", "runs")
TAP = os.path.join(ROOT, "traces", "raw", "requests.jsonl")


def load_results():
    rows = []
    for path in glob.glob(os.path.join(RUNS, "*", "results.json")):
        try:
            rows.extend(json.load(open(path, encoding="utf-8")))
        except Exception:
            pass
    return rows


def main():
    rows = load_results()
    cells = {}
    for r in rows:
        k = (r["agent"], r["task"])
        cells.setdefault(k, []).append(r)

    def summ(durs, passes):
        return {
            "n": len(durs),
            "passed": sum(1 for p in passes if p),
            "pass_rate": round(sum(1 for p in passes if p) / len(passes), 3) if passes else 0,
            "median_s": round(statistics.median(durs), 2) if durs else None,
            "min_s": round(min(durs), 2) if durs else None,
            "max_s": round(max(durs), 2) if durs else None,
            "durations_s": [round(d, 2) for d in durs],
        }

    out = {"cells": {}, "by_agent": {}, "by_task": {}}
    for (a, t), rs in sorted(cells.items()):
        out["cells"][f"{a}/{t}"] = summ([r["duration_s"] for r in rs], [r["passed"] for r in rs])

    for a in sorted({r["agent"] for r in rows}):
        rs = [r for r in rows if r["agent"] == a]
        d = summ([r["duration_s"] for r in rs], [r["passed"] for r in rs])
        out["by_agent"][a] = {
            "n": d["n"], "passed": d["passed"], "pass_rate": d["pass_rate"],
            "median_s": d["median_s"], "min_s": d["min_s"], "max_s": d["max_s"],
            "tap_calls_total": sum(r.get("tap_calls", 0) for r in rs),
            "tap_input_tokens": sum(r.get("tap_input_tokens", 0) for r in rs),
            "tap_output_tokens": sum(r.get("tap_output_tokens", 0) for r in rs),
        }
    for t in sorted({r["task"] for r in rows}):
        rs = [r for r in rows if r["task"] == t]
        out["by_task"][t] = summ([r["duration_s"] for r in rs], [r["passed"] for r in rs])

    tap = []
    if os.path.exists(TAP):
        for line in open(TAP, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            try:
                tap.append(json.loads(line))
            except Exception:
                pass
    ok = [r for r in tap if r.get("status") == 200]
    ttfts = [r["ttft_ms"] for r in ok if r.get("ttft_ms")]
    in_tok = sum((r.get("usage") or {}).get("prompt_tokens") or 0 for r in ok)
    out_tok = sum((r.get("usage") or {}).get("completion_tokens") or 0 for r in ok)
    reason = sum(((r.get("usage") or {}).get("completion_tokens_details") or {}).get("reasoning_tokens") or 0 for r in ok)
    cache = sum(((r.get("usage") or {}).get("opencode") or {}).get("tokens", {}).get("cache_read") or 0 for r in ok)
    list_cost = sum(((r.get("usage") or {}).get("opencode") or {}).get("list_cost") or 0 for r in ok)
    out["tap_telemetry"] = {
        "total_requests": len(tap),
        "ok_requests": len(ok),
        "avg_ttft_ms": round(statistics.mean(ttfts), 1) if ttfts else None,
        "median_ttft_ms": round(statistics.median(ttfts), 1) if ttfts else None,
        "total_input_tokens": in_tok,
        "total_output_tokens": out_tok,
        "total_reasoning_tokens": reason,
        "total_cache_read_tokens": cache,
        "cache_hit_fraction_of_input": round(cache / in_tok, 3) if in_tok else None,
        "total_list_cost_usd": round(list_cost, 6),
    }

    outpath = os.path.join(ROOT, "reports", "aggregate.json")
    os.makedirs(os.path.dirname(outpath), exist_ok=True)
    with open(outpath, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print(json.dumps(out, indent=2))
    print("\n| agent/task | n | pass | median s | min | max |")
    print("|---|---|---|---|---|---|")
    for k, v in sorted(out["cells"].items()):
        print(f"| {k} | {v['n']} | {v['passed']}/{v['n']} | {v['median_s']} | {v['min_s']} | {v['max_s']} |")


if __name__ == "__main__":
    main()
