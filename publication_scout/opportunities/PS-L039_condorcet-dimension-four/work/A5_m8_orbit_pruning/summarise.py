#!/usr/bin/env python3
"""Summarise Knuth-estimator probes: mean, standard error, bootstrap 95% interval of the mean, leaf depth histogram,
mean orbit-reduction factor per depth.  Usage: python3 summarise.py probes.json"""
import sys, json, random
import numpy as np
D = json.load(open(sys.argv[1])); pr = D["probes"]
ep = np.array([p["est_plain"] for p in pr]); eo = np.array([p["est_orb"] for p in pr])
rnd = np.random.default_rng(0)
def boot(a):
    b = [rnd.choice(a, len(a)).mean() for _ in range(2000)]
    return np.percentile(b, [2.5, 97.5])
print(f"m={D['m']} probes={len(pr)} LPs={D['lp']} seconds={D['seconds']:.0f}  ({D['seconds']/D['lp']:.3f} s/LP)")
print(f"candidates reached (LP-feasible leaves with all W overthrown): {sum(p['leaf']=='CANDIDATE' for p in pr)}")
for name, a in (("plain tree", ep), ("orbit-pruned tree", eo)):
    lo, hi = boot(a)
    print(f"{name}: mean {a.mean():.4g}  se {a.std()/len(a)**.5:.3g}  bootstrap95 [{lo:.4g}, {hi:.4g}]  median {np.median(a):.3g}  max single {a.max():.3g}")
dep = np.bincount([p["depth"] for p in pr]); print("leaf depth histogram:", {i: int(c) for i, c in enumerate(dep) if c})
for d in range(1, 6):
    st = [p["stab"][d-1] for p in pr if len(p["stab"]) >= d]; ob = [p["orb"][d-1] for p in pr if len(p["orb"]) >= d]
    if st:
        print(f"branching level {d}: mean |Stab(f)| {np.mean(st):.2f}, mean orbit size of chosen child {np.mean(ob):.2f}, frac nontrivial stab {np.mean(np.array(st)>1):.2f}")
