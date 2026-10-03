#!/usr/bin/env python3
"""Red-team checks of PROOF.md Steps 1-6 (PS-L022), written 2026-10-03 from the definitions only.
No project code is imported.  Exact rational arithmetic (fractions.Fraction) throughout, except the CTMC check
(float, truncated chain; it validates the FMI system itself).

Independent derivative: forward-mode dual numbers over Fraction.  Scaling the weights of block {m+1..M} by e^x and
differentiating at x = 0 gives g_j -> g_j (1 + eps) for j in the block; Gaussian elimination on dual numbers then gives
the exact derivative of E[N] = sum lambda_k T_k with respect to x_m, with NO use of the adjoint formula.

Usage: python3 redteam_proof_checks.py [n_random_per_M] [seed]
"""
import random
import sys
import itertools
from fractions import Fraction as F

N_RAND = int(sys.argv[1]) if len(sys.argv) > 1 else 150
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 20261003
rng = random.Random(SEED)
COUNT = {}
FAIL = []


def tick(name, ok, info=None):
    COUNT[name] = COUNT.get(name, 0) + 1
    if not ok:
        FAIL.append((name, info))


class D:
    """dual number v + d*eps over Fraction"""
    __slots__ = ("v", "d")

    def __init__(self, v, d=F(0)):
        self.v = F(v)
        self.d = F(d)

    def __add__(s, o):
        o = o if isinstance(o, D) else D(o)
        return D(s.v + o.v, s.d + o.d)
    __radd__ = __add__

    def __sub__(s, o):
        o = o if isinstance(o, D) else D(o)
        return D(s.v - o.v, s.d - o.d)

    def __rsub__(s, o):
        return D(o) - s

    def __mul__(s, o):
        o = o if isinstance(o, D) else D(o)
        return D(s.v * o.v, s.v * o.d + s.d * o.v)
    __rmul__ = __mul__

    def __truediv__(s, o):
        o = o if isinstance(o, D) else D(o)
        return D(s.v / o.v, (s.d * o.v - s.v * o.d) / (o.v * o.v))

    def __rtruediv__(s, o):
        return D(o) / s

    def __neg__(s):
        return D(-s.v, -s.d)


def solve(A, b):
    """Gaussian elimination, generic over Fraction or D (pivot on non-zero value part)."""
    n = len(A)
    A = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = next(r for r in range(c, n) if (A[r][c].v if isinstance(A[r][c], D) else A[r][c]) != 0)
        A[c], A[p] = A[p], A[c]
        for r in range(n):
            if r != c:
                f = A[r][c] / A[c][c]
                if (f.v if isinstance(f, D) else f) == 0 and (not isinstance(f, D) or f.d == 0):
                    continue
                A[r] = [A[r][k] - f * A[c][k] for k in range(n + 1)]
    return [A[i][n] / A[i][i] for i in range(n)]


def fmi_T(lam, mu, g):
    """FMI system exactly as printed (Osipova 2008 eq. (1)):
    T_k (1 - sum_j C_kj) - sum_j C_kj T_j = 1/mu_k,  C_kj = lambda_j g_j/(mu_j g_j + mu_k g_k)."""
    M = len(lam)
    A = [[None] * M for _ in range(M)]
    for k in range(M):
        C = [lam[j] * g[j] / (mu[j] * g[j] + mu[k] * g[k]) for j in range(M)]
        s = sum(C[1:], C[0])
        for j in range(M):
            A[k][j] = -C[j]
        A[k][k] = 1 - s - C[k]
    b = [F(1) / mu[k] for k in range(M)]
    return solve(A, b)


def EN(lam, mu, g):
    T = fmi_T(lam, mu, g)
    return sum((l * t for l, t in zip(lam, T)), F(0) if not isinstance(T[0], D) else D(0))


def dEN_dual(lam, mu, g, m):
    """exact dE[N]/dx_m, x_m scales g_{m+1..M} (1-based m) by e^x"""
    M = len(lam)
    gd = [D(g[j], g[j] if j >= m else 0) for j in range(M)]
    lamd = [D(x) for x in lam]
    mud = [D(x) for x in mu]
    T = fmi_T(lamd, mud, gd)
    s = D(0)
    for l, t in zip(lamd, T):
        s = s + l * t
    return s.d


# ---------------------------------------------------------------- objects of the proof (theta form)
def proof_objects(lam, mu, g):
    M = len(lam)
    rho = [lam[k] / mu[k] for k in range(M)]
    a = 1 - sum(rho)
    th = [mu[k] * g[k] for k in range(M)]
    p = [[th[j] / (th[j] + th[k]) for k in range(M)] for j in range(M)]
    q = [[rho[k] * p[j][k] if j != k else F(0) for k in range(M)] for j in range(M)]
    return rho, a, th, p, q


