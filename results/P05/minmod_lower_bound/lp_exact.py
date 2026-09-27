#!/usr/bin/env python3
"""Exact (rational) dual certificates for "no IRDCS of [1, n] has all moduli >= M".

GLOP solves the dual of the LP relaxation; its point weights w are rounded to fractions, then z_m is recomputed
EXACTLY as max(0, max over classes of modulus m of the sum of w), and Lemma 1 of
research/P05_MINMOD_LOWER_BOUND_2026-09-27.md is checked in exact arithmetic:  sum_x w(x) - sum_m z_m > 0.
A pass is a proof of non-existence that does not trust the LP solver.

Usage: lp_exact.py least_length.jsonl   (re-checks every LP_INFEASIBLE step recorded there)
       lp_exact.py N M                  (one instance)
"""
import json, sys
from fractions import Fraction as Fr
from ortools.linear_solver import pywraplp


def dual_weights(n, M, box=100.0):
    s = pywraplp.Solver.CreateSolver("GLOP")
    w = {x: s.NumVar(-box, box, "") for x in range(1, n + 1)}
    z = {m: s.NumVar(0, s.infinity(), "") for m in range(M, n)}
    for m in range(M, n):
        for a in range(1, m + 1):
            if a + m <= n:
                s.Add(sum(w[x] for x in range(a, n + 1, m)) <= z[m])
    obj = sum(w.values()) - sum(z.values())
    s.Add(obj <= 1)
    s.Maximize(obj)
    s.Solve()
    return {x: w[x].solution_value() for x in w}


def exact_check(n, M, wf, den=10**6):
    w = {x: Fr(v).limit_denominator(den) for x, v in wf.items()}
    tot = sum(w.values())
    zs = Fr(0)
    for m in range(M, n):
        best = Fr(0)
        for a in range(1, m + 1):
            if a + m > n:
                break
            s = sum(w[x] for x in range(a, n + 1, m))
            if s > best:
                best = s
        zs += best
    return tot - zs


def certify(n, M):
    for den in (10**4, 10**6, 10**8):
        c = exact_check(n, M, dual_weights(n, M), den)
        if c > 0:
            return True, c
    return False, c


if __name__ == "__main__":
    if len(sys.argv) == 3:
        n, M = int(sys.argv[1]), int(sys.argv[2])
        ok, c = certify(n, M)
        print(n, M, "EXACT_DUAL_CERTIFIED" if ok else "NOT_CERTIFIED", float(c))
    else:
        bad = 0
        for line in open(sys.argv[1]):
            r = json.loads(line)
            for k, v in r["steps"].items():
                if v == "LP_INFEASIBLE":
                    ok, c = certify(int(k), r["M"])
                    bad += not ok
                    print(r["M"], k, "EXACT_DUAL_CERTIFIED" if ok else "NOT_CERTIFIED", float(c), flush=True)
        print("not certified:", bad)
