"""Type-system lane-template search, version with residue classes of the modulus mod a prime q (exploratory).

Type T = (P, R, mu): P a set of capped (v2, v3) cells as in typesys.py, R a set of nonzero residues mod Q (every
modulus in the family is prime to Q and lies in R mod Q), mu a lower bound. Lifting by d (d | L, L = 2^a 3^b, Q >= 5)
multiplies residues by d. Two lifted lane sets intersect iff their cell sets meet AND their residue sets meet, because
the part of a modulus prime to 6Q can be chosen freely.
"""
import itertools
from ortools.sat.python import cp_model
from typesys import X, Y, XE, YE, v, cell, expand, divisors

Q = 5

def in_type(q, T):
    P, R, mu = T
    return q >= mu and cell(q) in P and q % Q in R

def atoms(T, d=1):
    P, R, mu = T
    cells = expand(P, v(2, d), v(3, d))
    res = {(r * d) % Q for r in R}
    return cells, frozenset(res)

def template(T, lib, L, time_limit=20.0):
    P, R, mu = T
    EP = expand(P)
    ds = [d for d in divisors(L) if d >= 2]
    m = cp_model.CpModel()
    single, lane, lanes_by_dt = {}, {}, {}
    for d in ds:
        sing_ok = in_type(d, T)
        adm = []
        for U in lib:
            if d * U[2] < mu:
                continue
            c, rs = atoms(U, d)
            if not c <= EP or not rs <= R:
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
    byatom = {}
    for key in lused:
        d, U = key
        c, rs = atoms(U, d)
        for cc in c:
            for r in rs:
                byatom.setdefault((cc, r), []).append(lused[key])
    for vs in byatom.values():
        if len(vs) > 1:
            m.AddAtMostOne(vs)
    for d in sused:
        for (d2, U) in lused:
            if d % d2 == 0 and in_type(d // d2, U):
                m.AddBoolOr([sused[d].Not(), lused[d2, U].Not()])
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = time_limit
    s.parameters.num_workers = 1
    st = s.Solve(m)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        res = [('S', d, r, None) for (d, r), var in single.items() if s.Value(var)]
        res += [('L', d, r, U) for (d, r, U), var in lane.items() if s.Value(var)]
        return 'SAT', sorted(res, key=lambda t: (t[1], t[2]))
    return ('UNSAT' if st == cp_model.INFEASIBLE else 'UNKNOWN'), None

def fmt_type(T):
    P, R, mu = T
    return '{' + ','.join(f'{x}{"+" if x == X else ""}/{y}{"+" if y == Y else ""}' for x, y in sorted(P)) + '}' + \
        f'r{"".join(map(str, sorted(R)))}>={mu}'

def pattern_choices():
    xs = {'all': (0, 1, 2, 3), '0': (0,), '1+': (1, 2, 3), '1': (1,), '2+': (2, 3)}
    ys = {'all': (0, 1, 2), '0': (0,), '1+': (1, 2), '1': (1,), '2+': (2,)}
    return [frozenset(itertools.product(a, b)) for a in xs.values() for b in ys.values()]

def residue_choices():
    if Q == 5:
        return [frozenset(s) for s in ({1, 2, 3, 4}, {1, 4}, {2, 3}, {1}, {2}, {3}, {4})]
    raise ValueError

def library(mus):
    return [(P, R, mu) for P in pattern_choices() for R in residue_choices() for mu in mus]
