"""A2: exact (rational) policy iteration on the truncated chain, using python-flint fmpq_mat.

Starts from the floating-point optimal policy of A1 (or any policy), evaluates it exactly, performs exact policy
improvement until no state can be strictly improved, and returns exact Delta(x) = D1(x) - D2(x) for every state.
Average cost: unknowns (g, w) with w(0,0) = 0.  Discounted: v = (alpha I - Q_pi)^{-1} c.
"""
import sys, json
from fractions import Fraction as F
import flint
sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/A1_float_policy_iteration")
import numpy as np
from mdp import solve as float_solve

KEYS = ("lam1", "lam2", "mu1", "mu2", "b1", "b2", "h1", "h2", "K1", "K2", "p")


def transitions(par, L, rule):
    """Exact transition lists: T[act][i] = list of (j, rate) with j != i; cost c[i]."""
    P = {k: F(par[k]) for k in KEYS}
    idx = lambda a, b: a * (L + 1) + b
    n = (L + 1) ** 2
    T = {1: [[] for _ in range(n)], 2: [[] for _ in range(n)]}
    c = [F(0)] * n
    for x1 in range(L + 1):
        for x2 in range(L + 1):
            i = idx(x1, x2)
            c[i] = (P["h1"] + P["b1"] * P["K1"]) * x1 + (P["h2"] + P["b2"] * P["K2"]) * x2
            if rule == "block":
                l1 = P["lam1"] if x1 < L else F(0)
                l2 = P["lam2"] if x2 < L else F(0)
                pe = P["p"] if x2 < L else F(0)
            else:  # srt
                l1 = P["lam1"] * (1 - F(x1, L)); l2 = P["lam2"] * (1 - F(x2, L)); pe = P["p"] * (1 - F(x2, L))
            common = []
            if l1: common.append((idx(x1 + 1, x2), l1))
            if l2: common.append((idx(x1, x2 + 1), l2))
            if x1: common.append((idx(x1 - 1, x2), x1 * P["b1"]))
            if x2: common.append((idx(x1, x2 - 1), x2 * P["b2"]))
            t1 = list(common); t2 = list(common)
            if x1:
                if pe: t1.append((idx(x1 - 1, x2 + 1), P["mu1"] * pe))
                if pe != 1: t1.append((idx(x1 - 1, x2), P["mu1"] * (1 - pe)))
            if x2:
                t2.append((idx(x1, x2 - 1), P["mu2"]))
            T[1][i] = t1; T[2][i] = t2
    return T, c


def drift(T, f, i):
    return sum(r * (f[j] - f[i]) for j, r in T[i])


def evaluate(T, c, pol, alpha):
    n = len(c)
    A = flint.fmpq_mat(n, n)
    rhs = flint.fmpq_mat(n, 1)
    for i in range(n):
        tr = T[pol[i]][i]
        out = sum(r for _, r in tr)
        if alpha is None:
            # equation: sum r (w_j - w_i) - g = -c_i ; column 0 holds g (w_0 = 0)
            for j, r in tr:
                if j != 0:
                    A[i, j] += flint.fmpq(r.numerator, r.denominator)
            if i != 0:
                A[i, i] -= flint.fmpq(out.numerator, out.denominator)
            A[i, 0] += -1
            rhs[i, 0] = flint.fmpq(-c[i].numerator, c[i].denominator)
        else:
            # (alpha + out) v_i - sum r v_j = c_i
            a = alpha + out
            A[i, i] += flint.fmpq(a.numerator, a.denominator)
            for j, r in tr:
                A[i, j] -= flint.fmpq(r.numerator, r.denominator)
            rhs[i, 0] = flint.fmpq(c[i].numerator, c[i].denominator)
    sol = A.solve(rhs)
    vals = [F(int(sol[i, 0].p), int(sol[i, 0].q)) for i in range(n)]
    if alpha is None:
        g = vals[0]; w = vals[:]; w[0] = F(0)
        return g, w
    return None, vals


def exact_pi(par, L, rule="block", alpha=None, pol=None, maxit=20):
    T, c = transitions(par, L, rule)
    n = len(c)
    if pol is None:
        fr = float_solve({k: float(F(par[k])) for k in KEYS}, L, rule=rule,
                         alpha=None if alpha is None else float(alpha))
        pol = [int(a) for a in fr["pol"]]
    for it in range(maxit):
        g, f = evaluate(T, c, pol, alpha)
        d1 = [drift(T[1], f, i) for i in range(n)]
        d2 = [drift(T[2], f, i) for i in range(n)]
        changed = 0
        for i in range(n):
            cur = d1[i] if pol[i] == 1 else d2[i]
            best = min(d1[i], d2[i])
            if best < cur:
                pol[i] = 1 if d1[i] < d2[i] else 2; changed += 1
        if not changed:
            return dict(g=g, f=f, pol=pol, d1=d1, d2=d2, L=L, rule=rule, alpha=alpha, exact_iterations=it + 1)
    raise RuntimeError("exact PI did not terminate")


def delta(res, a, b):
    L = res["L"]; i = a * (L + 1) + b
    return res["d1"][i] - res["d2"][i]


def strict_violations(res, M):
    v1, v2 = [], []
    for a in range(1, M + 1):
        for b in range(1, M + 1):
            if delta(res, a, b) < 0 < delta(res, a + 1, b): v1.append((a, b))
            if delta(res, a, b) > 0 > delta(res, a, b + 1): v2.append((a, b))
    return v1, v2
