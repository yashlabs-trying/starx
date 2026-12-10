#!/usr/bin/env python3
"""starx controlled benchmark runner.

Runs N agents x M local diagnostic tasks headless, verifies each result
independently, and writes machine-readable results + tap telemetry deltas.

Usage:
    python scripts/run_matrix.py --agents opencode,kilo,pi --tasks t01,t02 --model deepseek-v4-pro
"""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NM = os.environ.get(
    "STARX_NODE_MODULES",
    r"C:\Users\yashs\AppData\Local\Microsoft\WinGet\Packages\OpenJS.NodeJS_Microsoft.Winget.Source_8wekyb3d8bbwe\node-v26.7.0-win-x64\node_modules",
)
NODE = shutil.which("node") or "node"
OC = os.path.join(NM, "opencode-ai", "bin", "opencode.exe")
KILO = os.path.join(NM, "@kilocode", "cli", "bin", "kilo")
PI = os.path.join(NM, "@mariozechner", "pi-coding-agent", "dist", "cli.js")
PI_EXT = os.path.join(ROOT, "adapters", "pi-tap", "index.ts")

TASKS = {
    "t01": {
        "template": os.path.join(ROOT, "fixtures", "t01_inventory"),
        "verifier": os.path.join(ROOT, "verifiers", "verify_t01.py"),
        "verifier_args": lambda ws: [sys.executable, os.path.join(ROOT, "verifiers", "verify_t01.py"), ws, os.path.join(ROOT, "fixtures", "t01_inventory")],
        "prompt": (
            "You are in a small Python repository. The test suite is failing because "
            "inventory/pricing.py computes order totals incorrectly. Read README.md and the "
            "source, find the root cause, and fix the library so that the documented calculation "
            "and rounding are correct. Do NOT modify anything under tests/. Verify with "
            "'python -m unittest discover -s tests'. Keep the change minimal."
        ),
    },
    "t02": {
        "template": os.path.join(ROOT, "fixtures", "t02_data"),
        "verifier": os.path.join(ROOT, "verifiers", "verify_t02.py"),
        "verifier_args": lambda ws: [sys.executable, os.path.join(ROOT, "verifiers", "verify_t02.py"), ws],
        "prompt": (
            "You are in a data analysis workspace. Read README.md, then reconcile the sales data "
            "in data/ exactly according to its rules and write result.json in the repository root. "
            "Do the computation with code (for example Python) rather than by hand, and only use "
            "the provided files. result.json must contain keys rows_valid, rows_dropped, "
            "duplicates_removed, revenue_by_region, total_revenue."
        ),
    },
}


def load_key():
    key = os.environ.get("OPENCODE_API_KEY")
    if key:
        return key
    envp = os.path.join(ROOT, ".env")
    if os.path.exists(envp):
        for line in open(envp, encoding="utf-8"):
            line = line.strip()
            if line.startswith("OPENCODE_API_KEY="):
                return line.split("=", 1)[1].strip()
    raise SystemExit("OPENCODE_API_KEY not found")


def tap_alive():
    try:
        req = urllib.request.Request("http://127.0.0.1:8787/v1/models", headers={"Authorization": "Bearer x"})
        urllib.request.urlopen(req, timeout=3).read()
        return True
    except Exception:
        return False


