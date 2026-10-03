#!/usr/bin/env python3
"""Definition-level checker for PS-L047 (independent of work/A1_fp_transfer/torus_rho.c).

V1  Builds the Friedland-Peled matrix B~(a,b) EXPLICITLY from its definition (entry (S,T) = number of perfect
    matchings of U = T(a,b) minus (S u T), counted by recursive first-vertex pairing on the torus multigraph), and
    checks the transfer identity tr B~^L = #perfect matchings of the 3D torus T(a) x T(b) x T(L), the right side
    counted by a separate bitmask-memo recursion on the 3D multigraph (no transfer matrix).
V2  Computes rho(B~) of the explicit matrix from its exact integer characteristic polynomial (roots isolated in arb)
    and checks that it lies inside the certified [lower, upper] interval printed by torus_rho (runs with <= 2^9 states).
    For larger runs it checks only that lower <= upper and that both are finite and positive.
V3  Reproduces Friedland-Peled 2005 Table 4 values log beta~(a,b) (10 digits) from the certified intervals.
Negative controls: (N1) a matrix with the T(2) multi-edge collapsed to a simple edge must FAIL the FP value check;
(N2) an interval shifted by +1e-6 relative must FAIL V2; (N3) a perturbed matrix entry must FAIL the trace identity.
Every stage prints how many objects it checked and asserts the count is positive.
"""
import functools
import glob
import itertools
import os
import re
import sys

import mpmath
from flint import arb, ctx, fmpz_mat

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, '..', 'work', 'A1_fp_transfer', 'runs')
mpmath.mp.dps = 30
ctx.prec = 200


def torus_edges(dims, simple_two=False):
    """Edge list (with multiplicity) of the torus T(d1) x ... x T(dk): for each vertex and each direction the edge
    {x, x+e}. For d = 2 this gives two parallel edges (the 2-cycle), unless simple_two (negative control)."""
    verts = list(itertools.product(*[range(d) for d in dims]))
    idx = {v: i for i, v in enumerate(verts)}
    edges = []
    for v in verts:
        for k, d in enumerate(dims):
            if d < 2:
                raise ValueError('dimension 1 not allowed')
            if d == 2 and simple_two and v[k] == 1:
                continue
            w = list(v); w[k] = (w[k] + 1) % d
            edges.append((idx[v], idx[tuple(w)]))
    return len(verts), edges


_PM_CACHE = {}


def pm_count(nv, edges, avail_mask):
    """Number of perfect matchings (edges counted with multiplicity) of the sub-multigraph on avail_mask."""
    key = (nv, tuple(edges))
    if key in _PM_CACHE:
        return _PM_CACHE[key](avail_mask)
    adj = [[] for _ in range(nv)]
    for u, w in edges:
        adj[u].append(w); adj[w].append(u)

    @functools.lru_cache(maxsize=None)
    def rec(mask):
        if mask == 0:
            return 1
        v = (mask & -mask).bit_length() - 1
        tot = 0
        for w in adj[v]:
            if w != v and (mask >> w) & 1:
                tot += rec(mask & ~(1 << v) & ~(1 << w))
        return tot
    _PM_CACHE[key] = rec
    return rec(avail_mask)


def explicit_B(a, b, simple_two=False):
    nv, edges = torus_edges((a, b), simple_two)
    full = (1 << nv) - 1
    N = 1 << nv
    B = [[0] * N for _ in range(N)]
    for S in range(N):
        for T in range(N):
            if S & T:
                continue
            B[S][T] = pm_count(nv, edges, full & ~S & ~T)
    return B


def mat_pow_trace(B, L):
    M = fmpz_mat(B)
    P = M ** L
    return sum(int(P[i, i]) for i in range(M.nrows()))


def rho(B):
    """Spectral radius as an arb ball: exact integer characteristic polynomial (flint), roots isolated in arb."""
    roots = fmpz_mat(B).charpoly().complex_roots()
    return max((abs(z) for z, mult in roots), key=lambda r: float(r.mid()))


def parse_runs():
    out = {}
    for f in sorted(glob.glob(os.path.join(RUNS, 't_*_*.out'))):
        for line in open(f):
            m = re.match(r'RESULT a=(\d+) b=(\d+) iters=\d+ checked_states=(\d+) rho_lower (\S+) rho_upper (\S+)', line)
            if m:
                a, b, ns = int(m[1]), int(m[2]), int(m[3])
                out[(a, b)] = (float.fromhex(m[4]), float.fromhex(m[5]), ns)
    return out


