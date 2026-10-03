#!/usr/bin/env python3
"""A4: explicit edge formulas for the common-lifetime case gamma1 = gamma2 (normalised to 1), r = w1/w2.

Let L(k; a, al) = sum_{j=0}^{k-1} (a/(a+j)) prod_{i=j+1}^{k} i/(i+al), computed by L(k) = (k/(k+al)) (L(k-1) + a/(a+k-1)).
Let K'_u(n) = number of survivors among n waiting jobs during one type-u service (all abandon at rate 1):
P(K'_u(n) <= j) = prod_{i=j+1}^{n} i/(i+mu_u).

Edge A (n1 = 1).  If SP1 is optimal at (1,k) for all k < n, then
    Delta(1,n) = w2 [ r/(mu2+1) - M(n) ],   M(n) = L(n; mu2, mu1) - E[ (K'_2(n)/n) L(K'_2(n)-1; mu2, mu1) ].
Edge B (n2 = 1).  If SP1 is optimal at (k,1) for all k < n, then
    Delta(n,1) = w1 L(n; mu1, mu2) - w2 + w2 E[ (K'_1(n)/n) mu1/(mu1 + K'_1(n) - 1) ].
Derivation: see findings/F07 (exchangeability of the n waiting jobs during a service when gamma1 = gamma2; the
probability that a lone type-2 job outlives the clearing of k type-1 jobs is mu1/(mu1+k)).
This script checks both formulas exactly against the full DP (A1) and then evaluates the edge conditions
  A: r >= (mu2+1) M(n)      B: r L(n; mu1, mu2) + E[...] >= 1
for large n on a grid of (mu1, mu2), reporting sup_n (mu2+1) M(n) and the B-threshold sup_n (1 - E[...])/L(n; mu1,mu2),
compared with the (C) threshold max(mu2/mu1, (mu2+1)/(mu1+1)).
Usage: python3 strip_formulas.py check | scan NMAX | scan_np NMAX
"""
import sys
from fractions import Fraction as Fr
sys.path.insert(0, "../A1_exact_dp")


def L_seq(nmax, a, al, one=Fr(1)):
    L = [0 * one]
    for k in range(1, nmax + 1):
        L.append(one * k / (k + al) * (L[-1] + a / (a + k - 1)))
    return L


def surv_dist(n, mu, one=Fr(1)):
    """P(K' = k), k = 0..n, survivors of n jobs (abandonment rate 1) during an Exp(mu) service."""
    cdf = [None] * (n + 1)
    cdf[n] = one
    for j in range(n - 1, -1, -1):
        cdf[j] = cdf[j + 1] * (j + 1) / (j + 1 + mu)
    return [cdf[0]] + [cdf[k] - cdf[k - 1] for k in range(1, n + 1)]


def edgeA(n, mu1, mu2, L2, one=Fr(1)):
    """M(n) for edge A (L2 = L_seq(.., mu2, mu1))."""
    p = surv_dist(n, mu2, one)
    e = sum(p[k] * one * k / n * L2[k - 1] for k in range(1, n + 1))
    return L2[n] - e


def edgeB_E(n, mu1, one=Fr(1)):
    p = surv_dist(n, mu1, one)
    return sum(p[k] * one * k / n * mu1 / (mu1 + k - 1) for k in range(1, n + 1))


def check():
    from clearing_dp import solve_exact
    cases = [(Fr(1, 2), Fr(2, 3), Fr(4, 3)), (Fr(3), Fr(2), Fr(3, 4)), (Fr(5, 2), Fr(4), Fr(8, 5)),
             (Fr(1, 3), Fr(1, 5), Fr(1)), (Fr(7, 4), Fr(1, 2), Fr(1, 2))]
    nchk = 0
    for mu1, mu2, r in cases:
        p = tuple(str(x) for x in (mu1, mu2, 1, 1, r, 1))
        N = 40
        DA = solve_exact(p, 1, N)["Delta"]
        DB = solve_exact(p, N, 1)["Delta"]
        L2 = L_seq(N, mu2, mu1)
        L1 = L_seq(N, mu1, mu2)
        okA = okB = True
        for n in range(1, N + 1):
            fa = r / (mu2 + 1) - edgeA(n, mu1, mu2, L2)
            if any(DA[(1, k)] < 0 for k in range(1, n)):
                break  # formula only claimed while SP1 is optimal below on the edge
            okA &= (Fr(int(DA[(1, n)].numerator), int(DA[(1, n)].denominator)) == fa)
            nchk += 1
        for n in range(1, N + 1):
            fb = r * L1[n] - 1 + edgeB_E(n, mu1)
            if any(DB[(k, 1)] < 0 for k in range(1, n)):
                break
            okB &= (Fr(int(DB[(n, 1)].numerator), int(DB[(n, 1)].denominator)) == fb)
            nchk += 1
        print("mu1=%s mu2=%s r=%s: edge A formula %s, edge B formula %s" % (mu1, mu2, r, okA, okB))
        assert okA and okB
    print("edge formulas checked exactly against the DP at %d states" % nchk)


