#!/usr/bin/env python3
"""Independent verifier (implementation C) for the transient certificates in certificates.json.
Written from the definitions only (does not import work/ code):
  * W_0 = 0, W_{i+1} = max(W_i + V_i - U_i, 0), U_i iid F, V_i iid G, all independent.
  * Pathwise identity used here (different from the Lindley recursion used in work/):
        W_n = max(0, X_{n-1}, X_{n-1}+X_{n-2}, ..., X_{n-1}+...+X_0),   X_i = V_i - U_i,
    evaluated over the full joint support of (X_0..X_{n-1}) with sympy Rationals.
  * F_0 = {0: c2/(1+c2), 1+c2: 1/(1+c2)};  F_u = {1 - c2/(M-1): (M-1)^2/(c2+(M-1)^2), M: c2/(c2+(M-1)^2)}
    (Chen & Whitt, preprint Extremal_Opt_040421sub.pdf, Sect. 2.2).
Checks: F in P_2(1,c2,[0,M]); F_0, F_u in P_2(1,c2,[0,M]); E[V]=rho<1; the claimed strict inequality.
Negative controls: (a) the same check at n = 1 must NOT show a violation (n=1 is a theorem, see A3);
(b) a mutated F (probabilities perturbed so the moments break) must be rejected by the P_2 membership check."""
import json, itertools, sys, os
from sympy import Rational as R
def P(s): return R(s)
def load(d): return {P(x): P(p) for x, p in d.items()}
def moments(D): return sum(D.values()), sum(p * x for x, p in D.items()), sum(p * x ** 2 for x, p in D.items())
def F0(c2): return {R(0): c2 / (1 + c2), 1 + c2: 1 / (1 + c2)}
def Fu(c2, M): return {1 - c2 / (M - 1): (M - 1) ** 2 / (c2 + (M - 1) ** 2), M: c2 / (c2 + (M - 1) ** 2)}
def inP2(D, c2, M):
    m0, m1, m2 = moments(D)
    return m0 == 1 and m1 == 1 and m2 == 1 + c2 and all(0 <= x <= M for x in D) and all(p > 0 for p in D.values())
def EWk(F, G, n, k):
    X = {}
    for (u, pu), (v, pv) in itertools.product(F.items(), G.items()):
        X[v - u] = X.get(v - u, 0) + pu * pv
    tot = R(0)
    for path in itertools.product(X.items(), repeat=n):
        p = R(1); s = R(0); best = R(0)
        for x, px in reversed(path):   # X_{n-1}, X_{n-2}, ...
            p *= px; s += x; best = max(best, s)
        tot += p * best ** k
    return tot
def check(c, n=None, quiet=False):
    c2, M, rho = P(c["c2"]), P(c["M"]), P(c["rho"]); F, G = load(c["F"]), load(c["G"])
    n = n or c["n"]; k = c["k"]
    ok_dom = inP2(F, c2, M) and inP2(F0(c2), c2, M) and inP2(Fu(c2, M), c2, M)
    ok_G = moments(G)[0] == 1 and moments(G)[1] == rho and rho < 1 and all(p > 0 for p in G.values()) and all(x >= 0 for x in G)
    eF, e0, eu = EWk(F, G, n, k), EWk(F0(c2), G, n, k), EWk(Fu(c2, M), G, n, k)
    viol = (eF > e0) if c["side"] == "upper" else (eF < eu)
    return ok_dom, ok_G, viol, eF, e0, eu
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    C = json.load(open(os.path.join(here, "certificates.json")))["certificates"]
    allok = True; out = {}
    for c in C:
        ok_dom, ok_G, viol, eF, e0, eu = check(c)
        print(f"{c['id']}: side={c['side']} n={c['n']} k={c['k']} domain_ok={ok_dom} G_ok={ok_G} VIOLATION={viol}")
        print(f"    E[W_n(F)^k]  = {eF}  ~ {float(eF):.10f}\n    E[W_n(F0)^k] = {e0}  ~ {float(e0):.10f}\n    E[W_n(Fu)^k] = {eu}  ~ {float(eu):.10f}")
        out[c["id"]] = dict(EF=str(eF), EF0=str(e0), EFu=str(eu), violation=bool(viol))
        allok &= ok_dom and ok_G and viol
        # negative control (a): n = 1
        _, _, v1, *_ = check(c, n=1)
        print(f"    negative control n=1: violation={v1} (expected False)"); allok &= not v1
        # negative control (b): mutated F
        m = dict(c); Fm = dict(c["F"]); x0 = sorted(Fm, key=P)[0]; x1 = sorted(Fm, key=P)[-1]
        Fm[x0] = str(P(Fm[x0]) + R(1, 1000)); Fm[x1] = str(P(Fm[x1]) - R(1, 1000)); m["F"] = Fm
        dm, *_ = check(m)
        print(f"    negative control mutated F: domain_ok={dm} (expected False)"); allok &= not dm
    json.dump(out, open(os.path.join(here, "verify_transient_values.json"), "w"), indent=1)
    print("ALL CHECKS PASSED" if allok else "SOME CHECK FAILED"); sys.exit(0 if allok else 1)