def main():
    fails = 0
    # ---- V1 trace identity
    cases = [(2, 2, 2), (2, 2, 3), (2, 2, 4), (2, 3, 2), (3, 2, 3), (2, 2, 6), (2, 4, 2), (3, 3, 2), (2, 3, 4)]
    n1 = 0
    for a, b, L in cases:
        B = explicit_B(a, b)
        lhs = mat_pow_trace(B, L)
        nv, edges = torus_edges((a, b, L))
        rhs = pm_count(nv, edges, (1 << nv) - 1)
        ok = lhs == rhs
        fails += not ok
        n1 += 1
        print(f'V1 trace a={a} b={b} L={L}: tr B^L={lhs} direct PM={rhs} {"OK" if ok else "FAIL"}')
    assert n1 > 0
    print(f'V1 checked {n1} (a,b,L) trace identities')
    # N3 negative control: perturbed entry must break the identity
    B = explicit_B(2, 3); B[0][0] += 1
    nv, edges = torus_edges((2, 3, 2))
    bad = mat_pow_trace(B, 2) != pm_count(nv, edges, (1 << nv) - 1)
    print(f'N3 perturbed-entry control rejected: {bad}'); fails += not bad

    # ---- V2 certified intervals vs explicit eigenvalues
    runs = parse_runs()
    assert runs, 'no run files found'
    n2 = n2big = 0
    for (a, b), (lo, hi, ns) in sorted(runs.items()):
        if not (0 < lo <= hi < float('inf')):
            print(f'V2 FAIL ({a},{b}) interval {lo} {hi}'); fails += 1; continue
        if ns != 2 ** (a * b):
            print(f'V2 FAIL ({a},{b}) checked_states {ns} != 2^{a*b}'); fails += 1
        if a * b <= 9:
            r = rho(explicit_B(a, b))
            ok = bool(arb(lo) <= r.lower()) and bool(r.upper() <= arb(hi))
            # N2: shifted interval must be rejected
            sh = bool(arb(lo) * (1 + 1e-6) <= r.lower()) and bool(r.upper() <= arb(hi) * (1 + 1e-6))
            print(f'V2 ({a},{b}) rho={r.str(16)} in [{lo!r},{hi!r}] {"OK" if ok else "FAIL"}; '
                  f'N2 shifted rejected: {not sh}')
            fails += (not ok) + sh
            n2 += 1
        else:
            n2big += 1
    assert n2 > 0
    print(f'V2 checked {n2} intervals against exact-charpoly spectral radii, {n2big} larger intervals for sanity only')

    # ---- V3 Friedland-Peled 2005 Table 4 (log beta~)
    fp = {(2, 2): 2.292431670, (3, 2): 3.068671222, (4, 2): 4.151763891, (5, 2): 5.119835223,
          (6, 2): 6.161467494, (7, 2): 7.168058989, (3, 3): 3.938705096, (4, 3): 5.365527945,
          (5, 3): 6.635849120, (4, 4): 7.409698288, (6, 3): 7.97716207, (6, 4): 10.98112634}
    n3 = 0
    for (a, b), val in fp.items():
        key = (min(a, b), max(a, b))
        if key not in runs:
            print(f'V3 ({a},{b}) not computed'); continue
        lo, hi, _ = runs[key]
        digits = len(str(val).split('.')[1])
        ok = abs(float(mpmath.log(lo)) - val) <= 1.01 * 10 ** (-digits) and abs(float(mpmath.log(hi)) - val) <= 1.01 * 10 ** (-digits)
        print(f'V3 FP Table 4 ({a},{b}) published {val} ours [{mpmath.nstr(mpmath.log(lo),12)}, '
              f'{mpmath.nstr(mpmath.log(hi),12)}] {"OK" if ok else "FAIL"}')
        fails += not ok; n3 += 1
    assert n3 > 0
    print(f'V3 checked {n3} published Table-4 values')
    # N1: simple-edge convention for T(2) must not reproduce FP (2,2)
    r_simple = rho(explicit_B(2, 2, simple_two=True))
    rej = abs(float(r_simple.log().mid()) - 2.292431670) > 1e-6
    print(f'N1 simple-edge T(2) convention gives log rho={r_simple.log().str(10)}; rejected: {rej}')
    fails += not rej
    print('ALL CHECKS PASSED' if fails == 0 else f'{fails} FAILURES')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
