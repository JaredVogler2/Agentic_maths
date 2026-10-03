#!/usr/bin/env python3
"""Exact (sympy Rational) hypothesis check of the transient certificates C1-C4 against the PUBLISHED
Chen & Whitt (2021) QUESTA 97:101-124 Theorem 1(a)/Theorem 3 hypotheses (Sect. 1.1, 2.1, 2.2, 4):
  H1 F in P_a,2(1,c2,M): support in [0,M], mean 1, scv c2, 1+c2 < M < inf
  H2 G in P_s,2(rho,cs2): mean rho, rho<1, support in [0,inf); bounded support => mgf condition (9) holds
  H3 start empty (W_0 = 0)
  H4 Theorem 3 direction: U1 = F >=_{3-cx} U2 = F_0 (upper) / U1 = F_u >=_{3-cx} U2 = F (lower), V1 = V2 = G,
     by (34) of the paper (X(F_0) <=3cx X(F) <=3cx X(F_u)); checked here via equal first two moments and
     E[U^3] ordering (necessary condition; (34) itself is a published fact for distributions on [0,M]).
Also reports E[W_n^j], j = 1..4, for F, F_0, F_u, to see whether each k>=2 violation coexists with a k=1
(mean) violation, and evaluates the Theorem 3 conclusion '<=_{2,2}' at t = 0 (2nd moment) and its t -> -inf
consequence (mean order)."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../verification"))
from verify_transient import load, moments, F0, Fu, inP2, EWk, P
from sympy import Rational as R
here = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(here, "../../verification/certificates.json")))["certificates"]
out = {}; nchk = 0
for c in C:
    c2, M, rho = P(c["c2"]), P(c["M"]), P(c["rho"]); F, G = load(c["F"]), load(c["G"]); n, k = c["n"], c["k"]
    f0, fu = F0(c2), Fu(c2, M)
    m3 = lambda D: sum(p * x**3 for x, p in D.items())
    H = {
      "H1_F_in_P2(1,c2,[0,M]) and 1+c2<M": bool(inP2(F, c2, M) and 1 + c2 < M),
      "H1b_F0,Fu in P2": bool(inP2(f0, c2, M) and inP2(fu, c2, M)),
      "H2_G_mean_rho<1,nonneg,bounded": bool(moments(G)[0] == 1 and moments(G)[1] == rho and rho < 1 and min(G) >= 0),
      "G_support_max": str(max(G)), "G_scv": str(moments(G)[2] / rho**2 - 1),
      "H4_3cx_necessary(E[U^3] F0<=F<=Fu)": bool(m3(f0) <= m3(F) <= m3(fu)),
    }
    row = {"id": c["id"], "side": c["side"], "n": n, "k": k, **H, "moments": {}}
    for j in range(1, 5):
        a, b, u = EWk(F, G, n, j), EWk(f0, G, n, j), EWk(fu, G, n, j); nchk += 3
        row["moments"][j] = dict(F=str(a), F0=str(b), Fu=str(u),
                                 upper_violated=bool(a > b), lower_violated=bool(a < u))
    out[c["id"]] = row
    print(c["id"], c["side"], "n=%d k=%d" % (n, k), {kk: v for kk, v in H.items()})
    for j in range(1, 5):
        m = row["moments"][j]
        print(f"   j={j}: E[W^j] F={float(R(m['F'])):.10f} F0={float(R(m['F0'])):.10f} Fu={float(R(m['Fu'])):.10f}"
              f"  upper_viol={m['upper_violated']} lower_viol={m['lower_violated']}")
json.dump(out, open(os.path.join(here, "hypothesis_check.json"), "w"), indent=1)
print("certificates checked:", len(C), " exact moment evaluations:", nchk)
