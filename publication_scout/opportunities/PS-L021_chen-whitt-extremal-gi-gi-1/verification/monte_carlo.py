#!/usr/bin/env python3
"""Monte Carlo sanity check of the transient certificates (numpy PCG64, documented seeds).
For each certificate: simulate R paths of the Lindley recursion from W_0 = 0 with U~F, V~G, estimate E[W_n^k]
for F, F_0, F_u (independent streams), and report estimate, standard error and z-score of the claimed difference,
next to the exact value from verify_transient_values.json."""
import numpy as np, json, os, sys
from fractions import Fraction as Fr
here = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(here, "certificates.json")))["certificates"]
V = json.load(open(os.path.join(here, "verify_transient_values.json")))
def F0(c2): return {Fr(0): c2 / (1 + c2), 1 + c2: 1 / (1 + c2)}
def Fu(c2, M): return {1 - c2 / (M - 1): (M - 1) ** 2 / (c2 + (M - 1) ** 2), M: c2 / (c2 + (M - 1) ** 2)}
def sample(D, rng, size):
    xs = np.array([float(x) for x in D]); ps = np.array([float(p) for p in D.values()]); ps /= ps.sum()
    return xs[rng.choice(len(xs), size=size, p=ps)]
def est(F, G, n, k, R, seed, chunk=2_000_000):
    rng = np.random.Generator(np.random.PCG64(seed)); s1 = s2 = 0.0; done = 0
    while done < R:
        m = min(chunk, R - done); W = np.zeros(m)
        for _ in range(n): W = np.maximum(W + sample(G, rng, m) - sample(F, rng, m), 0.0)
        y = W ** k; s1 += y.sum(); s2 += (y * y).sum(); done += m
    mean = s1 / R; var = s2 / R - mean ** 2
    return mean, np.sqrt(var / R)
if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000_000
    res = {}
    for i, c in enumerate(C):
        c2, M = Fr(c["c2"]), Fr(c["M"]); F = {Fr(a): Fr(b) for a, b in c["F"].items()}; G = {Fr(a): Fr(b) for a, b in c["G"].items()}
        ref = F0(c2) if c["side"] == "upper" else Fu(c2, M)
        mF, sF = est(F, G, c["n"], c["k"], R, seed=1000 + 2 * i)
        mR, sR = est(ref, G, c["n"], c["k"], R, seed=1001 + 2 * i)
        diff = (mF - mR) if c["side"] == "upper" else (mR - mF); se = (sF ** 2 + sR ** 2) ** 0.5
        exF = float(Fr(V[c["id"]]["EF"])); exR = float(Fr(V[c["id"]]["EF0" if c["side"] == "upper" else "EFu"]))
        res[c["id"]] = dict(R=R, mc_F=mF, se_F=sF, exact_F=exF, mc_ref=mR, se_ref=sR, exact_ref=exR, claimed_gap_mc=diff, se_gap=se, z=diff / se)
        print(c["id"], json.dumps(res[c["id"]]), flush=True)
    json.dump(res, open(os.path.join(here, "monte_carlo_results.json"), "w"), indent=1)
