"""Robustness: Delta at the claimed violation states under smoothed-rate truncation (SRT) as L grows (float),
compared with the block rule.  SRT perturbs all rates by O(x/L), so it should converge to the block value."""
import sys, json, time
from fractions import Fraction as F
sys.path.insert(0, "../A1_float_policy_iteration")
from mdp import solve, delta_grid
cases = json.load(open("../A2_exact_certification/cases.json"))
claims = {"C1": [("x1",1,1)], "C2": [("x1",1,1)], "C3": [("x2",1,2)], "C4": [("x2",3,3),("x2",2,7)], "C5": None, "C6": None}
summ = json.load(open("../A2_exact_certification/summary_all.json")) if len(sys.argv) < 2 else None
for name in sys.argv[1:] or ["C1","C2","C3","C4","C5","C6"]:
    par = {k: float(F(v)) for k, v in cases[name]["par"].items()}
    cl = claims[name]
    if cl is None:
        rec = summ[f"{name}/avg"]; cl = [(h,a,b) for h,(a,b) in [("x1",s) for s in rec["v1"]]+[("x2",s) for s in rec["v2"]]]
    for L, rule in ((40,"block"),(80,"srt"),(160,"srt"),(320,"srt")):
        t=time.time(); r = solve(par, L, rule=rule); Dg = delta_grid(r)
        vals = []
        for h,a,b in cl:
            a2,b2 = (a+1,b) if h=="x1" else (a,b+1)
            vals.append(f"{h}@({a},{b}): {Dg[a,b]:+.4f} {Dg[a2,b2]:+.4f}")
        print(name, "avg", rule, L, "g=%.6f"%r["g"], " | ".join(vals), "(%.0fs)"%(time.time()-t)); sys.stdout.flush()
