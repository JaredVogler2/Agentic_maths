"""Type-system lane-template search for IRDCS families (exploratory, MPS question (1)).

A *type* T = (P, mu): P is a set of capped (v2, v3) cells (x in 0..X, X meaning >= X; y in 0..Y, Y meaning >= Y),
mu a lower bound. The family F(T) = "for all large n an IRDCS of [1, n] whose moduli all have (v2, v3) pattern in P
and are >= mu".  A template for T is an exact covering of Z/L (L = 2^a 3^b) by residue classes r mod d, each used as
 * a single class (modulus d, which must lie in T), or
 * a lane r mod d carrying F(T') lifted by d (d*T' must lie inside T and d*mu' >= mu),
with singles pairwise distinct, lanes' lifted modulus sets pairwise disjoint, and no single inside a lifted set.
The P05 lane lemmas (research/P05_PROOF.md Lemma 2.3/2.6) turn a template into a recursion n -> ~n/d.
This script computes the greatest fixed point of "has a template whose lanes are viable" over a type library.
It proves nothing about existence: every surviving type still needs finite base certificates.
"""
import itertools, sys, json, time
from functools import lru_cache
from ortools.sat.python import cp_model

X, Y = 3, 2           # caps: v2 in {0,1,2,>=3}, v3 in {0,1,>=2}
XE, YE = X + 6, Y + 4 # extended grid for exact overlap tests

def v(p, m):
    c = 0
    while m % p == 0:
        m //= p; c += 1
    return c

def cell(q):
    return (min(v(2, q), X), min(v(3, q), Y))

def expand(P, i=0, j=0):
    out = set()
    for (x, y) in P:
        xs = [x + i] if x < X else range(X + i, XE + 1)
        ys = [y + j] if y < Y else range(Y + j, YE + 1)
        for a in xs:
            for b in ys:
                out.add((min(a, XE), min(b, YE)))
    return frozenset(out)

def in_type(q, T):
    P, mu = T
    return q >= mu and cell(q) in P

def divisors(L):
    return [d for d in range(1, L + 1) if L % d == 0]

def template(T, lib, L, time_limit=20.0):
    P, mu = T
    EP = expand(P)
    ds = [d for d in divisors(L) if d >= 2]
    m = cp_model.CpModel()
    single = {}
    lane = {}
    lanes_by_dt = {}
    for d in ds:
        i, j = v(2, d), v(3, d)
        sing_ok = in_type(d, T)
        adm = []
        for U in lib:
            if d * U[1] < mu:
                continue
            if not expand(U[0], i, j) <= EP:
                continue
            adm.append(U)
        for r in range(d):
            if sing_ok:
                single[d, r] = m.NewBoolVar('')
            for U in adm:
                lane[d, r, U] = m.NewBoolVar('')
        for U in adm:
            lanes_by_dt[d, U] = [lane[d, r, U] for r in range(d)]
    for s in range(L):
        terms = [single[d, s % d] for d in ds if (d, s % d) in single]
        terms += [lane[d, s % d, U] for (d, U) in lanes_by_dt]
        m.AddExactlyOne(terms)
    sused = {}
    for d in ds:
        vs = [single[d, r] for r in range(d) if (d, r) in single]
        if vs:
            sused[d] = m.NewBoolVar('')
            m.Add(sum(vs) == sused[d])
    lused = {}
    for key, vs in lanes_by_dt.items():
        lused[key] = m.NewBoolVar('')
        m.Add(sum(vs) == lused[key])
    keys = list(lused)
    bycell = {}
    for key in keys:
        d, U = key
        for c in expand(U[0], v(2, d), v(3, d)):
            bycell.setdefault(c, []).append(lused[key])
    for c, vs in bycell.items():
        if len(vs) > 1:
            m.AddAtMostOne(vs)
    for d in sused:
        for (d2, U) in keys:
            if d % d2 == 0 and in_type(d // d2, U):
                m.AddBoolOr([sused[d].Not(), lused[d2, U].Not()])
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = time_limit
    s.parameters.num_workers = 1
    st = s.Solve(m)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        res = []
        for (d, r), var in single.items():
            if s.Value(var):
                res.append(('S', d, r, None))
        for (d, r, U), var in lane.items():
            if s.Value(var):
                res.append(('L', d, r, U))
        return 'SAT', sorted(res, key=lambda t: (t[1], t[2]))
    return ('UNSAT' if st == cp_model.INFEASIBLE else 'UNKNOWN'), None

def fmt_type(T):
    P, mu = T
    return '{' + ','.join(f'{x}{"+" if x == X else ""}/{y}{"+" if y == Y else ""}' for x, y in sorted(P)) + f'}}>={mu}'

def library(mus):
    xs = list(range(X + 1)); ys = list(range(Y + 1))
    pats = []
    for kx in range(1, len(xs) + 1):
        for Sx in itertools.combinations(xs, kx):
            for ky in range(1, len(ys) + 1):
                for Sy in itertools.combinations(ys, ky):
                    pats.append(frozenset(itertools.product(Sx, Sy)))
    return [(P, mu) for P in pats for mu in mus]

def fixpoint(lib, Ls, time_limit=30.0, log=print):
    alive = set(lib)
    found = {}
    changed = True
    rnd = 0
    while changed:
        rnd += 1
        changed = False
        for T in sorted(alive, key=lambda T: (T[1], len(T[0]), sorted(T[0]))):
            if T not in alive:
                continue
            tpl = found.get(T)
            if tpl and all(U in alive for (_, _, _, U) in tpl[1] if U):
                continue
            ok = False
            cand = [U for U in alive]
            for L in Ls:
                st, res = template(T, cand, L, time_limit)
                if st == 'SAT':
                    found[T] = (L, res); ok = True
                    break
            if not ok:
                alive.discard(T); found.pop(T, None); changed = True
                log(f'round {rnd}: drop {fmt_type(T)} (alive {len(alive)})')
        log(f'round {rnd} done: alive {len(alive)}')
    return alive, found
