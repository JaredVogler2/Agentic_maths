"""A1b: multiple-outlier (clustered) configurations for larger n.
lam = (1^{k1}, c^{k2}, d^{k3}) with 1 < c < d, k1+k2+k3 = n; grid over c, d, t; W = max_basic v.a (exact greedy).
Records the max of W / sum|a| over the grid (ties make W = 0 exactly when k1 >= 2; values below 1e-10 are noise).
Usage: python3 cluster_scan.py n_max"""
import sys, json, itertools, numpy as np
from lib import dg_terms, worst_basic
nmax = int(sys.argv[1])
cs = np.geomspace(1.01, 60, 18); ts = np.geomspace(1e-2, 30, 40)
summary = []
for n in range(3, nmax + 1):
    best = (-np.inf, None); cnt = 0
    for k1 in range(1, n - 1):
        for k2 in range(1, n - k1):
            k3 = n - k1 - k2
            for c in cs:
                for d in cs:
                    if k3 > 0 and d <= c: continue
                    if k3 == 0 and d != cs[0]: continue
                    lam = np.array([1.0] * k1 + [c] * k2 + ([c * d] * k3 if k3 else []))
                    A = dg_terms(lam, ts)
                    for j in range(len(ts)):
                        a = A[:, j]; w, v = worst_basic(a); r = w / np.abs(a).sum(); cnt += 1
                        if r > best[0]:
                            best = (float(r), {"k": [k1, k2, k3], "c": float(c), "d": float(d), "t": float(ts[j]), "v": list(v)})
    rec = {"n": n, "points": cnt, "max_W_over_sum_abs_a": best[0], **best[1]}
    summary.append(rec); print(json.dumps(rec), flush=True)
json.dump(summary, open("cluster_scan_results.json", "w"), indent=1)