def adjoint_y(lam, mu, g):
    """y_k = mu_k w_k/lambda_k with A^T w = lambda, A the FMI matrix in original form"""
    M = len(lam)
    A = [[None] * M for _ in range(M)]
    for k in range(M):
        C = [lam[j] * g[j] / (mu[j] * g[j] + mu[k] * g[k]) for j in range(M)]
        for j in range(M):
            A[k][j] = -C[j]
        A[k][k] = 1 - sum(C) - C[k]
    AT = [[A[j][i] for j in range(M)] for i in range(M)]
    w = solve(AT, list(lam))
    return [mu[k] * w[k] / lam[k] for k in range(M)]


def theta_y(lam, mu, g):
    """y solving (3): a y_j + sum_k q_jk (y_j - y_k) = mu_j"""
    rho, a, th, p, q = proof_objects(lam, mu, g)
    M = len(lam)
    A = [[(a + sum(q[j]) if i == j else -q[j][i]) for i in range(M)] for j in range(M)]
    return solve(A, list(mu))


def adjoint_formula(lam, mu, g, m, T, y):
    rho, a, th, p, q = proof_objects(lam, mu, g)
    M = len(lam)
    return sum((q[i][j] * q[j][i] * (T[i] + T[j]) * (y[i] - y[j]) for i in range(m) for j in range(m, M)), F(0))


# ---------------------------------------------------------------- instance generators
def rand_frac(lo, hi, den=97):
    return lo + (hi - lo) * F(rng.randint(0, den), den)


def instance(M, kind):
    # mu non-increasing
    if kind == "equal_mu":
        mu = [F(1)] * M
    elif kind == "some_equal_mu":
        base = sorted([rand_frac(F(1, 10), F(3)) for _ in range(M)], reverse=True)
        i = rng.randrange(M - 1)
        base[i + 1] = base[i]
        mu = base
    elif kind == "close_mu":
        mu = [F(1) - F(k, 10 ** 6) * rng.randint(0, 3) for k in range(M)]
        mu = sorted(mu, reverse=True)
    else:
        mu = sorted([rand_frac(F(1, 20), F(5)) for _ in range(M)], reverse=True)
    if kind == "rho_near_1":
        target = 1 - F(1, 10 ** rng.choice([4, 6, 9]))
    elif kind == "rho_small":
        target = F(1, 10 ** rng.choice([3, 6]))
    else:
        target = rand_frac(F(1, 20), F(99, 100))
    sh = [F(rng.randint(1, 20)) for _ in range(M)]
    if rng.random() < 0.2:
        sh[rng.randrange(M)] = F(1, 10 ** 6)
    tot = sum(sh)
    rho = [target * s / tot for s in sh]
    lam = [rho[k] * mu[k] for k in range(M)]
    return lam, mu


def ratio_choice(kind):
    if kind == "ratio_extreme":
        return rng.choice([F(1), F(1, 10 ** 9), F(1, 10 ** 4), F(1) - F(1, 10 ** 6)])
    return rng.choice([F(1), F(1, 2), F(1, 100), rand_frac(F(0), F(1)) or F(1, 97)])


def weights_in_gbox(M, kind):
    g = [F(1)]
    for _ in range(M - 1):
        g.append(g[-1] * ratio_choice(kind))
    return g


def weights_in_thetabox(M, mu, kind):
    """theta = mu g non-increasing, g not necessarily ordered"""
    th = [F(1)]
    for _ in range(M - 1):
        th.append(th[-1] * ratio_choice(kind))
    return [th[k] / mu[k] for k in range(M)]


