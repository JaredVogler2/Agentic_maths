#!/usr/bin/env python3
"""Float re-evaluation of the 119 screened violations in work/A1_exact_lindley/screen_all_seed3_n4.jsonl:
for each, is the k>=2 violation accompanied by a k=1 (mean) violation on the same side at the same n?
A 'pure' higher-moment counterexample = k>=2 violated while the mean ordering holds on that side.
Float screen only (no certificate)."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../A1_exact_lindley"))
from screen import moment, F0, Fu
here = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(here, "../A1_exact_lindley/screen_all_seed3_n4.jsonl"))]
pure = []; tot = 0
for r in rows:
    Fx, Fp, Gx, Gp = map(np.array, (r["Fx"], r["Fp"], r["Gx"], r["Gp"])); n, k = r["n"], r["k"]
    a = moment(Fx, Fp, Gx, Gp, n, (1, k))[n]; b = moment(*F0(r["c2"]), Gx, Gp, n, (1, k))[n]
    u = moment(*Fu(r["c2"], r["M"]), Gx, Gp, n, (1, k))[n]; tot += 1
    if r["side"] == "upper": kv, mv = a[k] > b[k] * (1 + 1e-9), a[1] > b[1] * (1 - 1e-12)
    else: kv, mv = a[k] < u[k] * (1 - 1e-9), a[1] < u[1] * (1 + 1e-12)
    if kv and not mv: pure.append(dict(r, mean_F=a[1], mean_F0=b[1], mean_Fu=u[1]))
print("screened violations re-evaluated:", tot, " pure higher-moment (mean ordering intact on that side):", len(pure))
for p in pure[:10]: print(json.dumps(p))
json.dump(pure, open(os.path.join(here, "pure_higher_moment_scan.json"), "w"), indent=1)
