"""Chen–Whitt display (1), finite n, k >= 2: lattice search for violations.

All support points are multiples of 1/q, so W_n lives on the lattice {0, 1/q, 2/q, ...}. Float screening uses numpy
convolutions; every candidate violation is re-checked in exact rational arithmetic (fractions) by `exact_moment`.
Model (Chen–Whitt 2021a, as quoted in the 2021 preprint): W_0 = 0, W_n = (W_{n-1} + V_{n-1} - U_{n-1})^+.
Interarrival U: mean 1, scv ca2, support [0, Ma]. Service V: mean rho, scv cs2, support [0, rho*Ms].
F0 = {0: ca2/(1+ca2), 1+ca2: 1/(1+ca2)};  Fu = {1-ca2/(Ma-1): (Ma-1)^2/(ca2+(Ma-1)^2), Ma: ca2/(ca2+(Ma-1)^2)};
G0, Gu: the same shapes scaled by rho (with cs2, Ms)."""
import numpy as np
from fractions import Fraction as Fr

def F0(c2, m=Fr(1)):
    return {Fr(0): c2 / (1 + c2), m * (1 + c2): 1 / (1 + c2)}

def Fu(c2, M, m=Fr(1)):
    return {m * (1 - c2 / (M - 1)): (M - 1) ** 2 / (c2 + (M - 1) ** 2), m * M: c2 / (c2 + (M - 1) ** 2)}

def exact_moment(F, G, n, k):
    """E[W_n^k] exactly (Fractions), W_0 = 0."""
    D = {}
    for v, pv in G.items():
        for u, pu in F.items():
            D[v - u] = D.get(v - u, 0) + pv * pu
    W = {Fr(0): Fr(1)}
    for _ in range(n):
        N = {}
        for w, pw in W.items():
            for d, pd in D.items():
                x = w + d
                if x < 0:
                    x = Fr(0)
                N[x] = N.get(x, 0) + pw * pd
        W = N
    return sum(p * w ** k for w, p in W.items())

def lattice_moments(F, G, n_list, k_list, q):
    """float E[W_n^k] for n in n_list via lattice convolution; supports must be multiples of 1/q."""
    vmax = max(G); umax = max(F)
    lo = -int(round(umax * q)); hi = int(round(vmax * q))
    d = np.zeros(hi - lo + 1)
    for v, pv in G.items():
        for u, pu in F.items():
            d[int(round((v - u) * q)) - lo] += float(pv * pu)
    nmax = max(n_list)
    size = nmax * hi + 1
    w = np.zeros(size); w[0] = 1.0
    grid = np.arange(size) / q
    out = {}
    for n in range(1, nmax + 1):
        c = np.convolve(w, d)            # index j corresponds to value (j + lo)/q
        neg = c[: -lo].sum() if lo < 0 else 0.0
        new = np.zeros(size)
        pos = c[-lo:] if lo < 0 else c
        m = min(len(pos), size)
        new[:m] = pos[:m]
        new[0] += neg
        w = new
        if n in n_list:
            for k in k_list:
                out[(n, k)] = float((w * grid ** k).sum())
    return out
