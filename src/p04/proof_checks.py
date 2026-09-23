#!/usr/bin/env python3
"""Computational checks supporting research/P04_PROOF_ATTEMPT.md.

Independent of the production solver: own class generator, own CP-SAT model
(num_workers = 1), own plain verifier.  Every function documents which claim of
P04_PROOF_ATTEMPT.md it tests.

A cover of length n: pairs (a, m), 1 <= a <= m, distinct m >= 2, whose classes
S(a, m) = {a, a+m, ...} ∩ [1, n] partition [1, n]; H-cover: every |S| >= H.
"""
from __future__ import annotations

import itertools
import sys
import time
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from ortools.sat.python import cp_model


def cls(a: int, m: int, n: int) -> Tuple[int, ...]:
    return tuple(range(a, n + 1, m))


def candidates(n: int, H: int, moduli: Optional[Iterable[int]] = None):
    out = []
    ms = range(2, n + 1) if moduli is None else moduli
    for m in ms:
        for a in range(1, m + 1):
            S = cls(a, m, n)
            if len(S) >= H:
                out.append((a, m, S))
    return out


def verify(n: int, classes: Sequence[Tuple[int, int]], H: int) -> bool:
    """Plain definition-level verifier."""
    ms = [m for _, m in classes]
    if len(set(ms)) != len(ms) or min(ms) < 2:
        return False
    cnt = [0] * (n + 1)
    for a, m in classes:
        hit = [x for x in range(1, n + 1) if (x - a) % m == 0]
        if len(hit) < H:
            return False
        for x in hit:
            cnt[x] += 1
    return all(cnt[x] == 1 for x in range(1, n + 1))


def build(n: int, H: int, extra=None, moduli=None):
    cands = candidates(n, H, moduli)
    md = cp_model.CpModel()
    y = [md.NewBoolVar(f"y{a}_{m}") for a, m, _ in cands]
    cover: Dict[int, list] = {x: [] for x in range(1, n + 1)}
    bymod: Dict[int, list] = {}
    for i, (a, m, S) in enumerate(cands):
        for x in S:
            cover[x].append(i)
        bymod.setdefault(m, []).append(i)
    for x in range(1, n + 1):
        md.AddExactlyOne([y[i] for i in cover[x]])
    for m, idx in bymod.items():
        md.AddAtMostOne([y[i] for i in idx])
    if extra is not None:
        extra(md, y, cands)
    return md, y, cands


def solve(md, time_limit=240.0):
    s = cp_model.CpSolver()
    s.parameters.num_workers = 1
    s.parameters.max_time_in_seconds = time_limit
    st = s.Solve(md)
    return s, st


def min_short_classes(n: int, time_limit=240.0):
    """Minimum number of 2-hit classes over all H=2 covers of length n."""
    md, y, cands = build(n, 2)
    md.Minimize(sum(y[i] for i, (a, m, S) in enumerate(cands) if len(S) == 2))
    s, st = solve(md, time_limit)
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None, s.StatusName(st), []
    sol = [(a, m) for i, (a, m, S) in enumerate(cands) if s.Value(y[i])]
    assert verify(n, sol, 2)
    return int(s.ObjectiveValue()), s.StatusName(st), sol


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "minshort":
        for n in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
            t = time.time()
            v, st, sol = min_short_classes(n, float(sys.argv[4]) if len(sys.argv) > 4 else 240)
            short = [(a, m, cls(a, m, n)) for a, m in sol if len(cls(a, m, n)) == 2]
            print(n, v, st, f"{time.time()-t:.1f}s", "short:", short, flush=True)
            print("   cover:", sorted(sol, key=lambda c: c[1]), flush=True)


def exact_cover_maxmod(n: int, M: int, time_limit=240.0, H: int = 1, extra=None):
    """Is there an exact cover of [1,n] by classes (a,m), 1<=a<=m<=M, distinct m>=2,
    each with >= H points in [1,n]?  (Conjecture L(M) <= 2M in P04_PROOF_ATTEMPT.md.)"""
    md, y, cands = build(n, H, extra=extra, moduli=range(2, M + 1))
    s, st = solve(md, time_limit)
    sol = None
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        sol = [(a, m) for i, (a, m, S) in enumerate(cands) if s.Value(y[i])]
        assert verify(n, sol, H)
    return s.StatusName(st), sol, s.WallTime()