def scan(nmax):
    """Float scan (screening): thresholds tA = sup_n (mu2+1) M(n), tB = sup_n (1 - E_B(n))/L1(n) vs (C) threshold."""
    import numpy as np
    grid = sorted(set([0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 1.0, 1.1, 1.3, 1.5, 2, 3, 5, 8, 13, 20, 40]))
    worst = []
    for mu1 in grid:
        for mu2 in grid:
            if mu1 == mu2:
                continue
            one = 1.0
            L2 = L_seq(nmax, mu2, mu1, one)
            L1 = L_seq(nmax, mu1, mu2, one)
            tC = max(mu2 / mu1, (mu2 + 1) / (mu1 + 1))
            tA = max((mu2 + 1) * edgeA(n, mu1, mu2, L2, one) for n in range(1, nmax + 1))
            tB = max((1 - edgeB_E(n, mu1, one)) / L1[n] for n in range(1, nmax + 1))
            worst.append((max(tA, tB) / tC - 1, mu1, mu2, tA / tC - 1, tB / tC - 1))
    worst.sort(reverse=True)
    print("float scan nmax=%d over %d (mu1,mu2) pairs: largest relative excess of edge thresholds over the (C) "
          "threshold (positive = edge counterexample):" % (nmax, len(worst)))
    for w in worst[:8]:
        print("   excess %.3e at mu1=%g mu2=%g (A: %.3e, B: %.3e)" % w)


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    elif sys.argv[1] == "scan":
        scan(int(sys.argv[2]))


def scan_np(nmax, grid):
    """Vectorised float64 screen of the edge thresholds T_A(n) = (mu2+1) M(n) and T_B(n) = (1 - E_B(n))/L1(n),
    n = 1..nmax, against T_C = max(mu2/mu1, (mu2+1)/(mu1+1)).  Screening only (float64)."""
    import numpy as np
    out = []
    ns = np.arange(1, nmax + 1)
    for mu1 in grid:
        for mu2 in grid:
            if mu1 == mu2:
                continue
            L2 = np.array(L_seq(nmax, mu2, mu1, 1.0))   # L(k; mu2, mu1), k = 0..nmax
            L1 = np.array(L_seq(nmax, mu1, mu2, 1.0))   # L(k; mu1, mu2)
            S2 = np.concatenate([[0.0], np.cumsum(np.log(ns / (ns + mu2)))])
            S1 = np.concatenate([[0.0], np.cumsum(np.log(ns / (ns + mu1)))])
            TA = np.empty(nmax); TB = np.empty(nmax)
            for n in range(1, nmax + 1):
                k = np.arange(1, n + 1)
                p2 = np.exp(S2[n] - S2[k]) * mu2 / (k + mu2)       # P(K'_2(n) = k), k >= 1
                p1 = np.exp(S1[n] - S1[k]) * mu1 / (k + mu1)       # P(K'_1(n) = k)
                M = L2[n] - np.dot(p2 * k / n, L2[k - 1])
                EB = np.dot(p1 * k / n, mu1 / (mu1 + k - 1))
                TA[n - 1] = (mu2 + 1) * M
                TB[n - 1] = (1 - EB) / L1[n]
            TC = max(mu2 / mu1, (mu2 + 1) / (mu1 + 1))
            mono_A = bool(np.all(np.diff(TA) >= -1e-12) or np.all(np.diff(TA) <= 1e-12))
            mono_B = bool(np.all(np.diff(TB) >= -1e-12) or np.all(np.diff(TB) <= 1e-12))
            out.append(dict(mu1=mu1, mu2=mu2, TC=TC, supA=float(TA.max()), argA=int(TA.argmax()) + 1,
                            supB=float(TB.max()), argB=int(TB.argmax()) + 1, monoA=mono_A, monoB=mono_B,
                            excessA=float(TA.max() / TC - 1), excessB=float(TB.max() / TC - 1)))
    return out


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "scan_np":
    import json
    nmax = int(sys.argv[2])
    grid = [0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.85, 0.95, 1.0, 1.05, 1.2, 1.5, 2, 3, 5, 8, 13, 20, 50]
    res = scan_np(nmax, grid)
    json.dump(res, open("scan_np_n%d.json" % nmax, "w"), indent=1)
    worst = sorted(res, key=lambda d: -max(d["excessA"], d["excessB"]))
    print("edge-threshold scan (float64, n <= %d): %d (mu1, mu2) pairs; max relative excess over the (C) threshold:"
          " A %.3e, B %.3e; non-monotone sequences: A %d, B %d"
          % (nmax, len(res), max(d["excessA"] for d in res), max(d["excessB"] for d in res),
             sum(not d["monoA"] for d in res), sum(not d["monoB"] for d in res)))
    for d in worst[:6]:
        print("   ", {k: (round(v, 6) if isinstance(v, float) else v) for k, v in d.items()})
