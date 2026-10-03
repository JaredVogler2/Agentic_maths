#!/usr/bin/env python3
"""Independent checker for PS-L030 (1,2-TSP subtour-LP gap per vertex class).  Standard library + numpy + ortools.

Written separately from work/gap12.c (different language, different algorithm: explicit tour enumeration, no linear
forests, no zeta transform, no branch and bound).

V1  every vertex in data/vertices{6..9}.txt satisfies the degree equations and ALL subtour constraints (brute force
    over all vertex subsets), with exact fractions.
V2  for n = 6..9, for every vertex x, the exact max over E1 within supp(x) of OPT(E1)/c.x, where
    OPT(E1) = 2n - max over Hamiltonian cycles T of |T cap E1| (explicit enumeration of all (n-1)!/2 tours),
    equals the per-vertex value printed by gap12 Z (work/runs/Z_n{n}.out).
V3  witness instances for n = 9..12 (worst E1 from the gap12 runs): with c = 1 on E1 and 2 elsewhere, the subtour LP
    optimum (GLOP + exact brute-force subtour separation) equals c.x, and OPT(c) (Held-Karp DP) equals the claimed
    numerator, so each witness is a genuine 1,2-TSP instance with gap exactly (n+1)/n (resp. 10/9 at n = 9).
N1  negative controls: a corrupted vertex (one entry shifted) is rejected by V1; a witness with a wrongly claimed ratio
    is rejected by V3.
Prints the number of objects checked in every block (brief section 11) and ALL CHECKS PASSED at the very end.
"""
import itertools, re, sys, pathlib
from fractions import Fraction as Fr
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WORK = HERE.parent / "work"
FAIL = []


def read_vertices(n):
    out = []
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    for line in open(WORK / "data" / f"vertices{n}.txt"):
        if line.startswith("c") or not line.strip():
            continue
        vals = [Fr(t) for t in line.split()]
        assert len(vals) == len(edges)
        out.append({e: v for e, v in zip(edges, vals) if v != 0})
    return out


def in_subtour_polytope(n, x):
    for v in range(n):
        if sum(val for (a, b), val in x.items() if v in (a, b)) != 2:
            return False
    for r in range(2, n - 1):
        for S in itertools.combinations(range(n), r):
            Ss = set(S)
            cut = sum(val for (a, b), val in x.items() if (a in Ss) != (b in Ss))
            if cut < 2:
                return False
    return True


def tours(n):
    for perm in itertools.permutations(range(1, n)):
        if perm[0] < perm[-1]:
            cyc = (0,) + perm
            yield [tuple(sorted((cyc[k], cyc[(k + 1) % n]))) for k in range(n)]


def exact_gap_vertex(n, x, tour_list):
    supp = sorted(x)
    m = len(supp)
    idx = {e: k for k, e in enumerate(supp)}
    masks = set()
    for T in tour_list:
        mk = 0
        for e in T:
            if e in idx:
                mk |= 1 << idx[e]
        masks.add(mk)
    masks = np.array(sorted(masks), dtype=np.int64)
    E1 = np.arange(1 << m, dtype=np.int64)
    best = np.zeros(1 << m, dtype=np.int64)
    for mk in masks:
        v = E1 & mk
        c = np.zeros_like(v)
        while True:  # popcount
            nz = v != 0
            if not nz.any():
                break
            c += nz
            v &= v - 1
        np.maximum(best, c, out=best)
    D = 1
    for val in x.values():
        D = D * val.denominator // np.gcd(D, val.denominator)
    xD = [int(x[e] * D) for e in supp]
    xs = np.zeros(1 << m, dtype=np.int64)
    for k in range(m):
        xs[E1 >> k & 1 == 1] += xD[k]
    num = (2 * n - best) * D
    den = 2 * n * D - xs
    bestr = Fr(0)
    # exact comparison: find candidates by float, then confirm exactly
    r = num / den
    top = np.flatnonzero(r >= r.max() - 1e-12)
    for t in top:
        bestr = max(bestr, Fr(int(num[t]), int(den[t])))
    return bestr


def held_karp(n, cost):
    INF = 10 ** 9
    dp = [[INF] * n for _ in range(1 << n)]
    dp[1][0] = 0
    for S in range(1, 1 << n):
        if not S & 1:
            continue
        for v in range(n):
            if dp[S][v] >= INF or not S >> v & 1:
                continue
            for u in range(n):
                if S >> u & 1:
                    continue
                T = S | 1 << u
                c = dp[S][v] + cost[v][u]
                if c < dp[T][u]:
                    dp[T][u] = c
    full = (1 << n) - 1
    return min(dp[full][v] + cost[v][0] for v in range(1, n))