if __name__ == "__main__" and sys.argv[1] == "qprime":
    # n = 2M+1, moduli <= M
    for M in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
        n = 2 * M + 1
        st, sol, wt = exact_cover_maxmod(n, M, float(sys.argv[4]) if len(sys.argv) > 4 else 240)
        print(f"M={M} n={n} {st} {wt:.1f}s {sol}", flush=True)


def two_sided(n: int, Q1: int, Q2: int, H: int = 3, time_limit=120.0):
    """Relaxation: classes with >= H hits, distinct moduli, pairwise disjoint on [1,n];
    exact cover required only on [1,Q1] and [n-Q2+1, n]."""
    cands = candidates(n, H)
    md = cp_model.CpModel()
    y = [md.NewBoolVar("") for _ in cands]
    cover = {x: [] for x in range(1, n + 1)}
    bymod = {}
    for i, (a, m, S) in enumerate(cands):
        for x in S:
            cover[x].append(i)
        bymod.setdefault(m, []).append(i)
    for x in range(1, n + 1):
        lits = [y[i] for i in cover[x]]
        if x <= Q1 or x > n - Q2:
            md.AddExactlyOne(lits)
        else:
            md.AddAtMostOne(lits)
    for m, idx in bymod.items():
        md.AddAtMostOne([y[i] for i in idx])
    s, st = solve(md, time_limit)
    return s.StatusName(st)


if __name__ == "__main__" and sys.argv[1] == "twosided":
    # minimal symmetric Q with two_sided(n, Q, Q) infeasible
    for n in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
        lo, hi = 0, n // 2 + 1   # two_sided(n, hi, hi) = full problem (infeasible, known for n<=81)
        res = {}
        while hi - lo > 1:
            mid = (lo + hi) // 2
            st = two_sided(n, mid, mid)
            res[mid] = st
            if st == "INFEASIBLE":
                hi = mid
            elif st in ("OPTIMAL", "FEASIBLE"):
                lo = mid
            else:
                print(n, "UNKNOWN at", mid, flush=True); break
        print(f"n={n} Qmin={hi} ({hi/n:.3f} n)  probes={res}", flush=True)


def h3_minmod(n: int, mmin: int, time_limit=120.0, H: int = 3):
    """H-cover of [1,n] using only moduli >= mmin."""
    md, y, cands = build(n, H, moduli=range(max(2, mmin), n + 1))
    s, st = solve(md, time_limit)
    sol = None
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        sol = [(a, m) for i, (a, m, S) in enumerate(cands) if s.Value(y[i])]
        assert verify(n, sol, H)
    return s.StatusName(st), sol, s.WallTime()


if __name__ == "__main__" and sys.argv[1] == "minmod":
    # all moduli > n/c  (i.e. every class has at most c-1 hits)
    c = float(sys.argv[2])
    for n in range(int(sys.argv[3]), int(sys.argv[4]) + 1):
        mmin = int(n / c) + 1
        st, sol, wt = h3_minmod(n, mmin, float(sys.argv[5]) if len(sys.argv) > 5 else 60)
        print(f"c={c} n={n} mmin={mmin} {st} {wt:.2f}s {sol}", flush=True)


def mt_cover(n: int, time_limit=120.0, lo_frac=(1, 3), hi_frac=(2, 3)):
    """H=2 cover in which every start a satisfies 3a <= n and every end e satisfies
    3e >= 2n+3 (the positional consequences of H=3, Lemma 1.2).  Relaxation of H=3."""
    cands = [c for c in candidates(n, 2)
             if 3 * c[0] <= n and 3 * c[2][-1] >= 2 * n + 3]
    md = cp_model.CpModel()
    y = [md.NewBoolVar("") for _ in cands]
    cover = {x: [] for x in range(1, n + 1)}
    bymod = {}
    for i, (a, m, S) in enumerate(cands):
        for x in S:
            cover[x].append(i)
        bymod.setdefault(m, []).append(i)
    for x in range(1, n + 1):
        md.AddExactlyOne([y[i] for i in cover[x]])
    for m, idx in bymod.items():
        md.AddAtMostOne([y[i] for i in idx])
    s, st = solve(md, time_limit)
    sol = None
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        sol = [(a, m) for i, (a, m, S) in enumerate(cands) if s.Value(y[i])]
        assert verify(n, sol, 2)
    return s.StatusName(st), sol, s.WallTime()


