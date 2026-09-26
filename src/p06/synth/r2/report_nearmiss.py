#!/usr/bin/env python3
"""R2: collect the best near-misses of all search runs (results/P06/synth/r2/search_*.json),
re-evaluate them with the Python reference semantics at n = 5, 6, 7 and classify failures.
Writes results/P06/synth/r2/nearmiss_top.json and prints a compact table.
Usage: python3 report_nearmiss.py [TOP]
"""
import glob
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit("/src/", 1)[0]
sys.path.insert(0, HERE)
import dsl  # noqa: E402
import nearmiss  # noqa: E402

OUT = os.path.join(ROOT, "results/P06/synth/r2")


def norm(o):
    o = dict(o)
    o.setdefault("km", 0)
    o.setdefault("ko", 0)
    return o


def main():
    top = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    cands = []
    for fn in sorted(glob.glob(os.path.join(OUT, "search_*.json"))):
        rec = json.load(open(fn))
        d = 0 if rec["direction"] == "Magog->Gog" else 1
        for r in rec["near_misses"] + rec.get("near_misses_by_n5", []):
            if "ops" not in r:
                continue
            cands.append((r["fail4"], -r["distinct5"], r["cost"], rec["run"], d, r["desc"], [norm(o) for o in r["ops"]]))
    # rank by the n = 5 score first (fraction of objects mapped validly and injectively)
    cands.sort(key=lambda c: (c[1], c[0], c[2]))
    seen = set()
    chosen = {0: [], 1: []}
    for c in cands:
        key = (c[4], c[5])
        if key in seen or len(chosen[c[4]]) >= top:
            continue
        seen.add(key)
        chosen[c[4]].append(c)
    out = []
    for d in (0, 1):
        for fail4, md5, cost, run, _, desc, ops in chosen[d]:
            res = nearmiss.analyse(ops, (5, 6, 7), d, top=6)
            row = {"direction": "Magog->Gog" if d == 0 else "Gog->Magog", "run": run, "desc": desc, "cost": cost,
                   "fail4": fail4, "ops": ops, "analysis": res}
            out.append(row)
            print(f"[{row['direction']}] {desc}  (cost {cost}, run {run})")
            for n in (5, 6, 7):
                a = res[n]
                print(f"   n={n}: good {a['good (valid, unshared)']}/{a['total']}  invalid {a['invalid']}  "
                      f"in-collisions {a['objects_in_collisions']}")
                print("      top violations (cond,row,col-from-right):",
                      "; ".join(f"{tuple(k)}x{v}" for k, v in a["top_violations"][:4]))
                print("      top failing input configs:",
                      "; ".join(f"{tuple(k)}x{v}/{t}" for k, v, t in a["top_failing_configs"][:3]))
    with open(os.path.join(OUT, "nearmiss_top.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
