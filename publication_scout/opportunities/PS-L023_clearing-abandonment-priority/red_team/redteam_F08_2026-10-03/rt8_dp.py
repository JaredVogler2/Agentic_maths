"""Red-team F08 (2026-10-03): independent exact DP for the CGL clearing model, written from deep_dive.md s1 only.
No project code imported.

Model: state m=(m1,m2) jobs waiting at a decision epoch (time 0 / service completions). Choose a waiting type u,
earn w_u at service start, service ~ Exp(mu_u); while in service every waiting type-i job abandons at rate g_i.
R(m) = max_{u: m_u>=1} [ w_u + G_u(m - e_u) ],  G_u(k) = E[R(K_end) | service of type u in progress, k waiting].
Method 1 (first step / competing exponentials):
  G_u(k) = [mu_u R(k) + k1 g1 G_u(k-e1) + k2 g2 G_u(k-e2)] / (mu_u + k1 g1 + k2 g2),  G_u(0,0) = R(0,0) = 0.
Method 2 (closed-form transition law, only valid for g1 = g2 = g): total survivors S of m=m1+m2 waiting jobs at
  the end of an Exp(mu) service: P(S=s) = c * m!/s! / prod_{i=s}^{m} (i+c), c = mu/g (Beta integral), and the
  surviving set is a uniformly random s-subset (exchangeability) -> hypergeometric split.
Delta(m) = [w1 + G_1(m-e1)] - [w2 + G_2(m-e2)] for m1,m2 >= 1.
"""
from fractions import Fraction as Fr
from math import comb


def dp_first_step(w1, w2, mu1, mu2, g1, g2, N1, N2):
    R, G1, G2, Dl = {}, {}, {}, {}
    for k1 in range(N1 + 1):
        for k2 in range(N2 + 1):
            if k1 == 0 and k2 == 0:
                R[(0, 0)] = Fr(0)
            else:
                opts = []
                if k1 >= 1:
                    v1 = w1 + G1[(k1 - 1, k2)]; opts.append(v1)
                if k2 >= 1:
                    v2 = w2 + G2[(k1, k2 - 1)]; opts.append(v2)
                R[(k1, k2)] = max(opts)
                if k1 >= 1 and k2 >= 1:
                    Dl[(k1, k2)] = v1 - v2
            for (G, mu) in ((G1, mu1), (G2, mu2)):
                num = mu * R[(k1, k2)]
                den = mu + k1 * g1 + k2 * g2
                if k1: num += k1 * g1 * G[(k1 - 1, k2)]
                if k2: num += k2 * g2 * G[(k1, k2 - 1)]
                G[(k1, k2)] = num / den
    return R, Dl


def survivors_law(m, c):
    """P(S=s), s=0..m, for m waiting jobs with common abandonment rate, service rate/abandon rate = c."""
    out = []
    for s in range(m + 1):
        p = c
        for i in range(s + 1, m + 1):
            p *= i
        for i in range(s, m + 1):
            p /= (i + c)
        out.append(Fr(p))
    return out


def dp_closed_law(w1, w2, mu1, mu2, g, N1, N2):
    R, Dl = {(0, 0): Fr(0)}, {}
    states = sorted(((k1, k2) for k1 in range(N1 + 1) for k2 in range(N2 + 1)), key=lambda t: t[0] + t[1])

    def C(k, mu):  # E R(K) after a type-u service started with k waiting
        k1, k2 = k
        m = k1 + k2
        law = survivors_law(m, Fr(mu) / g)
        tot = Fr(0)
        for s in range(m + 1):
            if law[s] == 0: continue
            for j1 in range(max(0, s - k2), min(k1, s) + 1):
                hp = Fr(comb(k1, j1) * comb(k2, s - j1), comb(m, s))
                tot += law[s] * hp * R[(j1, s - j1)]
        return tot
    for k in states:
        if k == (0, 0): continue
        k1, k2 = k
        opts = []
        if k1: v1 = w1 + C((k1 - 1, k2), mu1); opts.append(v1)
        if k2: v2 = w2 + C((k1, k2 - 1), mu2); opts.append(v2)
        R[k] = max(opts)
        if k1 and k2: Dl[k] = v1 - v2
    return R, Dl


def XZ_seq(a, b, N):
    """F08's sequences, re-implemented from the FINDING.md claim text (gamma normalised to 1)."""
    L = [Fr(0)]; U = [None, Fr(0)]
    for n in range(1, N + 1):
        L.append(Fr(n) * (L[n - 1] + b / (b + n - 1)) / (n + a))
    for n in range(2, N + 1):
        U.append(((n - 1) * U[n - 1] + b * L[n - 1]) / (n + b))
    X = [None] + [(b + 1) * (L[n] - U[n]) for n in range(1, N + 1)]
    return L, U, X
