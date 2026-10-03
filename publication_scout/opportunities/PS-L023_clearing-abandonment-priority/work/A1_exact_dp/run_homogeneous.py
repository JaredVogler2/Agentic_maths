#!/usr/bin/env python3
"""Validation against the PROVED Theorem 1 of Chen-Gayon-Lemaire (homogeneous exponential service mu1 = mu2).

Theorem 1 (exponential case): SP1 optimal for every initial state  <=>  w1 >= w2  and
w1 g1/(mu+g1) >= w2 g2/(mu+g2).  On a finite box we can only check:
  (a) (S) holds  =>  Delta(m) >= 0 for every m in the box (must hold; any failure = bug or error in the theorem);
  (b) the second condition fails  =>  Delta(1,1) < 0;
  (c) w1 < w2 (second condition holding)  =>  a violation exists for large n2; we report whether it is inside
      the box and where it first appears.
Exact rationals (gmpy2.mpq) throughout.  Usage: python3 run_homogeneous.py [N]
"""
import itertools, json, sys, time
from clearing_dp import solve_exact, cond_C, mpq

N = int(sys.argv[1]) if len(sys.argv) > 1 else 30
G = [mpq(1, 4), mpq(1, 2), mpq(1), mpq(2), mpq(4)]
WS = [mpq(1, 2), mpq(3, 4), mpq(9, 10), mpq(1), mpq(11, 10), mpq(5, 4), mpq(3, 2), mpq(2), mpq(3)]
t0 = time.time()
rows, n_points, n_states, bad = [], 0, 0, 0
for g1, g2, w1 in itertools.product(G, G, WS):
    p = (mpq(1), mpq(1), g1, g2, w1, mpq(1))
    if g1 == g2 and w1 == 1:
        continue  # identical types: Delta == 0 everywhere (trivial tie)
    S1 = w1 >= 1
    S2 = w1 * g1 / (1 + g1) >= g2 / (1 + g2)
    out = solve_exact(p, N, N)
    D = out["Delta"]
    n_points += 1
    n_states += len(D)
    neg = sorted((m for m, d in D.items() if d < 0), key=lambda m: (m[0] + m[1], m))
    first = neg[0] if neg else None
    if S1 and S2:
        verdict = "OK" if not neg else "CONTRADICTS_THEOREM_1"
    elif not S2:
        verdict = "OK" if D[(1, 1)] < 0 else "UNEXPECTED"
    else:
        verdict = "OK_VIOLATION_IN_BOX" if neg else "VIOLATION_BEYOND_BOX"
    if verdict in ("CONTRADICTS_THEOREM_1", "UNEXPECTED"):
        bad += 1
    rows.append(dict(g1=str(g1), g2=str(g2), w1=str(w1), S1=bool(S1), S2=bool(S2), n_neg=len(neg),
                     first_violation=first, verdict=verdict))
summary = {}
for r in rows:
    summary[r["verdict"]] = summary.get(r["verdict"], 0) + 1
res = dict(N=N, parameter_points=n_points, states_checked=n_states, inconsistencies=bad, summary=summary,
           seconds=round(time.time() - t0, 1), rows=rows)
json.dump(res, open("homogeneous_N%d.json" % N, "w"), indent=1, default=str)
print("homogeneous validation N=%d: %d parameter points, %d Delta values checked exactly, verdicts %s, "
      "inconsistencies with Theorem 1: %d (%.1fs)" % (N, n_points, n_states, summary, bad, time.time() - t0))
for r in rows:
    if r["verdict"] != "OK":
        print("  ", r)
