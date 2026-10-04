"""Second, independent implementation of exact value iteration for the platelet MDP of
arXiv:2307.09395v2 / github.com/INFORMSJoC/2023.0245 (same model as ../A1_exact_vi, different algorithm):

  the multinomial expectation  E_Y[G(x + Y)],  Y ~ Mult(z, p(z)),  is computed by the recursion
  F_0 = G,  F_j(v) = sum_k p_k(z) F_{j-1}(v + e_k)   (one unit at a time),  Q(x, z) = kappa 1{z>0} + F_z(x, 0)
  on the lattice of post-order vectors v in Z^m_+, sum(v) <= 20 (no enumeration of multinomial outcomes,
  no shared index structures with A1; ranking by sorted mixed-radix codes + binary search).
Cost per Bellman step: O(sum_z sum_{j<=z} |{v: sum v <= 20-j}| * m) -> feasible for m = 8 on one core.
Certification: MacQueen bounds for the weekly operator (discount beta = alpha^7), as in A1.
"""
import math, sys, time, json
import numpy as np
import numba as nb
from math import lgamma

ALPHA = 0.95
CAP = 20
NB_SIZE = [3.497361, 10.985837, 7.183407, 11.064622, 5.930222, 5.473242, 2.193797]
NB_MEAN = [5.660569, 6.922555, 6.504332, 6.165049, 5.816060, 3.326408, 3.426814]


def demand_pmf():
    P = np.zeros((7, CAP + 1))
    for t in range(7):
        n = NB_SIZE[t]; q = n / (n + NB_MEAN[t])
        for k in range(CAP):
            P[t, k] = math.exp(lgamma(k + n) - lgamma(n) - lgamma(k + 1) + n * math.log(q) + k * math.log(1 - q))
        P[t, CAP] = 1.0 - P[t, :CAP].sum()
    return P


def lattice(dim, cap=CAP):
    """all v in Z^dim_+ with sum <= cap, ordered by sum (prefix property); returns array"""
    out = []
    def rec(prefix, left, d):
        if d == 1:
            out.append(prefix + [left]); return
        for a in range(left + 1):
            rec(prefix + [a], left - a, d - 1)
    for s in range(cap + 1):
        rec([], s, dim)
    return np.array(out, dtype=np.int64)


def codes(A):
    return (A * (21 ** np.arange(A.shape[1], dtype=np.int64))).sum(1)


class Lookup:
    def __init__(self, A):
        c = codes(A)
        self.order = np.argsort(c); self.sorted = c[self.order]
    def find(self, A):
        c = codes(A)
        pos = np.searchsorted(self.sorted, c)
        pos = np.minimum(pos, len(self.sorted) - 1)
        ok = self.sorted[pos] == c
        return np.where(ok, self.order[pos], -1)


@nb.njit(cache=True)
def g_kernel(Pd, NS, Uval_sum, U1, h, l, theta, Vnext, out):
    nu = NS.shape[0]
    for i in range(nu):
        S = Uval_sum[i]; acc = 0.0
        for d in range(NS.shape[1]):
            short = d - S if d > S else 0
            hold = S - d if S > d else 0
            exp_ = U1[i] - d if U1[i] > d else 0
            acc += Pd[d] * (h * hold + l * short + theta * exp_ + ALPHA_ * Vnext[NS[i, d]])
        out[i] = acc


ALPHA_ = ALPHA


@nb.njit(cache=True)
def conv_step(F, up, p, n_dom, out):
    m = up.shape[1]
    for i in range(n_dom):
        acc = 0.0
        for k in range(m):
            acc += p[k] * F[up[i, k]]
        out[i] = acc