# ---------------------------------------------------------------- CTMC (float) check of the FMI system itself
def ctmc_check(lam, mu, g, Nmax):
    """truncated CTMC on (n_1..n_M), n_k <= Nmax, power-iteration-free: Gauss-Seidel on balance equations"""
    lam = [float(x) for x in lam]
    mu = [float(x) for x in mu]
    g = [float(x) for x in g]
    M = len(lam)
    states = list(itertools.product(range(Nmax + 1), repeat=M))
    idx = {s: i for i, s in enumerate(states)}
    out = [[] for _ in states]   # transitions (target, rate)
    for s in states:
        i = idx[s]
        for k in range(M):
            if s[k] < Nmax:
                t = list(s); t[k] += 1
                out[i].append((idx[tuple(t)], lam[k]))
        den = sum(g[j] * s[j] for j in range(M))
        if den > 0:
            for k in range(M):
                if s[k] > 0:
                    t = list(s); t[k] -= 1
                    out[i].append((idx[tuple(t)], mu[k] * g[k] * s[k] / den))
    inc = [[] for _ in states]
    tot = [0.0] * len(states)
    for i, lst in enumerate(out):
        for j, r in lst:
            inc[j].append((i, r)); tot[i] += r
    pi = [1.0 / len(states)] * len(states)
    for it in range(3000):
        old = pi[:]
        for j in range(len(states)):
            pi[j] = sum(pi[i] * r for i, r in inc[j]) / tot[j]
        z = sum(pi); pi = [x / z for x in pi]
        if max(abs(x - y) for x, y in zip(pi, old)) < 1e-15:
            break
    EN_k = [sum(pi[i] * s[k] for i, s in enumerate(states)) for k in range(M)]
    edge = sum(pi[i] for i, s in enumerate(states) if max(s) == Nmax)
    return EN_k, edge


def main():
    print(f"seed={SEED} n_random_per_M={N_RAND}")
    # ---- Step 1: FMI vs CTMC (float, small M) ----
    for (lam, mu, g, Nm) in [
        ([F(1, 5), F(1, 5)], [F(1), F(1, 2)], [F(1), F(1, 3)], 60),
        ([F(3, 10), F(1, 10)], [F(2), F(1, 2)], [F(1, 4), F(1)], 60),     # unordered weights also
        ([F(1, 20), F(1, 20), F(1, 20)], [F(1), F(1, 2), F(1, 3)], [F(1), F(1, 2), F(1, 5)], 18),
        ([F(1, 5), F(1, 10), F(1, 20)], [F(3), F(1), F(1, 2)], [F(1), F(1), F(1, 10)], 18),
    ]:
        T = fmi_T(lam, mu, g)
        ENk_fmi = [float(lam[k] * T[k]) for k in range(len(lam))]
        ENk, edge = ctmc_check(lam, mu, g, Nm)
        err = max(abs(x - y) / abs(y) for x, y in zip(ENk, ENk_fmi))
        print(f"  CTMC M={len(lam)} rho={float(sum(l/m for l, m in zip(lam, mu))):.3f} edge_mass={edge:.1e} "
              f"rel_err={err:.2e}")
        tick("S1_ctmc_vs_fmi", err < 1e-6 and edge < 1e-8, (lam, mu, g, err, edge))
    # PS closed form: equal weights -> E[N] = rho/(1-rho)? (only for equal mu) ; equal mu -> rho/(1-rho) for all g
    kinds = ["generic", "equal_mu", "some_equal_mu", "close_mu", "rho_near_1", "rho_small", "ratio_extreme"]
    for M in (2, 3, 4):
        for it in range(N_RAND):
            kind = kinds[it % len(kinds)]
            lam, mu = instance(M, kind)
            rkind = "ratio_extreme" if kind == "ratio_extreme" or rng.random() < 0.3 else "generic"
            g = weights_in_gbox(M, rkind) if rng.random() < 0.6 else weights_in_thetabox(M, mu, rkind)
            rho, a, th, p, q = proof_objects(lam, mu, g)
            assert a > 0 and all(th[k] >= th[k + 1] for k in range(M - 1))
            T = fmi_T(lam, mu, g)
            tick("S1_T_positive", all(t > 0 for t in T), (lam, mu, g))
            # Step 1 theta-form (1) equals original form
            for k in range(M):
                lhs = T[k] - sum(rho[j] * p[j][k] * (T[k] + T[j]) for j in range(M))
                tick("S1_theta_form", lhs == 1 / mu[k], (lam, mu, g, k))
            if kind == "equal_mu":
                tick("S1_equal_mu_rho_over_a", sum(l * t for l, t in zip(lam, T)) == (1 - a) / a)
            # Step 3: y from adjoint == y from (3); derivative formula == dual-number derivative
            y1 = adjoint_y(lam, mu, g)
            y2 = theta_y(lam, mu, g)
            if any(y2[k] < y2[k + 1] for k in range(M - 1)):
                COUNT[f"INFO_y_nonmonotone_instances_M{M}"] = COUNT.get(f"INFO_y_nonmonotone_instances_M{M}", 0) + 1
            tick("S3_y_adjoint_eq_theta_system", y1 == y2, (lam, mu, g))
            for m in range(1, M):
                dd = dEN_dual(lam, mu, g, m)
                af = adjoint_formula(lam, mu, g, m, T, y2)
                tick("S3_adjoint_formula_eq_dual_derivative", dd == af, (lam, mu, g, m, dd, af))
                # the claim itself: derivative >= 0 on theta-box
                tick("S2_derivative_nonneg_on_thetabox", dd >= 0, (lam, mu, g, m, float(dd)))
                # finite-difference sign cross-check (direction convention): E[N] at x_m = +h vs 0
                if it % 10 == 0:
                    h = F(1, 10 ** 8)
                    gp = [g[j] * (1 + h) if j >= m else g[j] for j in range(M)]
                    fd = (EN(lam, mu, gp) - EN(lam, mu, g)) / h   # derivative wrt log(1+h)~h
                    ok = (abs(fd - dd) <= F(1, 10 ** 5) * (abs(dd) + 1))
                    tick("S3_finite_difference_matches", ok, (lam, mu, g, m, float(fd), float(dd)))
            # Step 4: Lemma 5 ordering (mu and theta ordered)
            tick("S4_T_nondecreasing", all(T[k] <= T[k + 1] for k in range(M - 1)), (lam, mu, g, T))
            # reversibility remark
            pi = [rho[k] / th[k] for k in range(M)]
            tick("S3_reversibility", all(pi[j] * q[j][k] == pi[k] * q[k][j] for j in range(M) for k in range(M)))
            if M == 3:
                step56(lam, mu, g, T, y2)
            if M >= 3:
                f04_decomposition(lam, mu, g, T)
        # Step 2 (global): random pairs alpha <= beta (coordinatewise in x) inside theta-box -> E[N] order
        for it in range(N_RAND):
            kind = kinds[it % len(kinds)]
            lam, mu = instance(M, kind)
            rkind = "ratio_extreme" if rng.random() < 0.3 else "generic"
            # construct beta in theta-box, then alpha = beta with some coordinates decreased
            gb = weights_in_thetabox(M, mu, rkind) if rng.random() < 0.5 else weights_in_gbox(M, rkind)
            xb = [gb[i + 1] / gb[i] for i in range(M - 1)]  # ratios
            xa = [r * rng.choice([F(1), F(1, 2), F(1, 10), F(1, 1000)]) for r in xb]
            ga = [F(1)]
            for r in xa:
                ga.append(ga[-1] * r)
            Ea, Eb = EN(lam, mu, ga), EN(lam, mu, gb)
            tick("S2_global_pair_order", Ea <= Eb, (lam, mu, ga, gb, float(Ea - Eb)))
            # theta-box intermediate chain points stay in theta box
            for i in range(M):
                z = xb[:i] + xa[i:]
                gz = [F(1)]
                for r in z:
                    gz.append(gz[-1] * r)
                thz = [mu[k] * gz[k] for k in range(M)]
                tick("S2_chain_point_in_thetabox", all(thz[k] >= thz[k + 1] for k in range(M - 1)))
        print(f"  M={M} done; counts so far: {sum(COUNT.values())}", flush=True)
    negative_controls()
    print("\nCOUNTS (objects checked per test):")
    for k, v in sorted(COUNT.items()):
        print(f"  {k}: {v}")
    print(f"FAILURES: {len(FAIL)}")
    for f in FAIL[:20]:
        print("  ", f[0], [str(x) for x in (f[1] if isinstance(f[1], tuple) else [f[1]])][:6])
    print("ALL PASSED" if not FAIL else "SOME CHECKS FAILED")


