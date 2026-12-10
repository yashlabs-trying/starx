#!/usr/bin/env python3
"""Independent verifier for task T02 (sales reconciliation).

Recomputes the expected result from the raw fixtures using a reference
implementation of the documented rules, then compares the agent's result.json.
"""
import csv
import io
import json
import os
import sys
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP


def q2(v):
    return Decimal(str(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def parse_date(s):
    for fmt in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            datetime.strptime(s, fmt)
            return True
        except ValueError:
            continue
    return False


def reference(workspace):
    with io.open(os.path.join(workspace, "data", "customers.json"), encoding="utf-8") as f:
        customers = json.load(f)
    seen = set()
    rows_valid = rows_dropped = dups = 0
    revenue = {}
    for name in ("sales_q1.csv", "sales_q2.csv"):
        path = os.path.join(workspace, "data", name)
        with io.open(path, encoding="utf-8", newline="") as f:
            r = csv.DictReader(f)
            for row in r:
                oid = (row.get("order_id") or "").strip()
                cid = (row.get("customer_id") or "").strip()
                date = (row.get("date") or "").strip()
                amount = (row.get("amount") or "").strip()
                if oid in seen:
                    dups += 1
                    continue
                seen.add(oid)
                ok = bool(cid) and cid in customers and parse_date(date)
                val = None
                try:
                    val = Decimal(amount)
                except Exception:
                    ok = False
                if ok and (val is None or val <= 0):
                    ok = False
                if not ok:
                    rows_dropped += 1
                    continue
                rows_valid += 1
                region = customers[cid]
                revenue[region] = revenue.get(region, Decimal("0")) + val
    rev = {k: q2(v) for k, v in sorted(revenue.items())}
    total = q2(sum(rev.values(), Decimal("0")))
    return {
        "rows_valid": rows_valid,
        "rows_dropped": rows_dropped,
        "duplicates_removed": dups,
        "revenue_by_region": {k: float(v) for k, v in rev.items()},
        "total_revenue": float(total),
    }


def close(a, b):
    return abs(float(a) - float(b)) < 1e-6


def main():
    workspace = sys.argv[1]
    result_path = os.path.join(workspace, "result.json")
    if not os.path.exists(result_path):
        print(json.dumps({"passed": False, "reason": "result.json missing"}))
        return 1
    try:
        got = json.load(io.open(result_path, encoding="utf-8"))
    except Exception as e:
        print(json.dumps({"passed": False, "reason": f"result.json unparseable: {e}"}))
        return 1
    exp = reference(workspace)
    problems = []
    for k in ("rows_valid", "rows_dropped", "duplicates_removed"):
        if got.get(k) != exp[k]:
            problems.append(f"{k}: got {got.get(k)!r} expected {exp[k]!r}")
    gr = got.get("revenue_by_region", {})
    if set(gr.keys()) != set(exp["revenue_by_region"].keys()):
        problems.append(f"regions: got {sorted(gr.keys())} expected {sorted(exp['revenue_by_region'].keys())}")
    else:
        for region in exp["revenue_by_region"]:
            if not close(gr[region], exp["revenue_by_region"][region]):
                problems.append(f"region {region}: got {gr[region]} expected {exp['revenue_by_region'][region]}")
    if not close(got.get("total_revenue", -1), exp["total_revenue"]):
        problems.append(f"total_revenue: got {got.get('total_revenue')} expected {exp['total_revenue']}")
    passed = not problems
    print(json.dumps({"passed": passed, "expected": exp, "got": got, "problems": problems}))
    return 0 if passed else 2


if __name__ == "__main__":
    sys.exit(main())