class PlateletRec:
    def __init__(self, m, c0, c1, cost):
        self.m = m; self.kappa, self.h, self.l, self.theta = cost
        self.c0, self.c1 = c0, c1
        self.Pd = demand_pmf()
        U = lattice(m); self.U = U; self.nu = len(U)        # U[:,k] = units with remaining life k+1
        X = lattice(m - 1); self.X = X; self.nx = len(X)    # X[:,k] = units with remaining life k+1
        Ulk = Lookup(U); Xlk = Lookup(X)
        sums = U.sum(1)
        self.Nsum = np.array([(sums <= s).sum() for s in range(CAP + 1)])   # prefix lengths
        up = np.empty((self.nu, m), dtype=np.int64)
        for k in range(m):
            V2 = U.copy(); V2[:, k] += 1
            up[:, k] = Ulk.find(V2)          # -1 when sum would exceed CAP (never used inside domain)
        self.up = up
        NS = np.empty((self.nu, CAP + 1), dtype=np.int32)
        for d in range(CAP + 1):
            rem = U.copy(); dd = np.full(self.nu, d)
            for k in range(m):
                t = np.minimum(rem[:, k], dd); rem[:, k] -= t; dd -= t
            idx = Xlk.find(rem[:, 1:])
            assert (idx >= 0).all()
            NS[:, d] = idx
        self.NS = NS
        self.Usum = sums.astype(np.int64); self.U1 = U[:, 0].copy()
        XU = np.concatenate([X, np.zeros((self.nx, 1), dtype=np.int64)], 1)
        self.xu = Ulk.find(XU); assert (self.xu >= 0).all()
        self.xsum = X.sum(1)
        self.P = []
        for z in range(CAP + 1):
            e = np.array([math.exp(c0[k] + c1[k] * z) for k in range(m - 1)])
            den = 1.0 + e.sum(); p = np.empty(m); p[1:] = e / den; p[0] = 1.0 - p[1:].sum()
            self.P.append(p)
        self.exog = all(abs(c) == 0 for c in c1)

    def G(self, tau, Vnext):
        out = np.empty(self.nu)
        g_kernel(self.Pd[tau], self.NS, self.Usum, self.U1, float(self.h), float(self.l), float(self.theta), Vnext, out)
        return out

    def Q(self, tau, Vnext):
        g = self.G(tau, Vnext)
        Qm = np.full((self.nx, CAP + 1), np.inf)
        Qm[:, 0] = g[self.xu]
        if self.exog:
            F = g.copy(); buf = np.empty(self.nu)
            p = self.P[0]
            for j in range(1, CAP + 1):
                nd = self.Nsum[CAP - j]
                conv_step(F, self.up, p, nd, buf); F[:nd] = buf[:nd]
                ok = self.xsum <= CAP - j
                Qm[ok, j] = self.kappa + F[self.xu[ok]]
        else:
            buf = np.empty(self.nu)
            for z in range(1, CAP + 1):
                F = g.copy(); p = self.P[z]
                for j in range(1, z + 1):
                    nd = self.Nsum[CAP - j]
                    conv_step(F, self.up, p, nd, buf); F[:nd] = buf[:nd]
                ok = self.xsum <= CAP - z
                Qm[ok, z] = self.kappa + F[self.xu[ok]]
        return Qm

    def bellman(self, tau, Vnext):
        Qm = self.Q(tau, Vnext); a = Qm.argmin(1)
        return Qm[np.arange(self.nx), a], a


def solve(mdp, tol=1e-8, max_weeks=500, verbose=False):
    beta = ALPHA ** 7
    V0 = np.zeros(mdp.nx)
    for it in range(max_weeks):
        nxt = V0; Vs = [None] * 7; pols = [None] * 7
        for tau in range(6, -1, -1):
            Vs[tau], pols[tau] = mdp.bellman(tau, nxt); nxt = Vs[tau]
        diff = Vs[0] - V0
        lo = Vs[0] + beta / (1 - beta) * diff.min(); hi = Vs[0] + beta / (1 - beta) * diff.max()
        if verbose:
            print('week', it, 'span(diff)', diff.max() - diff.min(), 'bound width', (hi - lo).max(), flush=True)
        V0 = Vs[0]
        if (hi - lo).max() < tol and it > 3:
            break
    return dict(lo0=lo, hi0=hi, pol=pols, weeks=it + 1, Vs=Vs, diff=diff)


def x_index(mdp, x_oldest_first):
    return int(Lookup(mdp.X).find(np.array([x_oldest_first]))[0])
