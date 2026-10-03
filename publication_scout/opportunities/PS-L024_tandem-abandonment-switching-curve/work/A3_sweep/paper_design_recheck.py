"""Re-check the stored hits of the paper-design sweep (up to 5 per corner) on a box of L=80 (block) and L=80 SRT:
does the same strict violation persist?"""
import sys, json
import numpy as np
sys.path.insert(0, "../A1_float_policy_iteration")
from mdp import solve, delta_grid
R = [json.loads(l) for l in open("paper_design.jsonl")]
tot = same = 0; lost = []
for r in R:
    for h in r["hits"]:
        par = dict(lam1=3, lam2=r["lam2"], mu1=r["mu1"], mu2=r["mu2"], b1=r["b1"], b2=r["b2"], h1=h["h1"], h2=h["h2"], K1=h["K1"], K2=1, p=r["p"])
        res = solve(par, 80); Dg = delta_grid(res)
        half, a, b = h["v"][0]
        y = (a + 1, b) if half == "x1" else (a, b + 1)
        ok = (Dg[a, b] < 0 < Dg[y]) if half == "x1" else (Dg[a, b] > 0 > Dg[y])
        tot += 1; same += ok
        if not ok: lost.append((r["corner"], h))
print(f"paper-design hits re-checked at L=80 (block): {same}/{tot} keep the same strict violation")
for l in lost[:10]: print("  lost:", l)
