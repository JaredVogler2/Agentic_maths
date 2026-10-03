#!/usr/bin/env python3
"""Steady-state (n = infinity) certificate check.  Recomputes rigorous enclosures [lower, upper] of E[W^k], k=1..4,
with work/A2_steady_state/ss_certify.py (exact integer arithmetic with directed rounding; lower chain from W_0=0,
upper chain from Kingman's exponential bound), then checks with exact rationals:
  S1 (upper side, k=2,3,4): lower E[W(F_C,G3)^k] > upper E[W(F_0,G3)^k]          (instance C3)
  S2 (lower side, k=2):     upper E[W(F_B,G1)^2] < lower E[W(F_u,G1)^2]           (instance C2, M = 6/5)
  S3 (lower side, k=2):     upper E[W(F_A,G1)^2] < lower E[W(F_u,G1)^2]           (instance C1's F, M = 6/5)
and that the independent Spitzer-identity float values (ss_spitzer_values.json) fall inside the enclosures."""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__)); base = os.path.dirname(here)
sys.path.insert(0, os.path.join(base, "work", "A2_steady_state")); sys.path.insert(0, os.path.join(base, "work", "A1_exact_lindley"))
from fractions import Fraction as Fr
from ss_certify import bounds
from exact import F0, Fu
N = int(sys.argv[1]) if len(sys.argv) > 1 else 8000; IT = int(sys.argv[2]) if len(sys.argv) > 2 else 6000
G1 = {Fr(0): Fr(1, 5), Fr(9, 8): Fr(4, 5)}; G3 = {Fr(27, 50): Fr(19, 55), Fr(109, 100): Fr(36, 55)}
c2 = Fr(1, 10)
D = {"C1C2/F0": (F0(c2), G1), "C1C2/Fu": (Fu(c2, Fr(6, 5)), G1),
     "C1C2/F_A": ({Fr(2, 5): Fr(5, 23), Fr(7, 6): Fr(18, 23)}, G1), "C1C2/F_B": ({Fr(1, 5): Fr(5, 37), Fr(9, 8): Fr(32, 37)}, G1),
     "C3/F0": (F0(c2), G3), "C3/Fu": (Fu(c2, Fr(7, 5)), G3),
     "C3/F_C": ({Fr(0): Fr(511, 5661), Fr(51, 50): Fr(50, 459), Fr(111, 100): Fr(800, 999)}, G3)}
E = {}
for name, (F, G) in D.items():
    L, th, res = bounds(F, G, (1, 2, 3, 4), N, IT)
    E[name] = {k: (lb, ub + tl) for k, (lb, ub, tl) in res.items()}   # tl: exact rational upper bound of the tail
    print(name, "L", L, "theta", th, {k: (float(a), float(b)) for k, (a, b) in E[name].items()}, flush=True)
ok = True
def gt(a, b, k, tag):
    global ok
    r = E[a][k][0] > E[b][k][1]; ok &= r
    print(f"{tag}: lower E[W({a})^{k}] = {float(E[a][k][0]):.12f} > upper E[W({b})^{k}] = {float(E[b][k][1]):.12f} : {r}")
for k in (2, 3, 4): gt("C3/F_C", "C3/F0", k, "S1 upper-side violation")
gt("C1C2/Fu", "C1C2/F_B", 2, "S2 lower-side violation")
gt("C1C2/Fu", "C1C2/F_A", 2, "S3 lower-side violation")
sp = os.path.join(here, "ss_spitzer_values.json")
if os.path.exists(sp):
    S = json.load(open(sp))
    for name in E:
        for k in (1, 2, 3, 4):
            v = S[name][str(k)]; lo, hi = float(E[name][k][0]), float(E[name][k][1])
            inside = lo - 1e-9 * abs(lo) <= v <= hi + 1e-9 * abs(hi); ok &= inside
            if not inside: print("SPITZER MISMATCH", name, k, v, lo, hi)
    print("Spitzer float values inside enclosures (rel. slack 1e-9):", ok)
json.dump({n: {k: [str(a), str(b)] for k, (a, b) in v.items()} for n, v in E.items()}, open(os.path.join(here, f"ss_enclosures_N{N}_it{IT}.json"), "w"), indent=1)
print("ALL STEADY-STATE CHECKS PASSED" if ok else "SOME CHECK FAILED"); sys.exit(0 if ok else 1)
