"""Exact value iteration for the Abouee-Mehrizi/Mirjalili/Sarhangian platelet MDP
(IJOC 2023.0245; arXiv:2307.09395v2), written from the model definition in the paper
(eqs. (1)-(9), (25), (26)) and the conventions of the authors' public code
(github.com/INFORMSJoC/2023.0245, commit b9c4b01):

  * state (tau, x_{m-1},...,x_1); orders z in {0,...,20 - sum(x)}  (code: orders() = order-up-to <= 20)
  * zero lead time; received units have remaining life k w.p. p_k(z) (multinomial logit, eq. (26))
  * demand D_tau ~ NegBin(n_tau, q_tau) truncated at 20 (P(D=20) = tail mass), eq. (25)
  * OUFO issuing; lost sales; units with remaining life 1 expire at end of period
  * cost = kappa*1{z>0} + h*(S - D)^+ + l*(D - S)^+ + theta*(u_1 - D)^+, S = post-order stock,
    u_1 = units with remaining life 1 after delivery (holding charged on expiring units too, as in the code)
  * alpha = 0.95, infinite-horizon discounted; also 100-period finite horizon from (tau=0, x=0).

Certification: weekly operator W = T_0 T_1 ... T_6 is monotone with W(V + c) = W(V) + beta c,
beta = alpha^7, so MacQueen bounds  V0' + beta/(1-beta) min(V0'-V0) <= V*_0 <= V0' + beta/(1-beta) max(V0'-V0).
A floating-point rounding margin is added (see rounding_margin()).
"""
import itertools, math, sys, time, json
import numpy as np
from scipy.special import gammaln

ALPHA = 0.95
CAP = 20          # max post-order total stock (authors' code) and demand truncation
DMAX = 20
NB_SIZE = [3.497361, 10.985837, 7.183407, 11.064622, 5.930222, 5.473242, 2.193797]
NB_MEAN = [5.660569, 6.922555, 6.504332, 6.165049, 5.816060, 3.326408, 3.426814]


def demand_pmf():
    P = np.zeros((7, DMAX + 1))
    for t in range(7):
        n = NB_SIZE[t]; q = n / (n + NB_MEAN[t])
        k = np.arange(DMAX)
        pk = np.exp(gammaln(k + n) - gammaln(n) - gammaln(k + 1) + n * np.log(q) + k * np.log1p(-q))
        P[t, :DMAX] = pk
        P[t, DMAX] = 1.0 - pk.sum()
    return P


def shelf_probs(m, c0, c1, z):
    """returns array p[0..m-1] = (p_1,...,p_m) for order size z (eq. 26)."""
    e = np.array([math.exp(c0[k] + c1[k] * z) for k in range(m - 1)])   # k=2..m
    den = 1.0 + e.sum()
    p = np.empty(m)
    p[1:] = e / den
    p[0] = 1.0 - p[1:].sum()     # as in authors' code: P1 = 1 - sum
    return p


def compositions(total, parts):
    """all nonnegative integer vectors of length `parts` summing to `total`"""
    if parts == 1:
        return np.array([[total]], dtype=np.int64)
    out = []
    for c in itertools.combinations(range(total + parts - 1), parts - 1):
        prev = -1; v = []
        for b in c:
            v.append(b - prev - 1); prev = b
        v.append(total + parts - 1 - prev - 1)
        out.append(v)
    return np.array(out, dtype=np.int64)


def vectors_upto(cap, dim):
    return np.concatenate([compositions(s, dim) for s in range(cap + 1)], axis=0)


