#!/usr/bin/env python3
"""Independent check (method B): interval Krawczyk test in ANGLE variables, independent of the Groebner computation.

For exact rational b_ik, P_i (node 4 reference, theta_4 = 0), f_i(theta) = sum_{k != i} b_ik sin(theta_i - theta_k) - P_i,
i = 1..3.  Numerical real roots (from a plain Newton multistart on the torus, seeded deterministically) are enclosed
in boxes of radius r; the Krawczyk operator K(X) subset int(X) proves a unique root in X.  Boxes are checked pairwise
disjoint modulo 2 pi, so the number of certified boxes is a rigorous LOWER bound on the number of real equilibria.
Combined with method A's exact total complex count D = 20 and parity (non-real roots come in conjugate pairs),
lower bound 18 + D = 20 leaves {18, 20}; method A's Sturm count (18) and method C below exclude 20.
Method C: arb-ball isolation (python-flint) of the characteristic polynomial for a second separating form, counting
roots whose enclosing ball is disjoint from the real axis (rigorously non-real).
usage: krawczyk_angles.py CERT_JSON  (a JSON object with keys b (e.g. "12": "p/q") and P)
"""
import sys, json, itertools
import numpy as np
import mpmath as mp
from mpmath import iv
from fractions import Fraction

iv.dps = 30
PAIRS = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]


def load(path):
    d = json.load(open(path))
    b = {(int(k[0]), int(k[1])): Fraction(v) for k, v in d['b'].items()}
    P = [Fraction(p) for p in d['P']]
    return b, P


def B(b, i, k):
    return b[(min(i, k), max(i, k))]


def f_num(th, b, P):
    t = np.r_[th, 0.0]
    return np.array([sum(float(B(b, i, k)) * np.sin(t[i - 1] - t[k - 1]) for k in range(1, 5) if k != i) - float(P[i - 1])
                     for i in (1, 2, 3)])


def J_num(th, b):
    t = np.r_[th, 0.0]
    J = np.zeros((3, 3))
    for i in (1, 2, 3):
        for k in range(1, 5):
            if k == i:
                continue
            c = float(B(b, i, k)) * np.cos(t[i - 1] - t[k - 1])
            J[i - 1, i - 1] += c
            if k != 4:
                J[i - 1, k - 1] -= c
    return J


def real_roots_numeric(b, P, nstart=6000, seed=0):
    rng = np.random.default_rng(seed)
    roots = []
    for _ in range(nstart):
        th = rng.uniform(-np.pi, np.pi, 3)
        for _ in range(60):
            try:
                d = np.linalg.solve(J_num(th, b), f_num(th, b, P))
            except np.linalg.LinAlgError:
                break
            th = th - d
            if np.max(np.abs(d)) < 1e-14:
                break
        if np.max(np.abs(f_num(th, b, P))) < 1e-11:
            th = (th + np.pi) % (2 * np.pi) - np.pi
            if all(np.max(np.abs(((th - r) + np.pi) % (2 * np.pi) - np.pi)) > 1e-7 for r in roots):
                roots.append(th)
    return roots


def ivq(q):
    return iv.mpf(q.numerator) / iv.mpf(q.denominator)


def f_iv(X, b, P):
    t = list(X) + [iv.mpf(0)]
    return [sum((ivq(B(b, i, k)) * iv.sin(t[i - 1] - t[k - 1]) for k in range(1, 5) if k != i), iv.mpf(0)) - ivq(P[i - 1])
            for i in (1, 2, 3)]


def J_iv(X, b):
    t = list(X) + [iv.mpf(0)]
    J = [[iv.mpf(0)] * 3 for _ in range(3)]
    for i in (1, 2, 3):
        for k in range(1, 5):
            if k == i:
                continue
            c = ivq(B(b, i, k)) * iv.cos(t[i - 1] - t[k - 1])
            J[i - 1][i - 1] += c
            if k != 4:
                J[i - 1][k - 1] -= c
    return J


def krawczyk(th, b, P, r):
    m = [iv.mpf(mp.mpf(float(v))) for v in th]
    X = [iv.mpf([float(v) - r, float(v) + r]) for v in th]
    Y = np.linalg.inv(J_num(np.array(th, float), b))
    Yi = [[iv.mpf(mp.mpf(Y[i, j])) for j in range(3)] for i in range(3)]
    fm = f_iv(m, b, P)
    JX = J_iv(X, b)
    K = []
    for i in range(3):
        s = m[i] - sum((Yi[i][j] * fm[j] for j in range(3)), iv.mpf(0))
        for j in range(3):
            cij = (iv.mpf(1) if i == j else iv.mpf(0)) - sum((Yi[i][l] * JX[l][j] for l in range(3)), iv.mpf(0))
            s += cij * (X[j] - m[j])
        K.append(s)
    inside = all(K[i].a > X[i].a and K[i].b < X[i].b for i in range(3))
    return inside


def arb_nonreal_count(cert_json, seed=12345):
    """Method C: rebuild charpoly for another separating form (seeded) and isolate roots with arb balls."""
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sympy as sp, exact_count as ec, flint
    d = json.load(open(cert_json))
    b = {(int(k[0]), int(k[1])): sp.Rational(v) for k, v in d['b'].items()}
    P = [sp.Rational(p) for p in d['P']]
    out = ec.certify(b, P, seed=seed, verbose=False)
    chi = flint.fmpz_poly([int(c) for c in out['chi_int_coeffs_low_to_high']])
    flint.ctx.prec = 200
    roots = chi.complex_roots()  # list of (acb ball, multiplicity); rigorous isolation
    mult_ok = all(m == 1 for _, m in roots)
    nonreal = sum(1 for z, _ in roots if not z.imag.contains(0))
    undecided = sum(1 for z, _ in roots if z.imag.contains(0) and not (z.imag.mid() == 0 and z.imag.rad() == 0))
    real_balls = sum(1 for z, _ in roots if z.imag.contains(0))
    return dict(seed=seed, D=out['D'], squarefree=out['squarefree'], sturm_real=out['n_real'],
                arb_roots=len(roots), arb_all_simple=mult_ok, arb_certified_nonreal=nonreal, arb_balls_meeting_real_axis=real_balls)


if __name__ == '__main__':
    b, P = load(sys.argv[1])
    roots = real_roots_numeric(b, P)
    r = 1e-6
    ok = [krawczyk(th, b, P, r) for th in roots]
    # pairwise disjointness of boxes modulo 2 pi (centres separated by > 2r in some coordinate)
    disjoint = all(np.max(np.abs(((a - c) + np.pi) % (2 * np.pi) - np.pi)) > 2 * r + 1e-9
                   for a, c in itertools.combinations(roots, 2))
    print(json.dumps(dict(numeric_real_roots=len(roots), krawczyk_certified=int(sum(ok)), boxes_disjoint=disjoint,
                          box_radius=r)))
    print('objects checked', len(roots), 'boxes')
    c = arb_nonreal_count(sys.argv[1])
    print(json.dumps(c))
    print('method C: certified non-real roots of chi =', c['arb_certified_nonreal'], 'of', c['arb_roots'])
