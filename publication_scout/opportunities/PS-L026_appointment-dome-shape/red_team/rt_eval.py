"""Red-team independent evaluator for PS-L026 (written 2026-10-03 without reading chain.py / certify.py).

Algorithm: forward Lindley recursion on the *distribution of the waiting time*, kept in closed form
    W_i  ~  a_i * delta_0  +  density e^{-w} P_i(w)  (w > 0),  P_i a polynomial,
which is exact for i.i.d. Exp(1) services:
    U_i = W_i + S_i  has density e^{-u} Q_i(u),  Q_i(u) = a_i + sum_k p_k u^{k+1}/(k+1)
    W_{i+1} = (U_i - x_i)^+ : atom  int_0^x e^{-u} Q_i(u) du,  density e^{-w} e^{-x} Q_i(w + x).
    E I_{i+1} = E (x_i - U_i)^+ = x_i - E U_i + E W_{i+1}
    E (C_n - T)^+ with C_n = t_n + U_n: closed form via upper incomplete gamma functions.
No number-in-system (Poisson-depletion) chain is used.

Objective: F(x) = wW sum_{i=1}^n E W_i + wI sum_{i=2}^n E I_i + wO E (C_n - T)^+, gaps x_1..x_{n-1} >= 0, t_1 = 0.
Two backends: float64 (scipy) for search, mpmath for high precision.
"""
import math
import numpy as np
from scipy.special import gammainc, gammaincc, gammaln
import mpmath as mp


def F_float(x, wW, wI, wO=0.0, T=None):
    x = np.asarray(x, dtype=float)
    n = len(x) + 1
    a = 1.0            # W_1 = 0
    p = np.zeros(0)    # density polynomial coefficients
    sumW = 0.0
    sumI = 0.0
    fact = np.array([math.factorial(k) for k in range(n + 3)], dtype=float)
    for i in range(n):
        # Q = a + sum p_k u^{k+1}/(k+1)
        q = np.zeros(len(p) + 1)
        q[0] = a
        if len(p):
            q[1:] = p / np.arange(1, len(p) + 1)
        EU = float(np.sum(q * fact[1:len(q) + 1]))   # int u^{k+1} e^{-u} = (k+1)!
        if i == n - 1:
            break
        xi = x[i]
        K = len(q)
        ks = np.arange(K)
        # atom = sum q_k * k! * P(k+1, x)
        a_new = float(np.sum(q * fact[:K] * gammainc(ks + 1, xi))) if xi > 0 else 0.0
        # new density coefficients: e^{-x} sum_{k>=m} q_k C(k,m) x^{k-m}
        pn = np.zeros(K)
        ex = math.exp(-xi)
        for m in range(K):
            s = 0.0
            for k in range(m, K):
                s += q[k] * math.comb(k, m) * xi ** (k - m)
            pn[m] = ex * s
        EW = float(np.sum(pn * fact[1:K + 1]))
        sumW += EW
        sumI += xi - EU + EW
        a, p = a_new, pn
    val = wW * sumW + wI * sumI
    if wO:
        tn = float(np.sum(x))
        d = T - tn
        if d <= 0:
            ot = tn - T + EU
        else:
            K = len(q)
            ks = np.arange(K)
            # int_d^inf (u-d) u^k e^{-u} du = Gamma(k+2,d) - d Gamma(k+1,d)
            G2 = np.exp(gammaln(ks + 2)) * gammaincc(ks + 2, d)
            G1 = np.exp(gammaln(ks + 1)) * gammaincc(ks + 1, d)
            ot = float(np.sum(q * (G2 - d * G1)))
        val += wO * ot
    return val


def F_mp(x, wW, wI, wO=0, T=None):
    x = [mp.mpf(v) for v in x]
    wW, wI, wO = mp.mpf(wW), mp.mpf(wI), mp.mpf(wO)
    n = len(x) + 1
    a = mp.mpf(1)
    p = []
    sumW = mp.mpf(0)
    sumI = mp.mpf(0)
    fact = [mp.factorial(k) for k in range(n + 3)]
    for i in range(n):
        q = [a] + [p[k] / (k + 1) for k in range(len(p))]
        EU = mp.fsum(q[k] * fact[k + 1] for k in range(len(q)))
        if i == n - 1:
            break
        xi = x[i]
        K = len(q)
        # lower incomplete gamma gamma(k+1, x)
        a_new = mp.fsum(q[k] * mp.gammainc(k + 1, 0, xi) for k in range(K))
        ex = mp.exp(-xi)
        pw = [xi ** j for j in range(K)]
        pn = [ex * mp.fsum(q[k] * mp.binomial(k, m) * pw[k - m] for k in range(m, K)) for m in range(K)]
        EW = mp.fsum(pn[m] * fact[m + 1] for m in range(K))
        sumW += EW
        sumI += xi - EU + EW
        a, p = a_new, pn
    val = wW * sumW + wI * sumI
    if wO:
        T = mp.mpf(T)
        tn = mp.fsum(x)
        d = T - tn
        if d <= 0:
            ot = tn - T + EU
        else:
            ot = mp.fsum(q[k] * (mp.gammainc(k + 2, d) - d * mp.gammainc(k + 1, d)) for k in range(len(q)))
        val += wO * ot
    return val


