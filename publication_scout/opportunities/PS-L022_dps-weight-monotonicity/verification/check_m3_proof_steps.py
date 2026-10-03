#!/usr/bin/env python3
"""Exact (rational) check of every identity and inequality used in the M = 3 proof draft
(findings/F03_m3-proof-draft/PROOF.md).  Written independently of work/A2_search; it re-derives T and y by its own
Gaussian elimination from the FMI definition (no import from work/).

For random rational instances with mu_1 >= mu_2 >= mu_3 and theta = mu*g non-increasing it checks
  (S1) the theta-form of the T-system and y-system;
  (S2) the 2x2 difference system and its Cramer solution D12, D23, D13;
  (S3) dE/dx_1 = (Delta1*c1 + Delta2*S)/det and dE/dx_2 = K13*D13 + K23*D23, where dE/dx_m is computed
       independently as an exact central difference quotient limit check (sign + magnitude agreement with a tiny
       rational step) AND from the adjoint formula;
  (S4) S >= rho1 rho2 rho3 p12 [p13 p31 (T1+T3) - p21 (p13-p23)(T1+T2)] >= 0;
  (S5) T1 <= T2 <= T3 (ordering lemma);
  (S6) the polynomial identity theta1(theta1+theta2)(theta2+theta3) - theta2(theta1-theta2)(theta1+theta3)
       = theta1^2 theta3 + 2 theta1 theta2^2 + theta2^2 theta3.
Negative controls: instances with theta_2 < theta_3 (outside the hypothesis) must make (S5) or the sign of beta_2
fail for at least some instances, showing the checks are not vacuous.
Prints how many instances were checked.
"""
import random
from fractions import Fraction as Fr

random.seed(31337)


