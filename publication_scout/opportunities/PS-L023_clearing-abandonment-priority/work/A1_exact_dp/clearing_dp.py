#!/usr/bin/env python3
"""Exact dynamic program for the Chen-Gayon-Lemaire (OR 2023) two-type clearing system.

Model (quoted from the HAL author version hal-03824928, Sections 1 and 3):
  * n_i jobs of type i = 1, 2 are present at time 0; there are no arrivals;
  * lifetime D_i ~ Exp(gamma_i); a job abandons if its waiting time in the queue exceeds its lifetime,
    and it can NOT abandon once in service;
  * service time X_i ~ Exp(mu_i) (Section 3, heterogeneous exponential service);
  * reward w_i is earned when a type-i job is taken into service;
  * non-preemptive, non-idling; decision epochs are time 0 and service completion instants;
  * objective: maximise the expected total reward.

Recursion used here (competing exponentials; first-step analysis inside one service period).
  R(m)    = optimal value at a decision epoch with m = (m1, m2) jobs waiting and the server free;
  W_u(m)  = optimal value when a type-u job has just entered service and m jobs are waiting.
  R(0,0) = 0,   R(m) = max_{u: m_u > 0} { w_u + W_u(m - e_u) },
  W_u(m) = [ mu_u R(m) + m1 g1 W_u(m - e1) + m2 g2 W_u(m - e2) ] / (mu_u + m1 g1 + m2 g2),  W_u(0,0) = 0.
This is the paper's optimality equation (1) with R(n, u) = W_u(n): during a type-u service the waiting jobs
abandon independently at rates g_i (memoryless lifetimes) until the service completes at rate mu_u.

Delta(m) = [w1 + W1(m - e1)] - [w2 + W2(m - e2)] for m1, m2 >= 1.
  SP1 is optimal for every initial state in a downward-closed box B  <=>  Delta(m) >= 0 for all m in B
  with m1, m2 >= 1.  If Delta(m) < 0 then SP1 is strictly suboptimal from the initial state m.

Three arithmetic back-ends share this one recursion:
  * 'exact'  : gmpy2.mpq rationals (used for every certificate);
  * 'arb'    : python-flint arb balls (rigorous enclosures; a sign is certified only if 0 is excluded);
  * 'float'  : numpy float64, vectorised over many parameter points (screening only, never a result).
"""
import numpy as np

try:
    import gmpy2
    from gmpy2 import mpq
except ImportError:  # pragma: no cover
    from fractions import Fraction as mpq  # slower fallback

PARAM_NAMES = ("mu1", "mu2", "g1", "g2", "w1", "w2")


def to_q(x):
    """Exact rational from int / str ('7146/10000', '0.7146') / Fraction / mpq."""
    if isinstance(x, str):
        if "/" in x:
            a, b = x.split("/")
            return mpq(int(a), int(b))
        if "." in x:
            ip, fp = x.split(".")
            sign = -1 if ip.startswith("-") else 1
            ip = ip.lstrip("-") or "0"
            return sign * mpq(int(ip + fp), 10 ** len(fp))
        return mpq(int(x))
    return mpq(x)


def cond_C(p):
    """The conditions (C) of Chen-Gayon-Lemaire Section 3, evaluated exactly.
    Returns (c1, c2, margin1, margin2) with
      c1: w1 mu1 >= w2 mu2                                 ("many jobs in the system")
      c2: w1 g1/(mu2+g1) >= w2 g2/(mu1+g2)                 ("two jobs in the system")
    margins are the exact differences (lhs - rhs)."""
    mu1, mu2, g1, g2, w1, w2 = (to_q(v) for v in p)
    m1 = w1 * mu1 - w2 * mu2
    m2 = w1 * g1 / (mu2 + g1) - w2 * g2 / (mu1 + g2)
    return (m1 >= 0, m2 >= 0, m1, m2)


def solve_exact(p, N1, N2, want_values=False):
    """Exact optimal DP on the box [0..N1] x [0..N2].
    Returns dict with Delta (dict (m1,m2)->mpq for m1,m2>=1), and optionally R, W1, W2 arrays."""
    mu1, mu2, g1, g2, w1, w2 = (to_q(v) for v in p)
    zero = mpq(0)
    R = [[None] * (N2 + 1) for _ in range(N1 + 1)]
    W1 = [[None] * (N2 + 1) for _ in range(N1 + 1)]
    W2 = [[None] * (N2 + 1) for _ in range(N1 + 1)]
    R[0][0] = zero
    W1[0][0] = zero
    W2[0][0] = zero
    Delta = {}
    for s in range(1, N1 + N2 + 1):
        lo, hi = max(0, s - N2), min(N1, s)
        for m1 in range(lo, hi + 1):
            m2 = s - m1
            a1 = w1 + W1[m1 - 1][m2] if m1 > 0 else None
            a2 = w2 + W2[m1][m2 - 1] if m2 > 0 else None
            if a1 is None:
                R[m1][m2] = a2
            elif a2 is None:
                R[m1][m2] = a1
            else:
                d = a1 - a2
                Delta[(m1, m2)] = d
                R[m1][m2] = a1 if d >= 0 else a2
        for m1 in range(lo, hi + 1):
            m2 = s - m1
            r = R[m1][m2]
            for (W, mu) in ((W1, mu1), (W2, mu2)):
                num = mu * r
                if m1 > 0:
                    num += m1 * g1 * W[m1 - 1][m2]
                if m2 > 0:
                    num += m2 * g2 * W[m1][m2 - 1]
                W[m1][m2] = num / (mu + m1 * g1 + m2 * g2)
    out = {"Delta": Delta}
    if want_values:
        out.update(R=R, W1=W1, W2=W2)
    return out


