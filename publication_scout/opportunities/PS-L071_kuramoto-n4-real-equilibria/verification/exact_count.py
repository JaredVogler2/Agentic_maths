#!/usr/bin/env python3
"""Exact real-equilibrium counter for the K4 Kuramoto / lossless 4-bus PV power-flow system.

System (node 4 is the reference, x4 = 1, y4 = 0):
    x_i^2 + y_i^2 - 1 = 0                                   i = 1, 2, 3
    sum_{k != i} b_ik (y_i x_k - x_i y_k) - P_i = 0          i = 1, 2, 3
(i.e. P_i = sum_k b_ik sin(theta_i - theta_k)).  Parameters b_ik = b_ki rational, P_i rational.

Certificate (all exact over Q):
  1. Groebner basis (grevlex) over Q; the quotient Q[x,y]/I has a finite monomial basis of size D.
  2. Multiplication matrix M_u for a random integer linear form u; chi(t) = charpoly(M_u) of degree D.
  3. If chi is squarefree then I is radical with D distinct complex solutions and u separates them
     (eigenvalues of M_u are the u-values at the solutions, with multiplicity).
  4. A real solution has real u-value; a non-real solution s has u(conj s) = conj u(s) with conj s != s,
     so if u(s) were real two distinct solutions would share a u-value, contradicting squarefreeness.
     Hence #real solutions = #distinct real roots of chi (Sturm / exact isolation with python-flint).
Prints D, the number of real roots, and how many objects were checked.
"""
import sys, json, random
from fractions import Fraction
import sympy as sp
import flint

X = sp.symbols('x1 y1 x2 y2 x3 y3')
x1, y1, x2, y2, x3, y3 = X


def system(b, P):
    """b: dict with keys (1,2),(1,3),(1,4),(2,3),(2,4),(3,4) -> Rational; P: list of 3 Rationals."""
    xs = {1: x1, 2: x2, 3: x3, 4: sp.Integer(1)}
    ys = {1: y1, 2: y2, 3: y3, 4: sp.Integer(0)}
    def B(i, k):
        return b[(min(i, k), max(i, k))]
    eqs = []
    for i in (1, 2, 3):
        eqs.append(xs[i] ** 2 + ys[i] ** 2 - 1)
        s = 0
        for k in (1, 2, 3, 4):
            if k != i:
                s += B(i, k) * (ys[i] * xs[k] - xs[i] * ys[k])
        eqs.append(sp.expand(s - P[i - 1]))
    return eqs


def certify(b, P, seed=1, verbose=True):
    eqs = system(b, P)
    G = sp.groebner(eqs, *X, order='grevlex', domain='QQ')
    assert G.is_zero_dimensional, "ideal not zero-dimensional"
    # normal set (standard monomials)
    lead = [sp.Poly(g, *X).monoms(order='grevlex')[0] for g in G.exprs]
    def divisible(m):
        return any(all(m[j] >= l[j] for j in range(6)) for l in lead)
    # enumerate standard monomials by BFS (bounded since zero-dim)
    std = []
    frontier = [(0,) * 6]
    seen = set(frontier)
    while frontier:
        m = frontier.pop()
        if divisible(m):
            continue
        std.append(m)
        for j in range(6):
            mm = tuple(m[t] + (1 if t == j else 0) for t in range(6))
            if mm not in seen:
                seen.add(mm)
                frontier.append(mm)
    D = len(std)
    idx = {m: i for i, m in enumerate(std)}
    rng = random.Random(seed)
    coeffs = [rng.randint(-20, 20) or 1 for _ in range(6)]
    u = sum(c * v for c, v in zip(coeffs, X))
    M = sp.zeros(D, D)
    for j, m in enumerate(std):
        mono = sp.Mul(*[v ** e for v, e in zip(X, m)])
        r = G.reduce(sp.expand(u * mono))[1]
        pr = sp.Poly(r, *X, domain='QQ')
        for mon, c in pr.terms():
            M[idx[mon], j] = c
    # characteristic polynomial exactly via flint
    Mf = flint.fmpq_mat(D, D, [flint.fmpq(int(sp.fraction(M[i, j])[0]), int(sp.fraction(M[i, j])[1]))
                               for i in range(D) for j in range(D)])
    chi = Mf.charpoly()
    # clear denominators -> integer polynomial
    den = 1
    for c in chi.coeffs():
        den = int(sp.ilcm(den, int(c.q)))
    chiz = flint.fmpz_poly([int(c * den) for c in chi.coeffs()])
    g = chiz.gcd(chiz.derivative())
    squarefree = (g.degree() == 0)
    # exact real root count of squarefree integer poly: Sturm via sympy (exact)
    t = sp.symbols('t')
    chis = sp.Poly(list(reversed([int(c) for c in chiz.coeffs()])), t)
    nreal = sp.Poly(chis, t).count_roots()  # counts real roots with multiplicity; = distinct if squarefree
    out = dict(D=D, squarefree=bool(squarefree), n_real=int(nreal), u_coeffs=coeffs,
               chi_int_coeffs_low_to_high=[str(int(c)) for c in chiz.coeffs()],
               b={f"{k[0]}{k[1]}": str(v) for k, v in b.items()}, P=[str(p) for p in P])
    if verbose:
        print(json.dumps({k: v for k, v in out.items() if k != 'chi_int_coeffs_low_to_high'}))
    return out


def mnmh_table1():
    q = lambda s: sp.Rational(s)
    b = {(1, 2): q('1.612'), (1, 3): q('-4.649'), (1, 4): q('-5.472'),
         (2, 3): q('-7.504'), (2, 4): q('10.05'), (3, 4): q('-13.571')}
    return b, [0, 0, 0]


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--json':
        d = json.load(open(sys.argv[2]))
        b = {(int(k[0]), int(k[1])): sp.Rational(v) for k, v in d['b'].items()}
        P = [sp.Rational(p) for p in d['P']]
    else:
        print("# MNMH 2016 Table I (bus labels relabelled: their bus 1 = slack = our node 4)")
        b0, P = mnmh_table1()
        # their slack bus is 1; map their buses (1,2,3,4) -> our (4,1,2,3)
        mp = {1: 4, 2: 1, 3: 2, 4: 3}
        b = {}
        for (i, k), v in b0.items():
            a, c = mp[i], mp[k]
            b[(min(a, c), max(a, c))] = v
    r1 = certify(b, P, seed=1)
    r2 = certify(b, P, seed=2)
    print("objects checked: 2 separating forms; agree:", r1['n_real'] == r2['n_real'] and r1['D'] == r2['D'])
