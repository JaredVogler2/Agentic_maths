#!/usr/bin/env python3
"""Exact check (Fractions) of the 'swap lemma' consequence used in F05:
for every k >= 2 and every n >= 1, E[(S_n^+)^k] with S_n = sum_{i<=n}(V_i - U_i), U_i iid F, satisfies
    E_Fu[(S_n^+)^k] <= E_F[(S_n^+)^k] <= E_F0[(S_n^+)^k].
(Hence truncated cumulants C_{k,m} = sum_{n<=m} E[(S_n^+)^k]/n and the steady-state cumulants kappa_k, k>=2,
are line-1 ordered.) Checked on the five certificate instances (laws F of C1..C4 plus the extremal pair),
n = 1..5, k = 2..4, and also k = 1 (expected to FAIL somewhere: mean is not ordered)."""
import json, os
from fractions import Fraction as Fr
here = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(here, "../../verification/certificates.json")))["certificates"]
def L(d): return {Fr(x): Fr(p) for x, p in d.items()}
def F0(c2): return {Fr(0): c2 / (1 + c2), 1 + c2: 1 / (1 + c2)}
def Fu(c2, M): return {1 - c2 / (M - 1): (M - 1) ** 2 / (c2 + (M - 1) ** 2), M: c2 / (c2 + (M - 1) ** 2)}
def Xlaw(F, G):
    X = {}
    for u, pu in F.items():
        for v, pv in G.items(): X[v - u] = X.get(v - u, 0) + pu * pv
    return X
def conv(A, B):
    R = {}
    for a, pa in A.items():
        for b, pb in B.items(): R[a + b] = R.get(a + b, 0) + pa * pb
    return R
res = {}; checks = 0; fails_k_ge2 = 0; fails_k1 = 0; seen = set()
for c in C:
    key = (c["c2"], c["M"], json.dumps(c["G"]), json.dumps(c["F"]))
    if key in seen: continue
    seen.add(key)
    c2, M = Fr(c["c2"]), Fr(c["M"]); G = L(c["G"])
    laws = {"F": L(c["F"]), "F0": F0(c2), "Fu": Fu(c2, M)}
    S = {k: {Fr(0): Fr(1)} for k in laws}; X = {k: Xlaw(f, G) for k, f in laws.items()}
    for n in range(1, 6):
        for k in laws: S[k] = conv(S[k], X[k])
        for j in range(1, 5):
            e = {k: sum(p * x ** j for x, p in S[k].items() if x > 0) for k in laws}
            ok = e["Fu"] <= e["F"] <= e["F0"]; checks += 1
            if not ok:
                if j >= 2: fails_k_ge2 += 1
                else: fails_k1 += 1
            res[f"{c['id']}/n{n}/k{j}"] = dict(ordered=ok, F=float(e["F"]), F0=float(e["F0"]), Fu=float(e["Fu"]))
            if not ok: print(c["id"], "n", n, "k", j, "NOT ordered", {k: float(v) for k, v in e.items()})
json.dump(res, open(os.path.join(here, "swap_lemma_check.json"), "w"), indent=1)
print(f"instances: {len(seen)}  (n,k) comparisons: {checks}  failures with k>=2: {fails_k_ge2}  failures with k=1: {fails_k1}")
