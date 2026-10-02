#!/usr/bin/env python3
"""Independent float cross-check of steady-state moments via Spitzer's identity (a random-walk method, not the
Lindley iteration used in work/A2): the cumulants of the stationary wait W (W_0 irrelevant) are
    kappa_j(W) = sum_{m>=1} E[(S_m^+)^j] / m,   S_m = X_1 + ... + X_m,  X = V - U,
and raw moments follow from cumulants.  S_m's lattice distribution is propagated by convolution on a window
[-B, +B]; mass leaving below -B is dropped (its chance of later returning above 0 is <= exp(-theta* B)), mass above
+B is negligible for the instances here (checked by printing it).  Float64; a sanity check, not a certificate."""
import numpy as np, json, sys, os
from fractions import Fraction as Fr
from math import lcm
def F0(c2): return {Fr(0): c2 / (1 + c2), 1 + c2: 1 / (1 + c2)}
def Fu(c2, M): return {1 - c2 / (M - 1): (M - 1) ** 2 / (c2 + (M - 1) ** 2), M: c2 / (c2 + (M - 1) ** 2)}
def moments_spitzer(F, G, B=60.0, mmax=40000, tol=1e-17):
    L = 1
    for x in list(F) + list(G): L = lcm(L, Fr(x).denominator)
    X = {}
    for v, pv in G.items():
        for u, pu in F.items(): X[int((v - u) * L)] = X.get(int((v - u) * L), 0) + float(pv * pu)
    lo, hi = min(X), max(X); xp = np.zeros(hi - lo + 1)
    for d, p in X.items(): xp[d - lo] += p
    K = int(B * L); vals = np.arange(-K, K + 1) / L          # window values
    s = np.zeros(2 * K + 1); s[K] = 1.0                       # S_0 = 0
    kap = np.zeros(5); above = 0.0
    pos = np.maximum(vals, 0.0)
    for m in range(1, mmax + 1):
        c = np.convolve(s, xp)                                # index i -> value (i + lo) - K
        s = c[-lo: -lo + 2 * K + 1] if -lo + 2 * K + 1 <= len(c) else np.pad(c[-lo:], (0, -lo + 2 * K + 1 - len(c)))
        above += c[-lo + 2 * K + 1:].sum() if len(c) > -lo + 2 * K + 1 else 0.0
        t = np.array([s @ pos ** j for j in range(1, 5)]) / m
        kap[1:] += t
        if t[0] < tol and m > 50: break
    k1, k2, k3, k4 = kap[1:]
    return {1: k1, 2: k2 + k1 ** 2, 3: k3 + 3 * k2 * k1 + k1 ** 3, 4: k4 + 4 * k3 * k1 + 3 * k2 ** 2 + 6 * k2 * k1 ** 2 + k1 ** 4}, m, above
if __name__ == "__main__":
    I = [("C1C2", Fr(1, 10), Fr(6, 5), {Fr(0): Fr(1, 5), Fr(9, 8): Fr(4, 5)},
          {"F_A": {Fr(2, 5): Fr(5, 23), Fr(7, 6): Fr(18, 23)}, "F_B": {Fr(1, 5): Fr(5, 37), Fr(9, 8): Fr(32, 37)}}),
         ("C3", Fr(1, 10), Fr(7, 5), {Fr(27, 50): Fr(19, 55), Fr(109, 100): Fr(36, 55)},
          {"F_C": {Fr(0): Fr(511, 5661), Fr(51, 50): Fr(50, 459), Fr(111, 100): Fr(800, 999)}})]
    out = {}
    for name, c2, M, G, Fs in I:
        for dn, F in {"F0": F0(c2), "Fu": Fu(c2, M), **Fs}.items():
            r, m, above = moments_spitzer(F, G)
            out[f"{name}/{dn}"] = r
            print(name, dn, "terms", m, "mass>B", above, {k: round(v, 12) for k, v in r.items()}, flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ss_spitzer_values.json"), "w"), indent=1)
