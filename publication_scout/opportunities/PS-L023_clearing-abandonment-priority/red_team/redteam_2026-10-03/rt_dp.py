#!/usr/bin/env python3
"""Red-team (2026-10-03) independent exact DP for the Chen-Gayon-Lemaire two-type clearing system.

Written from the model text quoted in deep_dive.md section 1 only; shares no code with work/ or verification/.

Model: n_i type-i jobs at time 0, no arrivals; one server, non-idling, non-preemptive; reward w_i at service START;
service ~ Exp(mu_i); each WAITING job of type i abandons at rate g_i (independent exponential lifetimes; no
abandonment once in service). Decision epochs: time 0 and service completions.

Two independent evaluation methods of the post-decision continuation value
   C_u(m) = E[ R(K) ],  K = waiting vector at the end of a type-u service that started with m waiting.
 * method 'law': explicit transition law of K, from integrating over the service time T ~ Exp(mu_u):
      P(K = k) = int mu e^{-mu t} Bin(m1, e^{-g1 t})(k1) Bin(m2, e^{-g2 t})(k2) dt
               = C(m1,k1) C(m2,k2) sum_{i<=m1-k1, j<=m2-k2} (-1)^{i+j} C(m1-k1,i) C(m2-k2,j)
                         mu / (mu + (k1+i) g1 + (k2+j) g2)
 * method 'race': uniformisation-free embedded jump chain inside the service period, written as a forward
   distribution propagation (probability mass pushed down from m), not as a backward value recursion.
R(0,0) = 0; R(m) = max_{u: m_u>=1} [ w_u + C_u(m - e_u) ].
Delta(m) = [w1 + C_1(m-e1)] - [w2 + C_2(m-e2)].
All arithmetic: fractions.Fraction (exact).
"""
from fractions import Fraction as F
from math import comb


def law(m, mu, g1, g2):
    """dict k -> P(K=k) for a service at rate mu with m=(m1,m2) waiting."""
    m1, m2 = m
    out = {}
    for k1 in range(m1 + 1):
        for k2 in range(m2 + 1):
            s = F(0)
            for i in range(m1 - k1 + 1):
                for j in range(m2 - k2 + 1):
                    t = F(comb(m1 - k1, i) * comb(m2 - k2, j)) * mu / (mu + (k1 + i) * g1 + (k2 + j) * g2)
                    s += t if (i + j) % 2 == 0 else -t
            out[(k1, k2)] = comb(m1, k1) * comb(m2, k2) * s
    return out


def race(m, mu, g1, g2):
    """Same law by forward propagation of the competing-exponential jump chain."""
    m1, m2 = m
    mass = {m: F(1)}
    out = {}
    # process states in decreasing total
    for tot in range(m1 + m2, -1, -1):
        for k1 in range(min(m1, tot), -1, -1):
            k2 = tot - k1
            if k2 < 0 or k2 > m2:
                continue
            p = mass.pop((k1, k2), None)
            if p is None:
                continue
            rate = mu + k1 * g1 + k2 * g2
            out[(k1, k2)] = out.get((k1, k2), F(0)) + p * mu / rate
            if k1:
                mass[(k1 - 1, k2)] = mass.get((k1 - 1, k2), F(0)) + p * k1 * g1 / rate
            if k2:
                mass[(k1, k2 - 1)] = mass.get((k1, k2 - 1), F(0)) + p * k2 * g2 / rate
    return out


def solve(params, N1, N2, method="race", record=False):
    """Optimal R on box [0..N1]x[0..N2] (downward closed, so exact). Returns (R, Delta, C1, C2)."""
    mu1, mu2, g1, g2, w1, w2 = params
    R = {(0, 0): F(0)}
    C = {1: {}, 2: {}}
    Delta = {}
    lawf = law if method == "law" else race
    order = sorted(((i, j) for i in range(N1 + 1) for j in range(N2 + 1)), key=lambda s: s[0] + s[1])

    def cont(u, m):
        if m not in C[u]:
            mu = mu1 if u == 1 else mu2
            C[u][m] = sum(p * R[k] for k, p in lawf(m, mu, g1, g2).items())
        return C[u][m]

    for m in order:
        if m == (0, 0):
            continue
        cands = []
        if m[0] >= 1:
            cands.append(w1 + cont(1, (m[0] - 1, m[1])))
        if m[1] >= 1:
            cands.append(w2 + cont(2, (m[0], m[1] - 1)))
        if len(cands) == 2:
            Delta[m] = cands[0] - cands[1]
        R[m] = max(cands)
    return R, Delta, C


def solve_strip(params, N, which, method="race"):
    """Strip m1<=1 (which='A', states (i,j), i<=1, j<=N) or m2<=1 (which='B'). Strips are closed under dynamics."""
    if which == "A":
        return solve(params, 1, N, method)
    return solve(params, N, 1, method)


def solve_fast(params, N1, N2):
    """Third method (used for large strips): backward first-step recursion for C_u(m) = E[R(K)]:
       C_u(m) = [mu_u R(m) + m1 g1 C_u(m-e1) + m2 g2 C_u(m-e2)] / (mu_u + m1 g1 + m2 g2).
    Cross-checked against solve(..., 'race'/'law') in check_methods / check_F04 for small boxes."""
    mu1, mu2, g1, g2, w1, w2 = params
    R, C1, C2, Delta = {}, {}, {}, {}
    for tot in range(N1 + N2 + 1):
        cells = [(i, tot - i) for i in range(N1 + 1) if 0 <= tot - i <= N2]
        for (i, j) in cells:
            if (i, j) == (0, 0):
                R[(i, j)] = F(0)
                continue
            a1 = w1 + C1[(i - 1, j)] if i else None
            a2 = w2 + C2[(i, j - 1)] if j else None
            if a1 is not None and a2 is not None:
                Delta[(i, j)] = a1 - a2
                R[(i, j)] = a1 if a1 >= a2 else a2
            else:
                R[(i, j)] = a1 if a1 is not None else a2
        for (i, j) in cells:
            for (C, mu) in ((C1, mu1), (C2, mu2)):
                num = mu * R[(i, j)]
                if i:
                    num += i * g1 * C[(i - 1, j)]
                if j:
                    num += j * g2 * C[(i, j - 1)]
                C[(i, j)] = num / (mu + i * g1 + j * g2)
    return R, Delta, {1: C1, 2: C2}
