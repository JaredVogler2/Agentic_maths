#!/usr/bin/env python3
"""Search for sextuple extensions of a rational Diophantine quintuple via triple curves.

For a quintuple Q and a sub-triple T = {a,b,c}, every extension z of Q (i.e.
Q u {z} a sextuple) is the x-coordinate (scaled by 1/abc) of a point of
E_T: y^2 = (ax+1)(bx+1)(cx+1) lying in the coset S + 2E_T(Q).  We cannot compute
E_T(Q) generators here (no PARI/Magma), so we enumerate the subgroup generated
by S and the points P_u of all known elements u compatible with T:
    P = m S + sum_u n_u P_u + t,   |m|, |n_u| <= B,   m + sum n_u odd,
t over the torsion points we can see.  Each candidate z is accepted only after a
direct exact check that Q u {z} is a sextuple (verify_frac.check_tuple).

This is a heuristic *search* (incomplete by design); coverage is recorded as
(triples used, generators, box B).
"""

import time
from fractions import Fraction
from itertools import combinations

try:
    from .ec import TripleCurve
    from .verify_frac import rational_sqrt, check_tuple
except ImportError:
    from ec import TripleCurve
    from verify_frac import rational_sqrt, check_tuple


def compatible(u, v):
    return u != v and u != 0 and v != 0 and rational_sqrt(u * v + 1) is not None


def coset_points(curve, gens, B, torsion, max_points=None):
    """Yield points m S + sum n_i gens[i] + t with the parity condition."""
    S = curve.S
    allg = [S] + list(gens)
    mults = []
    for P in allg:
        row = {0: None}
        Q = None
        for n in range(1, B + 1):
            Q = curve.add(Q, P)
            row[n] = Q
            row[-n] = curve.neg(Q)
        mults.append(row)
    count = [0]

    def rec(i, acc, parity):
        if max_points is not None and count[0] >= max_points:
            return
        if i == len(allg):
            if parity % 2 == 1:
                for t in torsion:
                    count[0] += 1
                    yield curve.add(acc, t)
            return
        for n in range(-B, B + 1):
            yield from rec(i + 1, curve.add(acc, mults[i][n]), parity + n)

    yield from rec(0, None, 0)


def extensions_of_quintuple(Q, extra_known=(), B=2, triples=None, deadline=None, stats=None):
    """Return set of z (Fractions) with Q u {z} a valid sextuple, found by the coset search.

    Q: 5 Fractions; extra_known: other elements known compatible with all of Q
    (e.g. known extensions) -- their points are used as generators.
    """
    Q = [Fraction(q) for q in Q]
    found = set()
    trips = list(combinations(range(5), 3)) if triples is None else triples
    npts = 0
    for T in trips:
        if deadline is not None and time.time() > deadline:
            break
        a, b, c = (Q[i] for i in T)
        rest = [Q[i] for i in range(5) if i not in T]
        E = TripleCurve(a, b, c)
        gens = []
        for u in rest + [Fraction(z) for z in extra_known]:
            P = E.point_from_elem(u)
            if P is not None:
                gens.append(P)
        tors = E.torsion_points(gens)
        seen_x = set()
        for P in coset_points(E, gens, B, tors):
            npts += 1
            if P is None:
                continue
            X = P[0]
            if X in seen_x:
                continue
            seen_x.add(X)
            z = E.elem(P)
            if z == 0 or z in Q:
                continue
            if all(compatible(z, u) for u in rest):
                ok, _ = check_tuple(Q + [z])
                if ok:
                    found.add(z)
    if stats is not None:
        stats["points"] = stats.get("points", 0) + npts
    return found
