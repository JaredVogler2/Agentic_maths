#!/usr/bin/env python3
"""Parity-strengthened LP certificates: "no IRDCS of [1, n] has every modulus >= M".

Parity lemma. In a cover of a point set P by classes c (pairwise distinct moduli), sum_c h(c) = |P|, where h(c) is
the number of points of c in P.  Hence the number S of classes with h(c) odd satisfies S = |P| (mod 2).

Bound lemma (weak duality with one extra multiplier).  Let w : P -> Q, z_m >= 0 for every usable modulus m, and
mu in {+1, -1}, with  sum_{x in c} w(x) + mu*[h(c) odd] <= z_m  for every usable class c of modulus m.  Summing over
the classes of a cover gives  sum_P w + mu*S <= sum_m z_m.  So mu = +1 gives S <= U := sum z - sum w, and mu = -1
gives S >= L := sum w - sum z.

Certificate.  An upper certificate (U) and a lower certificate (L) such that no integer S with L <= S <= U has
S = |P| (mod 2).  Then no cover exists.  The script finds w with GLOP, rounds it to rationals, recomputes z_m
exactly as the maximum over the classes, and checks everything in Fraction arithmetic.  The LP solver is not
trusted.

Usage: parity_cut.py N M          writes parity_N###_M###.json and prints the verdict.
       parity_cut.py --check FILE re-checks a stored certificate (independent of the generating code path).
"""
import json, math, sys
from fractions import Fraction as Fr
from pathlib import Path
HERE = Path(__file__).resolve().parent


def all_classes(n, M):
    """Every class (a, m), M <= m <= n - 1, 1 <= a <= m, with at least two points in [1, n]."""
    return [(a, m) for m in range(M, n) for a in range(1, m + 1) if a + m <= n]


def npts(n, a, m):
    return (n - a) // m + 1


def bound(n, cls, w, mu):
    """Exact bound from weights w (on the uncovered points) and multiplier mu: U (mu=+1) or L (mu=-1).
    cls are the usable classes; all their points lie in the domain of w."""
    z = {}
    for a, m in cls:
        v = sum(w[x] for x in range(a, n + 1, m)) + mu * (npts(n, a, m) % 2)
        z[m] = max(z.get(m, Fr(0)), v)
    tot = sum(w.values()) - sum(z.values())   # mu*S <= -tot
    return -tot if mu == 1 else tot


def lp_weights(n, pts, cls, mu, box=100.0):
    from ortools.linear_solver import pywraplp
    s = pywraplp.Solver.CreateSolver("GLOP")
    w = {x: s.NumVar(-box, box, "") for x in pts}
    z = {m: s.NumVar(0, s.infinity(), "") for m in sorted({m for _, m in cls})}
    for a, m in cls:
        s.Add(sum(w[x] for x in range(a, n + 1, m)) + mu * (npts(n, a, m) % 2) <= z[m])
    s.Minimize(sum(z.values()) - sum(w.values()))
    assert s.Solve() == pywraplp.Solver.OPTIMAL
    return {x: v.solution_value() for x, v in w.items()}


def best_exact(n, pts, cls, mu):
    wf = lp_weights(n, pts, cls, mu)
    best = None
    for den in (10**2, 10**3, 10**4, 10**6, 10**8):
        w = {x: Fr(v).limit_denominator(den) for x, v in wf.items()}
        b = bound(n, cls, w, mu)
        key = b if mu == 1 else -b
        if best is None or key < best[0]:
            best = (key, w, b)
    return best[1], best[2]


def excluded(n, L, U):
    """True iff no integer S with L <= S <= U has S = n (mod 2) (n = number of points to cover)."""
    lo, hi = math.ceil(L), math.floor(U)
    return not any(s % 2 == n % 2 for s in range(lo, hi + 1))


def check(d):
    n, M = d["n"], d["M"]
    cls = all_classes(n, M)
    wu = {int(k): Fr(v) for k, v in d["upper"]["w"].items()}
    wl = {int(k): Fr(v) for k, v in d["lower"]["w"].items()}
    assert set(wu) == set(wl) == set(range(1, n + 1))
    U, L = bound(n, cls, wu, 1), bound(n, cls, wl, -1)
    assert U == Fr(d["upper"]["U"]) and L == Fr(d["lower"]["L"])
    return excluded(n, L, U), L, U


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        d = json.load(open(sys.argv[2]))
        ok, L, U = check(d)
        print(d["n"], d["M"], f"L={float(L):.6f} U={float(U):.6f}", "EXCLUDED" if ok else "NOT_EXCLUDED")
        sys.exit(0 if ok else 1)
    n, M = int(sys.argv[1]), int(sys.argv[2])
    cls = all_classes(n, M)
    pts = list(range(1, n + 1))
    wu, U = best_exact(n, pts, cls, 1)
    wl, L = best_exact(n, pts, cls, -1)
    d = {"n": n, "M": M, "claim": f"no IRDCS of [1,{n}] has every modulus >= {M}",
         "upper": {"U": str(U), "w": {str(x): str(v) for x, v in wu.items()}},
         "lower": {"L": str(L), "w": {str(x): str(v) for x, v in wl.items()}}}
    ok, _, _ = check(d)
    d["excluded"] = ok
    print(n, M, f"L={float(L):.6f} U={float(U):.6f}", "EXCLUDED" if ok else "NOT_EXCLUDED", flush=True)
    if ok:
        (HERE / f"parity_N{n:03d}_M{M:03d}.json").write_text(json.dumps(d) + "\n")