if __name__ == "__main__" and sys.argv[1] == "mt":
    for n in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
        st, sol, wt = mt_cover(n, float(sys.argv[4]) if len(sys.argv) > 4 else 120)
        short = None if sol is None else [(a, m) for a, m in sol if len(cls(a, m, n)) == 2]
        print(f"n={n} {st} {wt:.2f}s short={short} cover={sol}", flush=True)


def window_relax(n: int, exact_pts, H: int = 3, mmin: int = 2, time_limit=60.0, mmax=None):
    """Classes with >= H hits and moduli in [mmin, mmax], distinct moduli, pairwise disjoint
    on [1,n]; exact cover required only on the points in exact_pts."""
    hi = mmax if mmax is not None else n
    cands = candidates(n, H, range(max(2, mmin), hi + 1))
    md = cp_model.CpModel()
    y = [md.NewBoolVar("") for _ in cands]
    cover = {x: [] for x in range(1, n + 1)}
    bymod = {}
    for i, (a, m, S) in enumerate(cands):
        for x in S:
            cover[x].append(i)
        bymod.setdefault(m, []).append(i)
    ex = set(exact_pts)
    for x in range(1, n + 1):
        lits = [y[i] for i in cover[x]]
        if x in ex:
            if not lits:
                return "INFEASIBLE"
            md.AddExactlyOne(lits)
        elif len(lits) > 1:
            md.AddAtMostOne(lits)
    for m, idx in bymod.items():
        md.AddAtMostOne([y[i] for i in idx])
    s, st = solve(md, time_limit)
    return s.StatusName(st)


def shrink_core(n, pts, test):
    """Deletion-based minimal infeasible subset of pts (test(pts) -> True if infeasible)."""
    core = list(pts)
    i = 0
    while i < len(core):
        trial = core[:i] + core[i + 1:]
        if test(trial):
            core = trial
        else:
            i += 1
    return core


if __name__ == "__main__" and sys.argv[1] == "core":
    # minimal infeasible exact-point set for H=3 with moduli > n/c
    c = float(sys.argv[2])
    for n in range(int(sys.argv[3]), int(sys.argv[4]) + 1):
        mmin = int(n / c) + 1
        test = lambda P: window_relax(n, P, 3, mmin) == "INFEASIBLE"
        if not test(range(1, n + 1)):
            print(n, "feasible/unknown"); continue
        core = shrink_core(n, range(1, n + 1), test)
        print(f"c={c} n={n} mmin={mmin} core={core}  (n/3={n/3:.1f}, 2n/3={2*n/3:.1f})", flush=True)


def lp_feasible(n: int, H: int = 3, mmin: int = 2, exact_pts=None, mmax=None):
    """LP relaxation (GLOP) of the exact-cover model: y in [0,1], exact rows on exact_pts
    (default all points), <= 1 elsewhere, sum_a y_(a,m) <= 1.  Returns (feasible, duals)."""
    from ortools.linear_solver import pywraplp
    hi = mmax if mmax is not None else n
    cands = candidates(n, H, range(max(2, mmin), hi + 1))
    lp = pywraplp.Solver.CreateSolver("GLOP")
    y = [lp.NumVar(0, 1, "") for _ in cands]
    ex = set(range(1, n + 1)) if exact_pts is None else set(exact_pts)
    rows = {}
    for x in range(1, n + 1):
        terms = [y[i] for i, c in enumerate(cands) if x in c[2]]
        if x in ex:
            rows[x] = lp.Add(sum(terms) == 1) if terms else None
            if not terms:
                return False, None
        elif terms:
            rows[x] = lp.Add(sum(terms) <= 1)
    mrows = {}
    for m in sorted(set(c[1] for c in cands)):
        mrows[m] = lp.Add(sum(y[i] for i, c in enumerate(cands) if c[1] == m) <= 1)
    lp.Minimize(0)
    st = lp.Solve()
    return st == pywraplp.Solver.OPTIMAL, None