class PlateletMDP:
    """Index conventions: inventory vector x stored as (x_1, ..., x_{m-1}) (oldest first);
    post-order vector u = (u_1, ..., u_m)."""

    def __init__(self, m, c0, c1, cost):
        self.m = m
        self.kappa, self.h, self.l, self.theta = cost
        self.c0, self.c1 = c0, c1
        self.Pd = demand_pmf()
        B = CAP + 1
        # states
        X = vectors_upto(CAP, m - 1)
        self.X = X; self.nx = len(X)
        self.xcode = (X * (B ** np.arange(m - 1))).sum(1)
        xlookup = -np.ones(B ** (m - 1), dtype=np.int64); xlookup[self.xcode] = np.arange(self.nx)
        # post-order vectors
        U = vectors_upto(CAP, m)
        self.U = U; self.nu = len(U)
        ucode = (U * (B ** np.arange(m))).sum(1)
        ulookup = -np.ones(B ** m, dtype=np.int64); ulookup[ucode] = np.arange(self.nu)
        # next state and stage cost for (u, d)
        S = U.sum(1)
        NS = np.empty((self.nu, DMAX + 1), dtype=np.int64)
        C = np.empty((self.nu, DMAX + 1))
        for d in range(DMAX + 1):
            rem = U.copy(); dd = np.full(self.nu, d)
            for k in range(m):            # OUFO: oldest (k=0 -> life 1) first
                take = np.minimum(rem[:, k], dd); rem[:, k] -= take; dd -= take
            expired = rem[:, 0]
            nxt = rem[:, 1:]               # life k+1 -> life k
            NS[:, d] = xlookup[(nxt * (B ** np.arange(m - 1))).sum(1)]
            C[:, d] = self.h * np.maximum(S - d, 0) + self.l * np.maximum(d - S, 0) + self.theta * expired
        assert (NS >= 0).all()
        self.NS, self.C = NS, C
        # (x, z, Y) triples -> u
        segs, uids, wts, segx, segz = [], [], [], [], []
        xs_sum = X.sum(1)
        seg = 0
        self.qindex = []      # (x index, z) for each segment
        for z in range(CAP + 1):
            Y = compositions(z, m)          # Y[:,k] = units with life k+1
            p = shelf_probs(m, c0, c1, z)
            logpmf = (math.lgamma(z + 1) - gammaln(Y + 1).sum(1)
                      + (Y * np.log(np.where(p > 0, p, 1.0))).sum(1))
            w = np.exp(logpmf)
            w[(Y[:, p <= 0] > 0).any(1)] = 0.0
            xi = np.nonzero(xs_sum <= CAP - z)[0]
            # u = (x_1+Y_1, ..., x_{m-1}+Y_{m-1}, Y_m)
            Xa = np.concatenate([X[xi], np.zeros((len(xi), 1), dtype=np.int64)], 1)
            uu = Xa[:, None, :] + Y[None, :, :]
            uc = (uu * (B ** np.arange(m))).sum(2)
            ui = ulookup[uc]
            assert (ui >= 0).all()
            nseg = len(xi)
            segs.append(np.repeat(np.arange(seg, seg + nseg), len(Y)))
            uids.append(ui.ravel()); wts.append(np.tile(w, nseg))
            segx.append(xi); segz.append(np.full(nseg, z))
            seg += nseg
        self.seg = np.concatenate(segs); self.uid = np.concatenate(uids); self.w = np.concatenate(wts)
        self.segx = np.concatenate(segx); self.segz = np.concatenate(segz); self.nseg = seg
        self.npairs = len(self.w)
        self.fixed = self.kappa * (self.segz > 0)

    # ---- operators -------------------------------------------------------
    def G(self, tau, Vnext):
        """expected stage cost + alpha*V(next) for each post-order vector, day tau"""
        return (self.Pd[tau][None, :] * (self.C + ALPHA * Vnext[self.NS])).sum(1)

    def Q(self, tau, Vnext):
        g = self.G(tau, Vnext)
        q = np.bincount(self.seg, weights=self.w * g[self.uid], minlength=self.nseg) + self.fixed
        Qm = np.full((self.nx, CAP + 1), np.inf)
        Qm[self.segx, self.segz] = q
        return Qm

    def bellman(self, tau, Vnext):
        Qm = self.Q(tau, Vnext)
        a = Qm.argmin(1)
        return Qm[np.arange(self.nx), a], a

    def stage_myopic(self, tau):
        return self.Q(tau, np.zeros(self.nx))

    def policy_step(self, tau, Vnext, pol):
        Qm = self.Q(tau, Vnext)
        return Qm[np.arange(self.nx), pol]


