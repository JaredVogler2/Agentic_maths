#!/usr/bin/env python3
"""Independent re-check (second implementation, shares no code with lp_exact.py / verify_lb.py) of the lower-bound
steps of the least-length table: for M_LO <= M <= M_HI and every n with M < n < n_hi(M), no IRDCS of [1, n] has all
moduli >= M.  (For n <= M no class has two points, so nothing is lost below.)

Certificate (weak LP duality): rational point weights W(x) with
    sum_x W(x) - sum_{m=M}^{n-1} max(0, max over classes C of modulus m with |C| >= 2 of sum_{x in C} W(x)) > 0.
W is a GLOP dual solution rounded to denominator 10^6 (then 10^8, 10^10); the inequality is then evaluated in exact
Fraction arithmetic, so the LP solver is untrusted.  Usage: lp_recheck_independent.py M n_lo n_hi   (one JSON line
per n with the exact positive gap, or null if no certificate was found).
"""
import sys, json
from fractions import Fraction as F
from ortools.linear_solver import pywraplp


def classes(n, M):
    for m in range(M, n):
        for a in range(1, m + 1):
            if a + m <= n:
                yield m, list(range(a, n + 1, m))


def cert(n, M):
    s = pywraplp.Solver.CreateSolver("GLOP")
    w = {x: s.NumVar(-50, 50, "") for x in range(1, n + 1)}
    z = {m: s.NumVar(0, s.infinity(), "") for m in range(M, n)}
    for m, C in classes(n, M):
        s.Add(sum(w[x] for x in C) <= z[m])
    s.Add(sum(w.values()) - sum(z.values()) <= 1)
    s.Maximize(sum(w.values()) - sum(z.values()))
    s.Solve()
    for den in (10**6, 10**8, 10**10):
        W = {x: F(round(w[x].solution_value() * den), den) for x in w}
        Z = {m: F(0) for m in range(M, n)}
        for m, C in classes(n, M):
            Z[m] = max(Z[m], sum(W[x] for x in C))
        val = sum(W.values()) - sum(Z.values())
        if val > 0:
            return str(val)
    return None


if __name__ == "__main__":
    M, lo, hi = map(int, sys.argv[1:4])
    for n in range(lo, hi + 1):
        print(json.dumps({"M": M, "n": n, "exact_gap": cert(n, M)}), flush=True)