if __name__ == "__main__" and sys.argv[1] == "lp":
    c = float(sys.argv[2])
    out = []
    for n in range(int(sys.argv[3]), int(sys.argv[4]) + 1):
        mmin = int(n / c) + 1 if c > 0 else 2
        f, _ = lp_feasible(n, 3, mmin)
        out.append(f"{n}:{'F' if f else 'I'}")
    print(f"c={c}", " ".join(out), flush=True)


def lp_phase1_dual(n: int, H: int = 3, mmin: int = 2, mmax=None):
    """Phase-1 LP: min sum_x s_x s.t. cover(x) + s_x = 1, sum_a y_(a,m) <= 1.
    Returns (optimal value, w (dict x->dual), u (dict m->dual))."""
    from ortools.linear_solver import pywraplp
    hi = mmax if mmax is not None else n
    cands = candidates(n, H, range(max(2, mmin), hi + 1))
    lp = pywraplp.Solver.CreateSolver("GLOP")
    y = [lp.NumVar(0, lp.infinity(), "") for _ in cands]
    s = {x: lp.NumVar(0, lp.infinity(), "") for x in range(1, n + 1)}
    rows = {}
    for x in range(1, n + 1):
        rows[x] = lp.Add(sum(y[i] for i, c in enumerate(cands) if x in c[2]) + s[x] == 1)
    mrows = {}
    for m in sorted(set(c[1] for c in cands)):
        mrows[m] = lp.Add(sum(y[i] for i, c in enumerate(cands) if c[1] == m) <= 1)
    lp.Minimize(sum(s.values()))
    lp.Solve()
    return lp.Objective().Value(), {x: rows[x].dual_value() for x in rows}, {m: mrows[m].dual_value() for m in mrows}


if __name__ == "__main__" and sys.argv[1] == "dual":
    c = float(sys.argv[2])
    for n in [int(v) for v in sys.argv[3:]]:
        mmin = int(n / c) + 1
        val, w, u = lp_phase1_dual(n, 3, mmin)
        print(f"n={n} mmin={mmin} phase1={val:.4f}")
        print("  w:", " ".join(f"{x}:{w[x]:.3g}" for x in range(1, n + 1)))
        print("  u:", " ".join(f"{m}:{u[m]:.3g}" for m in sorted(u)))


def left_end_pure(n: int, L: int, mmin: int, H: int = 3, time_limit=60.0, mmax=None, disjoint_outside=False):
    """Pure left-end problem: exact cover of [1,L] by the traces S(a,m) ∩ [1,L] of classes
    with >= H points in [1,n] (a + (H-1) m <= n), distinct moduli in [mmin, mmax].
    Overlaps outside [1,L] are allowed unless disjoint_outside."""
    hi = mmax if mmax is not None else n
    cands = [c for c in candidates(n, H, range(max(2, mmin), hi + 1)) if c[0] <= L]
    md = cp_model.CpModel()
    y = [md.NewBoolVar("") for _ in cands]
    cover = {x: [] for x in range(1, n + 1)}
    bymod = {}
    for i, (a, m, S) in enumerate(cands):
        for x in S:
            cover[x].append(i)
        bymod.setdefault(m, []).append(i)
    for x in range(1, L + 1):
        if not cover[x]:
            return "INFEASIBLE"
        md.AddExactlyOne([y[i] for i in cover[x]])
    if disjoint_outside:
        for x in range(L + 1, n + 1):
            if len(cover[x]) > 1:
                md.AddAtMostOne([y[i] for i in cover[x]])
    for m, idx in bymod.items():
        md.AddAtMostOne([y[i] for i in idx])
    s, st = solve(md, time_limit)
    return s.StatusName(st)