def solve_arb(p, N1, N2, prec=128):
    """Same recursion in rigorous ball arithmetic (python-flint arb). Returns Delta dict of arb balls.
    Max of two balls: if the order is certain take that ball, else take the union (rigorous)."""
    import flint
    flint.ctx.prec = prec
    q = [to_q(v) for v in p]
    mu1, mu2, g1, g2, w1, w2 = (flint.arb(flint.fmpq(int(x.numerator), int(x.denominator))) for x in q)
    zero = flint.arb(0)
    R = [[None] * (N2 + 1) for _ in range(N1 + 1)]
    W1 = [[None] * (N2 + 1) for _ in range(N1 + 1)]
    W2 = [[None] * (N2 + 1) for _ in range(N1 + 1)]
    R[0][0] = zero
    W1[0][0] = zero
    W2[0][0] = zero
    Delta = {}
    for s in range(1, N1 + N2 + 1):
        lo, hi = max(0, s - N2), min(N1, s)
        for m1 in range(lo, hi + 1):
            m2 = s - m1
            a1 = w1 + W1[m1 - 1][m2] if m1 > 0 else None
            a2 = w2 + W2[m1][m2 - 1] if m2 > 0 else None
            if a1 is None:
                R[m1][m2] = a2
            elif a2 is None:
                R[m1][m2] = a1
            else:
                d = a1 - a2
                Delta[(m1, m2)] = d
                if d > 0:
                    R[m1][m2] = a1
                elif d < 0:
                    R[m1][m2] = a2
                else:
                    R[m1][m2] = a1.union(a2)
        for m1 in range(lo, hi + 1):
            m2 = s - m1
            r = R[m1][m2]
            for (W, mu) in ((W1, mu1), (W2, mu2)):
                num = mu * r
                if m1 > 0:
                    num += m1 * g1 * W[m1 - 1][m2]
                if m2 > 0:
                    num += m2 * g2 * W[m1][m2 - 1]
                W[m1][m2] = num / (mu + m1 * g1 + m2 * g2)
    return Delta


def screen_float(P, N1, N2):
    """Vectorised float64 screen. P: array (K, 6) of parameter points (mu1, mu2, g1, g2, w1, w2).
    Returns minDelta (K,), argmin state (K, 2), and Delta(1,1) (K,). Screening only."""
    P = np.asarray(P, dtype=np.float64)
    K = P.shape[0]
    mu1, mu2, g1, g2, w1, w2 = (P[:, i] for i in range(6))
    R = np.zeros((N1 + 1, N2 + 1, K))
    W1 = np.zeros((N1 + 1, N2 + 1, K))
    W2 = np.zeros((N1 + 1, N2 + 1, K))
    minD = np.full(K, np.inf)
    arg = np.zeros((K, 2), dtype=np.int64)
    D = np.full((N1 + 1, N2 + 1, K), np.nan)
    for s in range(1, N1 + N2 + 1):
        lo, hi = max(0, s - N2), min(N1, s)
        for m1 in range(lo, hi + 1):
            m2 = s - m1
            if m1 == 0:
                R[m1, m2] = w2 + W2[m1, m2 - 1]
            elif m2 == 0:
                R[m1, m2] = w1 + W1[m1 - 1, m2]
            else:
                a1 = w1 + W1[m1 - 1, m2]
                a2 = w2 + W2[m1, m2 - 1]
                d = a1 - a2
                D[m1, m2] = d
                R[m1, m2] = np.maximum(a1, a2)
                upd = d < minD
                minD = np.where(upd, d, minD)
                arg[upd] = (m1, m2)
        for m1 in range(lo, hi + 1):
            m2 = s - m1
            r = R[m1, m2]
            for (W, mu) in ((W1, mu1), (W2, mu2)):
                num = mu * r
                if m1 > 0:
                    num = num + m1 * g1 * W[m1 - 1, m2]
                if m2 > 0:
                    num = num + m2 * g2 * W[m1, m2 - 1]
                W[m1, m2] = num / (mu + m1 * g1 + m2 * g2)
    return minD, arg, D


if __name__ == "__main__":
    import sys, time
    p = ("7146/10000", "8717/10000", "4053/10000", "4541/10000", "6819/10000", "5551/10000")
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    t = time.time()
    out = solve_exact(p, N, N)
    neg = sorted(m for m, d in out["Delta"].items() if d < 0)
    print("exact N=%d: %d Delta values checked, %d negative, first few %s, %.2fs"
          % (N, len(out["Delta"]), len(neg), neg[:5], time.time() - t))
