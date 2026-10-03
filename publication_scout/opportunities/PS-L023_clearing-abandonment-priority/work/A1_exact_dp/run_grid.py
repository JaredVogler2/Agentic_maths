#!/usr/bin/env python3
"""Exact grid test of Chen-Gayon-Lemaire Conjecture 1 (and observation O1) on rational parameter grids.

Cases (normalisations: one rate = 1 fixes the time unit, w2 = 1 fixes the reward unit; both are WLOG because the
optimal policy is invariant under scaling all rates or all rewards by a positive constant):
  G : gamma1 = gamma2 = 1 (common lifetime rate),  w2 = 1;  free mu1, mu2, w1      -> Conjecture 1(ii), case g1 = g2
  W : w1 = w2 = 1 (common reward),  gamma2 = 1;    free mu1, mu2, gamma1           -> Conjecture 1(ii), case w1 = w2
                                                                                     (= Argon-Ziya-Righter 2008 Conj. 1)
  O : mu2 = 1, w2 = 1, mu1 >= 1, w1 >= 1;          free mu1, w1, gamma1, gamma2    -> observation O1 (no common parameter)
Each case = a product grid of small-denominator rationals plus "boundary" points where (C) holds with equality or
with relative slack 1/100 or 1/1000 (and points with relative deficit 1/100, which violate (C), for necessity).

For each point (all exact, gmpy2.mpq):
  * (C1, C2) evaluated exactly;
  * the optimal DP on the box [0..N]x[0..N] and on the strips [0..2]x[0..L], [0..L]x[0..2] (downward closed);
  * every Delta(m) is computed exactly; we record #negative, #zero, the first negative state (by n1+n2), the minimum.
Verdicts: (C) true  -> SP1_OPTIMAL_ON_DOMAIN (no negative Delta) or COUNTEREXAMPLE_TO_II (exact witness state);
          (C) false -> VIOLATION_FOUND (exact witness: SP1 strictly suboptimal there) or NO_VIOLATION_ON_DOMAIN.
The domain checked is box U strips (all states m with m1,m2 <= N, or min(m1,m2) <= 2 and max(m1,m2) <= L).

Usage: python3 run_grid.py CASE [N] [L]      (results appended to results/CASE_N{N}_L{L}.jsonl; resumable)
"""
import itertools, json, os, sys, time
from clearing_dp import solve_exact, cond_C, mpq

M13 = [mpq(1, 8), mpq(1, 4), mpq(1, 3), mpq(1, 2), mpq(2, 3), mpq(3, 4), mpq(1), mpq(4, 3), mpq(3, 2), mpq(2),
       mpq(3), mpq(4), mpq(8)]
W15 = [mpq(1, 4), mpq(1, 3), mpq(1, 2), mpq(2, 3), mpq(3, 4), mpq(4, 5), mpq(9, 10), mpq(1), mpq(10, 9),
       mpq(5, 4), mpq(4, 3), mpq(3, 2), mpq(2), mpq(3), mpq(4)]
SLACK = [mpq(0), mpq(1, 1000), mpq(1, 100), mpq(-1, 100)]  # relative slack on the binding parameter
ONE = mpq(1)


def grid_G():
    pts = []
    for mu1, mu2, w1 in itertools.product(M13, M13, W15):
        if mu1 == mu2 and w1 == 1:
            continue
        pts.append(("grid", (mu1, mu2, ONE, ONE, w1, ONE)))
    for mu1, mu2 in itertools.product(M13, M13):
        if mu1 == mu2:
            continue
        wb = max(mu2 / mu1, (mu2 + 1) / (mu1 + 1))  # (C) <=> w1 >= wb when g1 = g2 = 1, w2 = 1
        for s in SLACK:
            pts.append(("boundary%+g" % float(s), (mu1, mu2, ONE, ONE, wb * (1 + s), ONE)))
    return pts


def grid_W():
    pts = []
    for mu1, mu2, g1 in itertools.product(M13, M13, M13):
        if mu1 == mu2 and g1 == 1:
            continue
        pts.append(("grid", (mu1, mu2, g1, ONE, ONE, ONE)))
    for mu1, mu2 in itertools.product(M13, M13):
        if mu1 <= mu2:
            continue
        gb = mu2 / mu1  # (C) <=> mu1 >= mu2 and g1 mu1 >= g2 mu2 (g2 = 1, w1 = w2)
        for s in SLACK:
            pts.append(("boundary%+g" % float(s), (mu1, mu2, gb * (1 + s), ONE, ONE, ONE)))
    return pts