if __name__ == "__main__" and sys.argv[1] == "leftend":
    c = float(sys.argv[2]); dis = len(sys.argv) > 5 and sys.argv[5] == "dis"
    for n in range(int(sys.argv[3]), int(sys.argv[4]) + 1):
        mmin = int(n / c) + 1
        lo, hi = 0, n // 2   # find minimal L with infeasible
        if left_end_pure(n, hi, mmin, disjoint_outside=dis) != "INFEASIBLE":
            print(f"n={n} mmin={mmin} feasible even at L={hi}", flush=True); continue
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if left_end_pure(n, mid, mmin, disjoint_outside=dis) == "INFEASIBLE":
                hi = mid
            else:
                lo = mid
        print(f"c={c} n={n} mmin={mmin} Lmin={hi} ({hi/n:.3f}n)", flush=True)


def lp_with_pair_cliques(n: int, H: int = 3, mmin: int = 2):
    """LP relaxation plus clique cuts: for moduli m != m', let B = {m'-classes meeting
    every valid m-class}; then sum_a y_(a,m) + sum_{b in B} y_(b,m') <= 1 (valid for 0/1
    points since all these classes pairwise conflict).  Returns True if LP feasible."""
    from ortools.linear_solver import pywraplp
    cands = candidates(n, H, range(max(2, mmin), n + 1))
    lp = pywraplp.Solver.CreateSolver("GLOP")
    y = [lp.NumVar(0, 1, "") for _ in cands]
    for x in range(1, n + 1):
        lp.Add(sum(y[i] for i, c in enumerate(cands) if x in c[2]) == 1)
    bymod = {}
    for i, c in enumerate(cands):
        bymod.setdefault(c[1], []).append(i)
    ncuts = 0
    for m, idx in bymod.items():
        lp.Add(sum(y[i] for i in idx) <= 1)
        res_m = {cands[i][0] % m for i in idx}   # residues of valid m-classes
        for m2, idx2 in bymod.items():
            if m2 == m:
                continue
            B = [j for j in idx2 if res_m <= {x % m for x in cands[j][2]}]
            if B:
                lp.Add(sum(y[i] for i in idx) + sum(y[j] for j in B) <= 1)
                ncuts += 1
    lp.Minimize(0)
    st = lp.Solve()
    return st == pywraplp.Solver.OPTIMAL, ncuts


if __name__ == "__main__" and sys.argv[1] == "lpclique":
    out = []
    for n in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
        f, k = lp_with_pair_cliques(n)
        out.append(f"{n}:{'F' if f else 'I'}({k})")
        print(out[-1], flush=True)


# ---------------------------------------------------------------------------
# Theorem B (P04_PROOF_ATTEMPT.md): no (even fractional) H=3 cover with all moduli > n/5.
# Certificate: w(xi) = min(1, 5 dist(xi, {0, 1/2, 1})),  Ubar(mu) piecewise linear.
# ---------------------------------------------------------------------------
from fractions import Fraction as Fr


def wB(xi: Fr) -> Fr:
    d = min(abs(xi), abs(xi - Fr(1, 2)), abs(1 - xi))
    return min(Fr(1), 5 * d)


def UbarB(mu: Fr) -> Fr:
    if mu <= Fr(3, 10):
        return 5 - 10 * mu
    if mu <= Fr(2, 5):
        return Fr(7, 2) - 5 * mu
    return Fr(15, 2) - 15 * mu