def step56(lam, mu, g, T, y):
    rho, a, th, p, q = proof_objects(lam, mu, g)
    D12, D23 = y[0] - y[1], y[1] - y[2]
    D1, D2 = mu[0] - mu[1], mu[1] - mu[2]
    al1 = a + q[0][1] + q[1][0] + q[0][2]
    al2 = a + q[1][2] + q[2][0] + q[2][1]
    be1 = q[0][2] - q[1][2]
    be2 = q[1][0] - q[2][0]
    tick("S5_beta_nonneg", be1 >= 0 and be2 >= 0)
    tick("S5_beta1_formula", be1 == rho[2] * (p[0][2] - p[1][2]))
    tick("S5_beta2_formula", be2 == rho[0] * (p[1][0] - p[2][0]))
    tick("S5_eq1", al1 * D12 + be1 * D23 == D1)
    tick("S5_eq2", -be2 * D12 + al2 * D23 == D2)
    det = al1 * al2 + be1 * be2
    tick("S5_cramer_D12", D12 == (al2 * D1 - be1 * D2) / det)
    tick("S5_cramer_D23", D23 == (al1 * D2 + be2 * D1) / det and D23 >= 0)
    tick("S5_D13", D12 + D23 == ((al2 + be2) * D1 + (al1 - be1) * D2) / det and D12 + D23 >= 0)
    tick("S5_al2_plus_be2", al2 + be2 == a + q[1][0] + q[1][2] + q[2][1])
    tick("S5_al1_minus_be1", al1 - be1 == a + q[0][1] + q[1][0] + q[1][2])
    K = lambda i, j: q[i][j] * q[j][i] * (T[i] + T[j])
    d1 = K(0, 1) * D12 + K(0, 2) * (D12 + D23)
    d2 = K(0, 2) * (D12 + D23) + K(1, 2) * D23
    tick("S6_cut2_nonneg", d2 >= 0)
    Sv = K(0, 2) * (a + q[0][1] + q[1][0] + q[1][2]) - K(0, 1) * (q[0][2] - q[1][2])
    tick("S6_cut1_decomposition", det * d1 == D1 * (K(0, 1) * al2 + K(0, 2) * (al2 + be2)) + D2 * Sv)
    lower = K(0, 2) * q[0][1] - K(0, 1) * be1
    tick("S6_S_ge_lower", Sv >= lower)
    tick("S6_lower_factorised", lower == rho[0] * rho[1] * rho[2] * p[0][1] *
         (p[0][2] * p[2][0] * (T[0] + T[2]) - p[1][0] * (p[0][2] - p[1][2]) * (T[0] + T[1])))
    tick("S6_p_inequality", p[0][2] * p[2][0] >= p[1][0] * (p[0][2] - p[1][2]))
    t1, t2, t3 = th
    tick("S6_poly_identity", t1 * (t1 + t2) * (t2 + t3) - t2 * (t1 - t2) * (t1 + t3)
         == t1 * t1 * t3 + 2 * t1 * t2 * t2 + t2 * t2 * t3)
    tick("S6_S_nonneg", Sv >= 0)
    tick("S6_cut1_nonneg", d1 >= 0)