def subtour_lp(n, cost):
    from ortools.linear_solver import pywraplp
    s = pywraplp.Solver.CreateSolver("GLOP")
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    xv = {e: s.NumVar(0, 1, str(e)) for e in edges}
    for v in range(n):
        s.Add(sum(xv[e] for e in edges if v in e) == 2)
    s.Minimize(sum(cost[i][j] * xv[(i, j)] for (i, j) in edges))
    for _ in range(200):
        s.Solve()
        val = {e: xv[e].solution_value() for e in edges}
        added = 0
        for r in range(2, n // 2 + 1):  # brute-force separation (n <= 12)
            for S in itertools.combinations(range(n), r):
                Ss = set(S)
                cut = sum(val[e] for e in edges if (e[0] in Ss) != (e[1] in Ss))
                if cut < 2 - 1e-9:
                    s.Add(sum(xv[e] for e in edges if (e[0] in Ss) != (e[1] in Ss)) >= 2)
                    added += 1
                    if added > 50:
                        break
            if added > 50:
                break
        if not added:
            return s.Objective().Value()
    raise RuntimeError("separation did not converge")


def read_witnesses(n, path):
    """Return (vertex index, ratio, E1 edge list) lines from a gap12 output file."""
    out = []
    for line in open(path):
        m = re.match(r"(?:V|HIT) idx=(\d+) .*?ratio=(\d+)/(\d+) E1=(.*)", line)
        if m:
            E1 = [tuple(sorted((int(a) - 1, int(b) - 1))) for a, b in re.findall(r"(\d+)-(\d+)", m[4])]
            out.append((int(m[1]), Fr(int(m[2]), int(m[3])), E1))
    return out


def check_witness(n, x, ratio, E1):
    cost = [[2] * n for _ in range(n)]
    for (a, b) in E1:
        cost[a][b] = cost[b][a] = 1
    cx = sum(val * cost[a][b] for (a, b), val in x.items())
    opt = held_karp(n, cost)
    lp = subtour_lp(n, cost)
    ok = (Fr(opt) / cx == ratio) and abs(lp - float(cx)) < 1e-7
    return ok, opt, cx, lp


def main():
    # V1 + N1a
    cnt = 0
    for n in range(6, 10):
        for x in read_vertices(n):
            cnt += 1
            if not in_subtour_polytope(n, x):
                FAIL.append(f"V1 n={n}")
    print(f"V1: {cnt} vertex classes (n=6..9) satisfy degree + all subtour constraints exactly")
    x = dict(read_vertices(8)[0])
    e = next(iter(x))
    x[e] -= Fr(1, 2)
    if in_subtour_polytope(8, x):
        FAIL.append("N1a corrupted vertex accepted")
    else:
        print("N1a: corrupted vertex rejected (good)")
    # V2
    total = 0
    for n in range(6, 10):
        tl = list(tours(n))
        zvals = {i: r for i, r, _ in read_witnesses(n, WORK / "runs" / f"Z_n{n}.out")}
        verts = read_vertices(n)
        mx = Fr(0)
        for i, x in enumerate(verts):
            g = exact_gap_vertex(n, x, tl)
            mx = max(mx, g)
            total += 1
            if zvals.get(i) != g:
                FAIL.append(f"V2 n={n} idx={i} python={g} C={zvals.get(i)}")
        print(f"V2: n={n}: {len(verts)} vertex classes, {len(tl)} tours each; per-vertex max ratios agree with gap12 Z; "
              f"gap_n = {mx}")
    print(f"V2: {total} vertex classes checked in total")
    # V3 + N1b
    wit = []
    for n in (9, 10, 11):
        verts = read_vertices(n)
        for i, r, E1 in read_witnesses(n, WORK / "runs" / f"Z_n{n}.out"):
            if r == Fr(n + 1, n):
                wit.append((n, verts[i], r, E1, i))
    n12 = WORK / "runs" / "n12_witnesses.txt"
    if n12.exists():
        for line in open(n12):
            if line.startswith("c") or not line.strip():
                continue
            vals, wl = line.split("|")
            edges = [(i, j) for i in range(12) for j in range(i + 1, 12)]
            x = {e: Fr(v) for e, v in zip(edges, vals.split()) if Fr(v) != 0}
            m = re.match(r"\s*(?:HIT) idx=(\d+) .*?ratio=(\d+)/(\d+) E1=(.*)", wl)
            E1 = [tuple(sorted((int(a) - 1, int(b) - 1))) for a, b in re.findall(r"(\d+)-(\d+)", m[4])]
            wit.append((12, x, Fr(int(m[2]), int(m[3])), E1, int(m[1])))
    for n, x, r, E1, i in wit:
        ok, opt, cx, lp = check_witness(n, x, r, E1)
        if not ok:
            FAIL.append(f"V3 n={n} idx={i} opt={opt} cx={cx} lp={lp} claimed={r}")
    print(f"V3: {len(wit)} witness instances (n=9..12) confirmed: subtour LP value = c.x, OPT/LP = claimed ratio")
    n, x, r, E1, i = wit[0]
    ok, *_ = check_witness(n, x, r + Fr(1, 100), E1)
    if ok:
        FAIL.append("N1b wrong ratio accepted")
    else:
        print("N1b: witness with wrongly claimed ratio rejected (good)")
    if FAIL:
        print("FAILURES:")
        for f in FAIL:
            print("  ", f)
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