def solve(mdp, tol=1e-9, max_weeks=2000, verbose=False):
    beta = ALPHA ** 7
    V0 = np.zeros(mdp.nx)
    hist = []
    for it in range(max_weeks):
        Vs = [None] * 7
        nxt = V0
        pols = [None] * 7
        for tau in range(6, -1, -1):
            Vs[tau], pols[tau] = mdp.bellman(tau, nxt)
            nxt = Vs[tau]
        diff = Vs[0] - V0
        lo = Vs[0] + beta / (1 - beta) * diff.min()
        hi = Vs[0] + beta / (1 - beta) * diff.max()
        hist.append((it, float(diff.min()), float(diff.max())))
        V0old = V0
        V0 = Vs[0]
        if verbose and it % 10 == 0:
            print(it, diff.min(), diff.max(), flush=True)
        if (hi - lo).max() < tol and it > 5:
            break
    # MacQueen-corrected value functions for every weekday: V*_0 = V0old + diff + c, c in beta/(1-beta)[min,max]diff
    # and V*_tau = T_tau...T_6 V*_0 lies within Vs[tau] + alpha^(7-tau) * [min, max](diff + c)  (monotone, shift-equivariant)
    shift_mid = 0.5 * (diff.min() + diff.max()) / (1 - beta)
    Vstar = [Vs[t] + ALPHA ** (7 - t) * shift_mid for t in range(7)]
    return dict(V=Vs, Vstar=Vstar, pol=pols, lo0=lo, hi0=hi, weeks=it + 1, V0old=V0old)


def evaluate_policy(mdp, pols, tol=1e-9, max_weeks=5000):
    """exact (iterative, certified) evaluation of a stationary weekly policy; returns bounds on v^pi_0"""
    beta = ALPHA ** 7
    V0 = np.zeros(mdp.nx)
    for it in range(max_weeks):
        nxt = V0
        Vs = [None] * 7
        for tau in range(6, -1, -1):
            Vs[tau] = mdp.policy_step(tau, nxt, pols[tau]); nxt = Vs[tau]
        diff = Vs[0] - V0
        lo = Vs[0] + beta / (1 - beta) * diff.min(); hi = Vs[0] + beta / (1 - beta) * diff.max()
        V0 = Vs[0]
        if (hi - lo).max() < tol and it > 5:
            break
    return lo, hi, Vs


def finite_horizon(mdp, T=100, pols=None):
    """T-period discounted cost from period 0 (tau = t mod 7), zero terminal value.
    pols=None -> optimal (backward induction); else stationary weekly policy."""
    V = np.zeros(mdp.nx)
    for t in range(T - 1, -1, -1):
        tau = t % 7
        if pols is None:
            V, _ = mdp.bellman(tau, V)
        else:
            V = mdp.policy_step(tau, V, pols[tau])
    return V


def rounding_margin(mdp, Vmax):
    """crude a-priori bound on accumulated float64 rounding error in the computed fixed point:
    each Bellman evaluation sums <= n terms of magnitude <= cmax + alpha*Vmax, relative error
    gamma_n = n u/(1-n u); propagated through the contraction: total <= gamma_n*(cmax+Vmax)/(1-alpha)."""
    u = 2.0 ** -53
    n = (DMAX + 1) * 2 + 2 * max(len(compositions(z, mdp.m)) for z in range(CAP + 1)) + 10
    gam = n * u / (1 - n * u)
    cmax = mdp.kappa + mdp.C.max()
    return gam * (cmax + Vmax) * 4 / (1 - ALPHA)