def f04_decomposition(lam, mu, g, T):
    """F04/F06: dE/dx_m = sum_l Delta_l C_{m,l}, and every T-part C^w_{m,l} >= 0"""
    rho, a, th, p, q = proof_objects(lam, mu, g)
    M = len(lam)
    A = [[(a + sum(q[j]) if i == j else -q[j][i]) for i in range(M)] for j in range(M)]
    hs = {l: solve(A, [F(1) if k < l else F(0) for k in range(M)]) for l in range(1, M)}
    for m in range(1, M):
        tot = F(0)
        for l in range(1, M):
            h = hs[l]
            C = sum((q[i][j] * q[j][i] * (T[i] + T[j]) * (h[i] - h[j]) for i in range(m) for j in range(m, M)), F(0))
            tot += (mu[l - 1] - mu[l]) * C
            for s in range(1, M + 1):
                w = [1 if k + 1 >= s else 0 for k in range(M)]
                Cw = sum((q[i][j] * q[j][i] * (w[i] + w[j]) * (h[i] - h[j]) for i in range(m) for j in range(m, M)), F(0))
                tick(f"F04_Tpart_nonneg_M{M}", Cw >= 0, (lam, mu, g, m, l, s, float(Cw)))
        y = theta_y(lam, mu, g)
        tick(f"F04_decomposition_M{M}", tot == adjoint_formula(lam, mu, g, m, T, y))


def negative_controls():
    """Hypotheses matter: mu increasing or theta unordered should be able to give negative derivatives;
    if no control ever fails the claims, the test harness might be vacuous."""
    found = {"mu_increasing": 0, "theta_unordered_T_order_fails": 0, "theta_unordered_beta_neg": 0}
    for it in range(200):
        M = 3
        lam, mu = instance(M, "generic")
        mu_inc = sorted(mu)
        lam_inc = [lam[k] / mu[k] * mu_inc[k] for k in range(M)]
        g = weights_in_gbox(M, "generic")
        if mu_inc[0] != mu_inc[-1]:
            for m in (1, 2):
                if dEN_dual(lam_inc, mu_inc, g, m) < 0:
                    found["mu_increasing"] += 1
                    break
        g2 = [F(1), F(rng.randint(2, 50)), F(rng.randint(1, 50))]   # theta_2 > theta_1 likely
        rho, a, th, p, q = proof_objects(lam, mu, g2)
        T = fmi_T(lam, mu, g2)
        if th[0] < th[1] and not all(T[k] <= T[k + 1] for k in range(2)):
            found["theta_unordered_T_order_fails"] += 1
        if q[0][2] - q[1][2] < 0:
            found["theta_unordered_beta_neg"] += 1
        COUNT["NEG_controls"] = COUNT.get("NEG_controls", 0) + 1
    print(f"  negative controls (200 M=3 instances each): {found}")


if __name__ == "__main__":
    main()
