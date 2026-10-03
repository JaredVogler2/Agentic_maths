#!/usr/bin/env python3
"""Smallest failing n of (2.34) for k = 3..40 under both 'first half' readings, compared with the project's
certificates (read-only).  floor: n >= 2i (the project's reading); ceil: i <= ceil(n/2) (also stated in Yao 2011, p.10)."""
import json, os
from rt_bi import N_table, has_violation_fast
cert = {r["k"]: r for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
        "ACTIVE_PROJECTS", "PS-A01_birnbaum_234", "certificates", "first_counterexamples.json")))}
print(" k | n_min floor (ours) | project cert n | agree | n_min ceil (ours)")
agree_all = True
diff_k = []
for k in range(3, 41):
    N = N_table(k, 5000)
    res = {}
    for half in ("floor", "ceil"):
        n = 1
        while not has_violation_fast(n, k, N, half):
            n += 1
        res[half] = n
    ok = res["floor"] == cert[k]["n"]
    agree_all &= ok
    if res["ceil"] != res["floor"]:
        diff_k.append(k)
    print(f"{k:2d} | {res['floor']:18d} | {cert[k]['n']:14d} | {str(ok):5s} | {res['ceil']:6d}")
print("all floor-reading n_min agree with project certificates:", agree_all)
print("k where the ceil reading gives a smaller n_min:", diff_k, f"({len(diff_k)} of 38)")
