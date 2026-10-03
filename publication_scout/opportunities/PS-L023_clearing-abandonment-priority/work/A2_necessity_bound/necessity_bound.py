#!/usr/bin/env python3
"""A2: explicit upper bound on Delta(1, n) and the necessity of C1 (w1 mu1 >= w2 mu2).

Single-type value (exact):  f(k) = R(0, k) = w2 * sum_{j=0}^{k-1} mu2/(mu2 + g2 j)
  (from k waiting type-2 jobs, the waiting count drops by one at each event; when j are waiting and a type-2 job is
   in service, the event is a service start with probability mu2/(mu2 + g2 j)).
Bound:  Delta(1, n) = w1 + W1(0, n) - w2 - W2(1, n-1)  <=  B(n) := w1 - w2 + W1(0, n) - W2(0, n-1),
  because W2(1, n-1) >= W2(0, n-1) (an extra type-1 job can be served last without disturbing anything).
  W1(0, n) = E f(K1), K1 = survivors of n type-2 jobs during X1;  W2(0, m) = E f(K2), K2 = survivors of m during X2.
Limit (proof sketch in findings/F04): B(n) -> (w1 mu1 - w2 mu2)/mu1 as n -> infinity.
Hence if w1 mu1 < w2 mu2 there is an explicit n with B(n) < 0, so Delta(1, n) < 0: SP1 is strictly suboptimal from
the initial state (1, n).

This script (i) computes B(n) exactly, (ii) checks Delta(1, n) <= B(n) against the full DP on the strip [0..1]x[0..n],
(iii) prints the first n with B(n) < 0 (an explicit witness) and the convergence of B(n) to its limit.
Usage: python3 necessity_bound.py
"""
import sys
sys.path.insert(0, "../A1_exact_dp")
from clearing_dp import solve_exact, to_q, mpq  # noqa: E402


def bound_sequence(p, nmax):
    mu1, mu2, g1, g2, w1, w2 = (to_q(v) for v in p)
    f = [mpq(0)]
    for k in range(1, nmax + 1):
        f.append(f[-1] + w2 * mu2 / (mu2 + g2 * (k - 1)))
    W1 = [mpq(0)]  # W1(0, n)
    W2 = [mpq(0)]  # W2(0, n)
    for n in range(1, nmax + 1):
        W1.append((mu1 * f[n] + n * g2 * W1[n - 1]) / (mu1 + n * g2))
        W2.append((mu2 * f[n] + n * g2 * W2[n - 1]) / (mu2 + n * g2))
    B = {n: w1 - w2 + W1[n] - W2[n - 1] for n in range(1, nmax + 1)}
    return B, (w1 * mu1 - w2 * mu2) / mu1


def main():
    tests = [  # (mu1, mu2, g1, g2, w1, w2): C1 false, C2 true
        ("1", "1", "2", "1/4", "9/10", "1"),        # homogeneous, beyond-box case of run_homogeneous.py
        ("1", "1", "4", "1/4", "9/10", "1"),        # homogeneous, beyond-box case
        ("1/2", "1", "1", "1", "19/10", "1"),       # g common, w1 mu1 = 0.95 < 1
        ("3", "2", "1", "1", "65/100", "1"),        # g common, w1 mu1 = 1.95 < 2
        ("99/100", "1", "3", "1", "1", "1"),        # w common, mu1 < mu2 (C1 false)
        ("0.3900", "0.3413", "0.7804", "0.6238", "0.7000", "0.8112"),  # no common parameter
    ]
    total_checked = 0
    for p in tests:
        mu1, mu2, g1, g2, w1, w2 = (to_q(v) for v in p)
        c1 = w1 * mu1 - w2 * mu2
        c2 = w1 * g1 / (mu2 + g1) - w2 * g2 / (mu1 + g2)
        nmax = 3000
        B, lim = bound_sequence(p, nmax)
        first = next((n for n in range(1, nmax + 1) if B[n] < 0), None)
        # check Delta(1,n) <= B(n) exactly against the full DP on the strip, up to n = min(first+5, 400)
        ncheck = min((first or 400) + 5, 400)
        D = solve_exact(p, 1, ncheck)["Delta"]
        viol = [n for n in range(1, ncheck + 1) if D[(1, n)] > B[n]]
        total_checked += ncheck
        print("params", p, "| C1 margin %.4g, C2 margin %.4g" % (float(c1), float(c2)))
        print("   limit (w1mu1-w2mu2)/mu1 = %.6g;  B(n) at n=10,100,1000,3000: %s"
              % (float(lim), ", ".join("%.6g" % float(B[n]) for n in (10, 100, 1000, 3000))))
        print("   first n with B(n) < 0: %s;  Delta(1,n) <= B(n) checked exactly for n <= %d: %s;"
              " Delta(1,first) = %s" % (first, ncheck, "OK" if not viol else "FAILS at %s" % viol[:5],
                                         ("%.6g" % float(D[(1, first)])) if first and first <= ncheck else "n/a"))
    print("bound inequality checked at %d states" % total_checked)


if __name__ == "__main__":
    main()
