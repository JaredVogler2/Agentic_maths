#!/usr/bin/env python3
"""Sanity checks (audit 2026-09-27):
 (1) every stored cover (certs/, certs51/) is a valid IRDCS by the literal definition; its min modulus M obeys
     M <= lam(n+1)+2.16 (exact); and the audit certificate search at (n, M) finds NO positive certificate
     (it must not, since a cover exists) -- run over the full (K, Theta) search for n <= SEARCH_NMAX.
 (2) CP-SAT (1 worker): least n with an IRDCS of [1,n], all moduli >= M, modulus M used, for M = 3..9;
     compare with Emanuel's table 11,17,18,22,26,30,34 and with Theorem LB.
"""
import json, glob, math, sys
from fractions import Fraction as Fr
from ortools.sat.python import cp_model
from audit_exact import floor_lamN_plus, search

def valid(n, cl):
    cov = [0] * (n + 1); mods = set()
    for a, m in cl:
        if m in mods or m < 2: return False
        mods.add(m)
        pts = [x for x in range(1, n + 1) if (x - a) % m == 0]
        if len(pts) < 2: return False
        for x in pts: cov[x] += 1
    return all(c == 1 for c in cov[1:])

SEARCH_NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 80
bad = 0
for f in sorted(glob.glob("../certs/*.json") + glob.glob("../certs51/*.json")):
    r = json.load(open(f)); n = r["n"]; cl = [tuple(c) for c in r["classes"]]
    M = min(m for a, m in cl)
    v = valid(n, cl)
    thm = M <= floor_lamN_plus(n + 1)
    msg = "%s n=%d M=%d valid=%s thmLB_ok=%s" % (f, n, M, v, thm)
    if n <= SEARCH_NMAX:
        b = search(n, M)
        msg += " best_search_cert=%.3f (must be <=0)" % float(b[0])
        if b[0] > 0: bad += 1
    if not (v and thm): bad += 1
    print(msg, flush=True)

def cp(n, M, tl=600):
    md = cp_model.CpModel()
    y = {(a, m): md.NewBoolVar("") for m in range(M, n) for a in range(1, m + 1) if a + m <= n}
    for m in range(M, n):
        l = [v for (a, mm), v in y.items() if mm == m]
        if l: md.AddAtMostOne(l)
    for p in range(1, n + 1):
        md.AddExactlyOne([v for (a, m), v in y.items() if (p - a) % m == 0])
    md.AddBoolOr([v for (a, m), v in y.items() if m == M])
    s = cp_model.CpSolver(); s.parameters.num_workers = 1; s.parameters.max_time_in_seconds = tl
    st = s.Solve(md)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        sol = [c for c, v in y.items() if s.Value(v)]
        assert valid(n, sol) and min(m for a, m in sol) == M
    return s.StatusName(st)

EM = {3: 11, 4: 17, 5: 18, 6: 22, 7: 26, 8: 30, 9: 34}
for M in range(3, 10):
    n = 2
    while True:
        st = cp(n, M)
        if st in ("OPTIMAL", "FEASIBLE"): break
        assert st == "INFEASIBLE", (n, M, st)
        n += 1
    lb = (6 + 3 * 10**0.5) / 4 * (M - 2.16) - 1
    print("M=%d  L(M)=%d  Emanuel=%d  match=%s  TheoremLB bound=%.2f  consistent=%s"
          % (M, n, EM[M], n == EM[M], lb, n >= lb and M <= floor_lamN_plus(n + 1)), flush=True)
    if n != EM[M]: bad += 1
print("SANITY: problems =", bad)