def is_dome(diffs, tol=0.0):
    """No i<j with diffs[i] < -tol and diffs[j] > tol (weak unimodality / no valley)."""
    seen_neg = False
    for d in diffs:
        if d < -tol:
            seen_neg = True
        elif d > tol and seen_neg:
            return False
    return True


def grad_mp(x, args, h):
    g = []
    for i in range(len(x)):
        xp = list(x); xm = list(x)
        xp[i] += h; xm[i] -= h
        g.append((F_mp(xp, *args) - F_mp(xm, *args)) / (2 * h))
    return g


def hess_mp(x, args, h):
    m = len(x)
    H = mp.matrix(m, m)
    f0 = F_mp(x, *args)
    for i in range(m):
        for j in range(i, m):
            if i == j:
                xp = list(x); xm = list(x)
                xp[i] += h; xm[i] -= h
                H[i, i] = (F_mp(xp, *args) - 2 * f0 + F_mp(xm, *args)) / h ** 2
            else:
                vals = []
                for si, sj in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    xx = list(x); xx[i] += si * h; xx[j] += sj * h
                    vals.append(F_mp(xx, *args))
                H[i, j] = H[j, i] = (vals[0] - vals[1] - vals[2] + vals[3]) / (4 * h * h)
    return H


def _lower_reg(K, x, eps):
    """P(k+1, x) for k = 0..K-1 by the positive tail series e^{-x} sum_{j>k} x^j/j! (no cancellation)."""
    ex = mp.exp(-x)
    # terms t_j = e^{-x} x^j / j!
    out = [mp.mpf(0)] * K
    # tail sum from j = K onward
    j = K
    t = ex * x ** K / mp.factorial(K)
    tail = mp.mpf(0)
    while True:
        tail += t
        j += 1
        t = t * x / j
        if t < eps * tail or t == 0:
            break
        if j > K + 100000:
            raise RuntimeError("series")
    # out[k] = sum_{j>=k+1} t_j ; go downward
    tj = ex * x ** K / mp.factorial(K)  # t_K
    s = tail  # sum_{j>=K}
    for k in range(K - 1, -1, -1):
        out[k] = s          # sum_{j >= k+1}
        # t_k = t_{k+1} * (k+1)/x
        tj = tj * (k + 1) / x if x != 0 else mp.mpf(0)
        s += tj
    return out


def F_mp2(x, wW, wI, wO=0, T=None):
    """Same model as F_mp, faster incomplete gammas (series)."""
    x = [mp.mpf(v) for v in x]
    wW, wI, wO = mp.mpf(wW), mp.mpf(wI), mp.mpf(wO)
    eps = mp.mpf(2) ** (-mp.mp.prec - 10)
    n = len(x) + 1
    a = mp.mpf(1)
    p = []
    sumW = mp.mpf(0)
    sumI = mp.mpf(0)
    fact = [mp.factorial(k) for k in range(n + 3)]
    for i in range(n):
        q = [a] + [p[k] / (k + 1) for k in range(len(p))]
        EU = mp.fsum(q[k] * fact[k + 1] for k in range(len(q)))
        if i == n - 1:
            break
        xi = x[i]
        K = len(q)
        if xi > 0:
            P = _lower_reg(K, xi, eps)
            a_new = mp.fsum(q[k] * fact[k] * P[k] for k in range(K))
        else:
            a_new = mp.mpf(0)
        ex = mp.exp(-xi)
        pw = [xi ** j for j in range(K)]
        pn = [ex * mp.fsum(q[k] * mp.binomial(k, m) * pw[k - m] for k in range(m, K)) for m in range(K)]
        EW = mp.fsum(pn[m] * fact[m + 1] for m in range(K))
        sumW += EW
        sumI += xi - EU + EW
        a, p = a_new, pn
    val = wW * sumW + wI * sumI
    if wO:
        T = mp.mpf(T)
        tn = mp.fsum(x)
        d = T - tn
        if d <= 0:
            ot = tn - T + EU
        else:
            # Gamma(k+1, d) = k! e^{-d} sum_{j<=k} d^j/j!
            ed = mp.exp(-d)
            K = len(q)
            terms = [ed]
            for j in range(1, K + 2):
                terms.append(terms[-1] * d / j)
            cum = []
            s = mp.mpf(0)
            for j in range(K + 2):
                s += terms[j]; cum.append(s)
            ot = mp.fsum(q[k] * (fact[k + 1] * cum[k + 1] - d * fact[k] * cum[k]) for k in range(K))
        val += wO * ot
    return val