def grid_O():
    MU1 = [mpq(1), mpq(5, 4), mpq(3, 2), mpq(2), mpq(3), mpq(4), mpq(8)]
    WW = [mpq(1), mpq(11, 10), mpq(5, 4), mpq(3, 2), mpq(2), mpq(3)]
    GG = [mpq(1, 8), mpq(1, 4), mpq(1, 2), mpq(1), mpq(2), mpq(4), mpq(8)]
    pts = []
    for mu1, w1, g1, g2 in itertools.product(MU1, WW, GG, GG):
        if mu1 == 1 and w1 == 1 and g1 == g2:
            continue
        pts.append(("grid", (mu1, ONE, g1, g2, w1, ONE)))
    for mu1, g1, g2 in itertools.product(MU1, GG, GG):
        wb = g2 * (1 + g1) / (g1 * (mu1 + g2))  # C2 tight: w1 g1/(mu2+g1) = w2 g2/(mu1+g2), mu2 = w2 = 1
        if wb <= 1:
            continue  # C2 already holds at w1 = 1: covered by the grid (w1 >= w2 constraint of O1)
        for s in SLACK:
            pts.append(("boundary%+g" % float(s), (mu1, ONE, g1, g2, wb * (1 + s), ONE)))
    return pts


GRIDS = {"G": grid_G, "W": grid_W, "O": grid_O}


def analyse(p, N, L):
    c1, c2, m1, m2 = cond_C(p)
    D = {}
    for (a, b) in ((N, N), (2, L), (L, 2)):
        D.update(solve_exact(p, a, b)["Delta"])  # values coincide on overlaps (same recursion, same states)
    neg = sorted((m for m, d in D.items() if d < 0), key=lambda m: (m[0] + m[1], m))
    nzero = sum(1 for d in D.values() if d == 0)
    am = min(D, key=D.get)
    rec = dict(C1=bool(c1), C2=bool(c2), C1_margin=float(m1), C2_margin=float(m2), states=len(D),
               n_neg=len(neg), n_zero=nzero, first_neg=list(neg[0]) if neg else None,
               first_neg_value=float(D[neg[0]]) if neg else None, min_delta=float(D[am]), argmin=list(am),
               delta11=float(D[(1, 1)]))
    if c1 and c2:
        rec["verdict"] = "COUNTEREXAMPLE_TO_II" if neg else "SP1_OPTIMAL_ON_DOMAIN"
    else:
        rec["verdict"] = "VIOLATION_FOUND" if neg else "NO_VIOLATION_ON_DOMAIN"
    if neg:
        rec["first_neg_exact"] = str(D[neg[0]])
    return rec


def main():
    case = sys.argv[1]
    N = int(sys.argv[2]) if len(sys.argv) > 2 else 80
    L = int(sys.argv[3]) if len(sys.argv) > 3 else 800
    os.makedirs("results", exist_ok=True)
    path = "results/%s_N%d_L%d.jsonl" % (case, N, L)
    done = set()
    if os.path.exists(path):
        for line in open(path):
            done.add(json.loads(line)["key"])
    pts = GRIDS[case]()
    t0 = time.time()
    with open(path, "a") as f:
        for kind, p in pts:
            key = "|".join(str(x) for x in p)
            if key in done:
                continue
            rec = analyse(p, N, L)
            rec.update(key=key, kind=kind, case=case, N=N, L=L,
                       params=dict(zip(("mu1", "mu2", "g1", "g2", "w1", "w2"), (str(x) for x in p))))
            f.write(json.dumps(rec) + "\n")
            f.flush()
            done.add(key)
    # summary over the whole file
    recs = [json.loads(l) for l in open(path)]
    summ = {}
    for r in recs:
        summ[r["verdict"]] = summ.get(r["verdict"], 0) + 1
    print("case %s N=%d L=%d: %d parameter points, %d Delta values checked exactly; verdicts %s (%.0fs this run)"
          % (case, N, L, len(recs), sum(r["states"] for r in recs), summ, time.time() - t0))


if __name__ == "__main__":
    main()