def solve(A, b):
    n = len(A)
    M = [list(map(Fr, A[i])) + [Fr(b[i])] for i in range(n)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def EN_of(lam, mu, g):
    # FMI system written directly from its definition
    n = len(lam)
    A = [[Fr(0)] * n for _ in range(n)]
    for k in range(n):
        for j in range(n):
            c = lam[j] * g[j] / (mu[j] * g[j] + mu[k] * g[k])
            A[k][k] -= c
            A[k][j] -= c
        A[k][k] += 1
    T = solve(A, [1 / m for m in mu])
    return sum(l * t for l, t in zip(lam, T)), T, A


def rnd(lo, hi, den=1000):
    return Fr(random.randint(int(lo * den), int(hi * den)), den)


def instance(theta_ordered=True):
    while True:
        mu = sorted([rnd(0.02, 1.0) for _ in range(3)], reverse=True)
        lam = [rnd(0.001, 0.6) for _ in range(3)]
        rho = sum(l / m for l, m in zip(lam, mu))
        if not rho < 1:
            continue
        g = [rnd(0.001, 1.0) for _ in range(3)]
        th = [m * x for m, x in zip(mu, g)]
        ok = th[0] >= th[1] >= th[2]
        if ok == theta_ordered:
            return lam, mu, g


def check(lam, mu, g, strict=True):
    rho_k = [l / m for l, m in zip(lam, mu)]
    rho = sum(rho_k)
    a = 1 - rho
    th = [m * x for m, x in zip(mu, g)]
    p = [[th[j] / (th[j] + th[k]) for k in range(3)] for j in range(3)]
    q = [[rho_k[k] * p[j][k] for k in range(3)] for j in range(3)]
    EN, T, A = EN_of(lam, mu, g)
    # S1: theta-form of the T system: T_k - sum_j rho_j p_jk (T_k + T_j) = 1/mu_k
    for k in range(3):
        assert T[k] - sum(rho_k[j] * p[j][k] * (T[k] + T[j]) for j in range(3)) == 1 / mu[k]
    # y-system (adjoint) solved independently: A^T w = lam, y = mu w / lam
    w = solve([[A[j][i] for j in range(3)] for i in range(3)], lam)
    y = [mu[k] * w[k] / lam[k] for k in range(3)]
    for j in range(3):
        assert a * y[j] + sum(q[j][k] * (y[j] - y[k]) for k in range(3)) == mu[j]
    # S2: difference system
    al1 = a + q[0][1] + q[1][0] + q[0][2]
    be1 = q[0][2] - q[1][2]
    al2 = a + q[1][2] + q[2][0] + q[2][1]
    be2 = q[1][0] - q[2][0]
    d1, d2 = mu[0] - mu[1], mu[1] - mu[2]
    det = al1 * al2 + be1 * be2
    D12 = (al2 * d1 - be1 * d2) / det
    D23 = (al1 * d2 + be2 * d1) / det
    assert D12 == y[0] - y[1] and D23 == y[1] - y[2]
    D13 = D12 + D23
    assert D13 == ((al2 + be2) * d1 + (al1 - be1) * d2) / det
    # S3: derivative decomposition
    K = [[rho_k[i] * rho_k[j] * p[i][j] * p[j][i] * (T[i] + T[j]) for j in range(3)] for i in range(3)]
    dx1 = K[0][1] * D12 + K[0][2] * D13
    dx2 = K[0][2] * D13 + K[1][2] * D23
    S = K[0][2] * (a + q[0][1] + q[1][0] + q[1][2]) - K[0][1] * (q[0][2] - q[1][2])
    c1 = K[0][1] * al2 + K[0][2] * (al2 + be2)
    assert dx1 == (d1 * c1 + d2 * S) / det
    # independent check of dE/dx_m by an exact difference quotient (step h): sign and 1e-3 relative agreement
    h = Fr(1, 10 ** 7)
    for m, dxm in ((1, dx1), (2, dx2)):
        gp = [g[j] * (1 + h) if j >= m else g[j] for j in range(3)]
        dq = (EN_of(lam, mu, gp)[0] - EN) / h          # ~ dE/dx_m (dx = log(1+h) ~ h)
        if dxm != 0:
            assert abs(dq - dxm) <= Fr(1, 10 ** 3) * abs(dxm) + Fr(1, 10 ** 12), (float(dq), float(dxm))
    if not strict:
        return dict(be1=be1, be2=be2, T=T, dx1=dx1, dx2=dx2, S=S)
    # hypotheses of the proof
    assert be1 >= 0 and be2 >= 0 and det > 0 and al1 - be1 > 0 and al2 + be2 > 0
    # S4: lower bound for S
    lb = rho_k[0] * rho_k[1] * rho_k[2] * p[0][1] * (p[0][2] * p[2][0] * (T[0] + T[2])
                                                     - p[1][0] * (p[0][2] - p[1][2]) * (T[0] + T[1]))
    assert S >= lb >= 0
    # S5: ordering lemma
    assert T[0] <= T[1] <= T[2]
    # S6: polynomial identity
    t1, t2, t3 = th
    assert t1 * (t1 + t2) * (t2 + t3) - t2 * (t1 - t2) * (t1 + t3) == t1 ** 2 * t3 + 2 * t1 * t2 ** 2 + t2 ** 2 * t3
    assert p[0][2] * p[2][0] >= p[1][0] * (p[0][2] - p[1][2])
    # conclusion
    assert D23 >= 0 and D13 >= 0 and S >= 0 and dx1 >= 0 and dx2 >= 0
    return dict(D12=D12)


if __name__ == "__main__":
    n = 0
    n_y_nonmono = 0
    for _ in range(400):
        lam, mu, g = instance(True)
        r = check(lam, mu, g)
        n += 1
        n_y_nonmono += r["D12"] < 0
    # targeted instances in the y-non-monotone regime (mu1 ~ mu2 > mu3, g1 > g2)
    for _ in range(200):
        m3 = rnd(0.05, 0.9)
        mu = [Fr(1), 1 - rnd(0, 0.01, 10 ** 6), m3]
        lam = [rnd(0.001, 0.3), rnd(0.01, 0.5), rnd(0.001, 0.3) * m3]
        if sum(l / m for l, m in zip(lam, mu)) >= 1:
            continue
        g = [Fr(1), rnd(0.001, 0.9), Fr(0)]
        g[2] = g[1] * rnd(0.001, 1.0)
        th = [a * b for a, b in zip(mu, g)]
        if not th[0] >= th[1] >= th[2]:
            continue
        r = check(lam, mu, g)
        n += 1
        n_y_nonmono += r["D12"] < 0
    print(f"M=3 proof steps S1-S6 verified exactly on {n} instances "
          f"({n_y_nonmono} of them with y_1 < y_2, i.e. outside Osipova's sufficient condition)")
    assert n > 0 and n_y_nonmono > 0
    # negative controls: theta_2 < theta_3 (hypothesis violated) -> beta_2 < 0 always, and T2 > T3 sometimes
    viol_beta, viol_T = 0, 0
    nc = 0
    for _ in range(300):
        lam, mu, g = instance(False)
        th = [a * b for a, b in zip(mu, g)]
        if th[1] >= th[2]:
            continue
        r = check(lam, mu, g, strict=False)
        nc += 1
        viol_beta += r["be2"] < 0
        viol_T += r["T"][1] > r["T"][2]
    print(f"negative controls (theta_2 < theta_3): {nc} instances; beta_2 < 0 in {viol_beta}; T_2 > T_3 in {viol_T}")
    assert nc > 0 and viol_beta == nc and viol_T > 0
    print("M3 PROOF-STEP CHECK PASSED")
