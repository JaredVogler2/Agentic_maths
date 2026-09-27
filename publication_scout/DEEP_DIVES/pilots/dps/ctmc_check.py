"""Independent check of dps.py: K = 2 exponential DPS as a truncated CTMC on (n1, n2), solved numerically."""
import numpy as np
from fractions import Fraction as Fr
from dps import dps_T
def ctmc_T(lam, mu, g, N=120):
    idx = {}; states = [(a, b) for a in range(N + 1) for b in range(N + 1) if a + b <= N]
    for i, s in enumerate(states): idx[s] = i
    Q = np.zeros((len(states), len(states)))
    for (a, b), i in idx.items():
        if a + b < N:
            Q[i, idx[(a + 1, b)]] += lam[0]; Q[i, idx[(a, b + 1)]] += lam[1]
        tot = a * g[0] + b * g[1]
        if tot > 0:
            if a: Q[i, idx[(a - 1, b)]] += mu[0] * a * g[0] / tot
            if b: Q[i, idx[(a, b - 1)]] += mu[1] * b * g[1] / tot
        Q[i, i] = -Q[i].sum()
    A = np.vstack([Q.T, np.ones(len(states))]); rhs = np.zeros(len(states) + 1); rhs[-1] = 1
    pi = np.linalg.lstsq(A, rhs, rcond=None)[0]
    n1 = sum(pi[i] * a for (a, b), i in idx.items()); n2 = sum(pi[i] * b for (a, b), i in idx.items())
    return n1 / lam[0], n2 / lam[1]
for lam, mu, g in [((0.3, 0.2), (1.0, 0.5), (1.0, 1.0)), ((0.3, 0.2), (1.0, 0.5), (3.0, 1.0)), ((0.2, 0.25), (2.0, 0.7), (1.0, 4.0))]:
    ex = dps_T([Fr(x).limit_denominator(1000) for x in lam], [Fr(x).limit_denominator(1000) for x in mu], [Fr(x).limit_denominator(1000) for x in g])
    ct = ctmc_T(lam, mu, g)
    print("lam", lam, "mu", mu, "g", g, "FMI:", [round(float(x), 6) for x in ex], "CTMC:", [round(x, 6) for x in ct])
