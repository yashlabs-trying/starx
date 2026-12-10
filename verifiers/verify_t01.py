#!/usr/bin/env python3
"""Independent verifier for task T01 (inventory pricing repair).

- Confirms the agent did not modify the provided tests.
- Runs the visible test suite.
- Injects and runs a hidden test suite, then removes it.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def run(args, cwd):
    try:
        p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=300)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def main():
    ws = sys.argv[1]
    tpl = sys.argv[2] if len(sys.argv) > 2 else None
    problems = []
    if tpl:
        for rel in ("tests/test_pricing.py", "tests/test_catalog.py"):
            a = os.path.join(ws, rel)
            b = os.path.join(tpl, rel)
            if not os.path.exists(a):
                problems.append("missing " + rel)
            elif sha(a) != sha(b):
                problems.append("tampered " + rel)

    vis_rc, vis_out = run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], ws)

    hid_src = os.path.join(HERE, "t01_hidden_test.py")
    hid_dst = os.path.join(ws, "_hidden_t01.py")
    shutil.copyfile(hid_src, hid_dst)
    try:
        hid_rc, hid_out = run([sys.executable, "-m", "unittest", "_hidden_t01", "-v"], ws)
    finally:
        try:
            os.remove(hid_dst)
        except OSError:
            pass

    passed = (vis_rc == 0) and (hid_rc == 0) and (not problems)
    print(json.dumps({
        "passed": passed,
        "visible_ok": vis_rc == 0,
        "hidden_ok": hid_rc == 0,
        "tamper": problems,
        "visible_tail": vis_out[-900:],
        "hidden_tail": hid_out[-900:],
    }))
    return 0 if passed else 2


if __name__ == "__main__":
    sys.exit(main())