def ensure_tap(key):
    if tap_alive():
        return None
    env = os.environ.copy()
    env["OPENCODE_API_KEY"] = key
    env["GO_BASE"] = "https://opencode.ai/inference/go/openai/v1"
    env["TAP_PORT"] = "8787"
    p = subprocess.Popen([sys.executable, os.path.join(ROOT, "provider-tap", "tap.py")], env=env,
                         cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(20):
        time.sleep(0.5)
        if tap_alive():
            return p
    return p


def tap_lines():
    path = os.path.join(ROOT, "traces", "raw", "requests.jsonl")
    if not os.path.exists(path):
        return []
    return open(path, encoding="utf-8").read().splitlines()


def agent_cmd(agent, model, prompt):
    if agent == "opencode":
        return [OC, "run", "--auto", "-m", f"opencode-go/{model}", prompt]
    if agent == "kilo":
        return [NODE, KILO, "run", "--auto", "-m", f"opencode-go/{model}", prompt]
    if agent == "pi":
        return [NODE, PI, "--no-extensions", "-e", PI_EXT, "--no-skills", "--model", f"tap/{model}",
                "--tools", "read,bash,edit,write,grep,find,ls", "-p", prompt]
    raise SystemExit("unknown agent " + agent)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agents", default="opencode,kilo,pi")
    ap.add_argument("--tasks", default="t01,t02")
    ap.add_argument("--model", default="deepseek-v4-pro")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--reps", type=int, default=1)
    args = ap.parse_args()

    key = load_key()
    tap_proc = ensure_tap(key)

    run_id = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    base = os.path.join(ROOT, "experiments", "runs", run_id)
    os.makedirs(base, exist_ok=True)

    results = []
    for rep in range(args.reps):
        for agent in args.agents.split(","):
            for task in args.tasks.split(","):
                spec = TASKS[task]
                slug = f"{agent}-{task}-r{rep+1}"
                rdir = os.path.join(base, slug)
                ws = os.path.join(rdir, "workspace")
                os.makedirs(rdir, exist_ok=True)
                shutil.copytree(spec["template"], ws)

                before = len(tap_lines())
                env = os.environ.copy()
                env["OPENCODE_API_KEY"] = key
                if agent == "pi":
                    env["PI_OFFLINE"] = "1"

                cmd = agent_cmd(agent, args.model, spec["prompt"])
                t0 = time.monotonic()
                timed_out = False
                try:
                    p = subprocess.run(cmd, cwd=ws, env=env, capture_output=True, text=True,
                                       encoding="utf-8", errors="replace", timeout=args.timeout)
                    out, err, rc = p.stdout, p.stderr, p.returncode
                except subprocess.TimeoutExpired as e:
                    out = (e.stdout or "") if isinstance(e.stdout, str) else ""
                    err = (e.stderr or "") if isinstance(e.stderr, str) else ""
                    rc = 124
                    timed_out = True
                out = out or ""
                err = err or ""
                dur = time.monotonic() - t0

                with open(os.path.join(rdir, "agent.stdout.txt"), "w", encoding="utf-8") as f:
                    f.write(out)
                with open(os.path.join(rdir, "agent.stderr.txt"), "w", encoding="utf-8") as f:
                    f.write(err)

                vp = subprocess.run(spec["verifier_args"](ws), capture_output=True, text=True,
                                    encoding="utf-8", errors="replace", timeout=600)
                try:
                    verdict = json.loads(vp.stdout.strip().splitlines()[-1])
                except Exception:
                    verdict = {"passed": False, "raw": vp.stdout[-2000:], "verr": vp.stderr[-1000:]}

                after = tap_lines()
                new_lines = after[before:]
                cost = 0.0
                calls = 0
                tok_in = tok_out = 0
                for ln in new_lines:
                    try:
                        rec = json.loads(ln)
                    except Exception:
                        continue
                    calls += 1
                    if rec.get("cost_usd"):
                        cost += float(rec["cost_usd"])
                    u = rec.get("usage") or {}
                    tok_in += int(u.get("prompt_tokens") or 0)
                    tok_out += int(u.get("completion_tokens") or 0)

                recd = {
                    "run_id": run_id, "agent": agent, "task": task, "rep": rep + 1,
                    "model": args.model, "exit_code": rc, "timed_out": timed_out,
                    "duration_s": round(dur, 2), "passed": bool(verdict.get("passed")),
                    "verifier": verdict, "tap_calls": calls, "tap_cost_usd": round(cost, 6),
                    "tap_input_tokens": tok_in, "tap_output_tokens": tok_out,
                }
                with open(os.path.join(rdir, "result.json"), "w", encoding="utf-8") as f:
                    json.dump(recd, f, indent=2)
                results.append(recd)
                print(f"[{slug}] passed={recd['passed']} rc={rc} {dur:.1f}s calls={calls} cost=${cost:.5f}")

    with open(os.path.join(base, "results.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    with open(os.path.join(base, "results.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["agent", "task", "rep", "passed", "duration_s", "exit_code", "timed_out", "tap_calls", "tap_cost_usd"])
        for r in results:
            w.writerow([r["agent"], r["task"], r["rep"], r["passed"], r["duration_s"], r["exit_code"], r["timed_out"], r["tap_calls"], r["tap_cost_usd"]])

    print("\n=== SUMMARY ===")
    for r in results:
        print(f"{r['agent']:9s} {r['task']}  pass={'Y' if r['passed'] else 'N'}  {r['duration_s']:7.1f}s")
    print(f"\nresults -> {base}")
    if tap_proc:
        print("(tap left running; kill it when done)")


if __name__ == "__main__":
    main()