def check_theorem_B(nmax: int, full_class_check_upto: int = 0):
    """For n = 1..nmax: A(n) = sum_x w(x/n) > B(n) = sum_{n/5 < m <= (n-1)/2} Ubar(m/n)
    (exact rationals).  For n <= full_class_check_upto also verify the class bound
    W(a,m) <= Ubar(m/n) for every valid class directly.  Returns min over n of A-B."""
    worst = None
    bad = []
    for n in range(1, nmax + 1):
        A = sum(wB(Fr(x, n)) for x in range(1, n + 1))
        m0 = max(2, n // 5 + 1)
        B = sum(UbarB(Fr(m, n)) for m in range(m0, (n - 1) // 2 + 1))
        if n <= full_class_check_upto:
            for m in range(m0, (n - 1) // 2 + 1):
                ub = UbarB(Fr(m, n))
                for a in range(1, m + 1):
                    if a + 2 * m > n:
                        break
                    Wc = sum(wB(Fr(x, n)) for x in range(a, n + 1, m))
                    assert Wc <= ub, (n, a, m, Wc, ub)
        if m0 > (n - 1) // 2:
            continue  # no class with >= 3 hits and modulus > n/5 exists: statement vacuous
        diff = A - B
        if diff <= 0:
            bad.append(n)
            continue
        if worst is None or diff / n < worst[1]:
            worst = (n, diff / n)
    return worst, bad


def vertex_check_B():
    """Exact check of F(alpha,mu) <= Ubar(mu) on the closed domain
    1/5 <= mu <= 1/2, 0 <= alpha <= 1 - 2 mu, via all vertices of the line arrangement
    (F - Ubar is affine on each cell; F is continuous since w(0) = w(1) = 0)."""
    bps = [Fr(0), Fr(1, 5), Fr(3, 10), Fr(1, 2), Fr(7, 10), Fr(4, 5), Fr(1)]
    lines = []  # (p, q, r): p*alpha + q*mu = r
    for j in range(0, 6):
        for b in bps:
            lines.append((Fr(1), Fr(j), b))
    for mu in [Fr(1, 5), Fr(3, 10), Fr(2, 5), Fr(1, 2)]:
        lines.append((Fr(0), Fr(1), mu))
    lines.append((Fr(1), Fr(2), Fr(1)))   # alpha + 2 mu = 1
    lines.append((Fr(1), Fr(0), Fr(0)))   # alpha = 0
    pts = set()
    for i in range(len(lines)):
        for j in range(i + 1, len(lines)):
            p1, q1, r1 = lines[i]; p2, q2, r2 = lines[j]
            det = p1 * q2 - p2 * q1
            if det == 0:
                continue
            al = (r1 * q2 - r2 * q1) / det
            mu = (p1 * r2 - p2 * r1) / det
            if Fr(1, 5) <= mu <= Fr(1, 2) and 0 <= al <= 1 - 2 * mu:
                pts.add((al, mu))
    worst = None
    for al, mu in pts:
        F = sum(wB(al + j * mu) for j in range(0, 6) if al + j * mu <= 1)
        gap = UbarB(mu) - F
        assert gap >= 0, (al, mu, F, UbarB(mu))
        if worst is None or gap < worst[0]:
            worst = (gap, al, mu)
    return len(pts), worst


if __name__ == "__main__" and sys.argv[1] == "thmB":
    print("vertex check (#vertices, min gap):", vertex_check_B(), flush=True)
    print("A(n)-B(n)>0 for n<=%s; worst (n,(A-B)/n) =" % sys.argv[2],
          check_theorem_B(int(sys.argv[2]), int(sys.argv[3])), flush=True)


def mt_min_short(n: int, time_limit=60.0, cap=None):
    """Among IRDCS satisfying the positional H=3 constraints (3a <= n, 3e >= 2n+3 for
    every class), minimise the number of 2-hit classes (or, with cap, find one with <= cap)."""
    cands = [c for c in candidates(n, 2) if 3 * c[0] <= n and 3 * c[2][-1] >= 2 * n + 3]
    md = cp_model.CpModel()
    y = [md.NewBoolVar("") for _ in cands]
    cover = {x: [] for x in range(1, n + 1)}
    bymod = {}
    for i, (a, m, S) in enumerate(cands):
        for x in S:
            cover[x].append(i)
        bymod.setdefault(m, []).append(i)
    for x in range(1, n + 1):
        md.AddExactlyOne([y[i] for i in cover[x]])
    for m, idx in bymod.items():
        md.AddAtMostOne([y[i] for i in idx])
    short = sum(y[i] for i, c in enumerate(cands) if len(c[2]) == 2)
    if cap is None:
        md.Minimize(short)
    else:
        md.Add(short <= cap)
    s, st = solve(md, time_limit)
    sol = None
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        sol = [(a, m) for i, (a, m, S) in enumerate(cands) if s.Value(y[i])]
        assert verify(n, sol, 2)
    val = None if sol is None else sum(1 for a, m in sol if len(cls(a, m, n)) == 2)
    return s.StatusName(st), val, sol


if __name__ == "__main__" and sys.argv[1] == "mtmin":
    for n in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
        st, val, sol = mt_min_short(n, float(sys.argv[4]))
        print(f"n={n} {st} min_short={val} cover={sol}", flush=True)
