"""A2 steady-state float screen (lattice Lindley iteration to convergence).
Tests line 1 of display (1) at n = infinity for k = 2, 3: F_u <= F <= F_0 in E[W^k].
F ranges over two-point laws in P_2(1,c2,[0,M]) (lower point a in a grid, includes F_u at a = 1 - c2/(M-1)),
G over two-point lattice laws with mean rho.  Float screen only."""
import numpy as np, sys, json
from fractions import Fraction as Fr
from math import lcm
def ss_moments(F, G, ks=(1, 2, 3), tol=1e-13, nmax=400000, wmax_factor=60.0):
    L = 1
    for x in list(F) + list(G): L = lcm(L, Fr(x).denominator)
    X = {}
    for v, pv in G.items():
        for u, pu in F.items():
            d = int((v - u) * L); X[d] = X.get(d, 0) + float(pv * pu)
    lo, hi = min(X), max(X)
    xp = np.zeros(hi - lo + 1)
    for d, p in X.items(): xp[d - lo] += p
    rho = float(sum(p * v for v, p in G.items())); varx = sum(p * (d / L) ** 2 for d, p in X.items()) - (rho - 1) ** 2
    wmax = wmax_factor * max(1.0, (varx) / (2 * (1 - rho)))
    N = int(wmax * L) + 10
    if N > 400000: return None
    w = np.zeros(N); w[0] = 1.0; g = np.arange(N) / L; prev = -1
    for n in range(nmax):
        c = np.convolve(w, xp)
        if len(c) < N - lo: c = np.concatenate([c, np.zeros(N - lo - len(c))])
        new = np.empty(N)
        new[0] = c[: -lo + 1].sum(); new[1:] = c[-lo + 1: -lo + N]
        w = new
        if n % 50 == 0:
            m = w @ g ** 2
            if abs(m - prev) < tol * m: break
            prev = m
    tail = 1 - w.sum()
    return {k: float(w @ g ** k) for k in ks}, tail, L
if __name__ == "__main__":
    out = open(sys.argv[1], "w"); cnt = 0
    for c2 in [Fr(1, 10), Fr(1, 4), Fr(1, 2), Fr(1), Fr(2)]:
        for Mx in [Fr(1, 10), Fr(1, 2), Fr(2)]:
            M = 1 + c2 + Mx
            F0 = {Fr(0): c2 / (1 + c2), 1 + c2: 1 / (1 + c2)}
            au = 1 - c2 / (M - 1)
            for rho in [Fr(1, 2), Fr(7, 10), Fr(9, 10)]:
                for g1f in [Fr(0), Fr(1, 2)]:
                    for g2f in [Fr(5, 4), Fr(2), Fr(4)]:
                        g1, g2 = g1f * rho, g2f * rho; q = (rho - g1) / (g2 - g1); G = {g1: 1 - q, g2: q}
                        r0 = ss_moments(F0, G)
                        if r0 is None: continue
                        for t in [Fr(0), Fr(1, 2), Fr(1)]:   # a = t*au, t=1 gives F_u, t=0 gives F_0
                            a = t * au; b = 1 + c2 / (1 - a); p = (b - 1) / (b - a); F = {a: p, b: 1 - p}
                            if t == 0: continue
                            r = ss_moments(F, G)
                            if r is None: continue
                            cnt += 1
                            rec = dict(c2=str(c2), M=str(M), rho=str(rho), G={str(k): str(v) for k, v in G.items()}, t=str(t),
                                       F={str(k): str(v) for k, v in F.items()}, EF=r[0], EF0=r0[0], tailF=r[1], tail0=r0[1])
                            out.write(json.dumps(rec) + "\n"); out.flush()
                            for k in (2, 3):
                                if r[0][k] > r0[0][k] * (1 + 1e-9):
                                    print("SS-UPPER-VIOL k", k, json.dumps(rec), flush=True)
    print("cases", cnt)
