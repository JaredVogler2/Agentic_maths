#!/usr/bin/env python3
"""Negative controls for verify_certificates.check: every mutated certificate must be REJECTED.
Also a positive control on a baseline certificate (ZC&C Thm 4.6 parameters: station-1 priority, no violations)."""
import copy, os, glob
from fractions import Fraction as Q
from verify_certificates import check, load
here = os.path.dirname(os.path.abspath(__file__))
cdir = os.path.join(here, "..", "work", "A2_exact_certification", "certs")
base = load(os.path.join(cdir, "C1_avg_L14.json.gz"))
L = base["L"]; i11 = 1 * (L + 1) + 1
def flip(s, i): return s[:i] + ("2" if s[i] == "1" else "1") + s[i + 1:]
muts = {}
m = copy.deepcopy(base); m["f"][i11] = str(Q(m["f"][i11]) + Q(1, 10**9)); muts["perturb w(1,1) by 1e-9"] = m
m = copy.deepcopy(base); m["policy"] = flip(m["policy"], i11); muts["flip policy at (1,1)"] = m
m = copy.deepcopy(base); m["policy"] = flip(m["policy"], 2 * (L + 1) + 1); muts["flip policy at (2,1)"] = m
m = copy.deepcopy(base); m["claims"] = [["x2", 1, 1]]; muts["claim wrong half x2@(1,1)"] = m
m = copy.deepcopy(base); m["claims"] = [["x1", 2, 2]]; muts["claim non-violating state x1@(2,2)"] = m
m = copy.deepcopy(base); m["claims"] = []; muts["hide the violation (scan must catch it)"] = m
m = copy.deepcopy(base); m["par"]["h1"] = "2"; muts["change a parameter (h1 1->2)"] = m
m = copy.deepcopy(base); m["g"] = str(Q(m["g"]) + Q(1, 10**12)); muts["perturb g by 1e-12"] = m
m = copy.deepcopy(base); m["alpha"] = "1/10"; muts["relabel average certificate as discounted"] = m
rejected = 0
for name, cert in muts.items():
    try:
        check(cert, scan_M=8, verbose=False)
        print("  NOT REJECTED (bug):", name)
    except AssertionError as e:
        rejected += 1
        print(f"  rejected as expected: {name}  [{str(e)[:70]}]")
print(f"negative controls: {rejected}/{len(muts)} rejected")
assert rejected == len(muts)
# positive controls
for nm in ("B46_avg_L14", "B45_avg_L14"):
    c = load(os.path.join(cdir, nm + ".json.gz"))
    s, k = check(c, scan_M=8)
    pol = c["policy"]; L = c["L"]
    interior = [pol[a * (L + 1) + b] for a in range(1, L + 1) for b in range(1, L + 1)]
    print(f"  {nm}: interior actions station1={interior.count('1')} station2={interior.count('2')} (of {len(interior)})")
