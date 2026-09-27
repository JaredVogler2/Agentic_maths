#!/usr/bin/env python3
"""Exact parametric family for a pattern (PS-A03, strategy C).

Input: a game (graph, 3 pairs) and a float cost vector x from the search (PoS attained with margin d).
1. At x: N = best robust NE, O = cheapest minimal union mask; choices: for every profile P (union != N's union) that
   is cheaper than N + window at x, the disjunct with the largest slack; all other P get "cost(P) >= cost(N)".
2. Solve the pattern LP (HiGHS) at margin d; take its active constraints, pick a linearly independent subset of size m
   in exact arithmetic, and solve it exactly with the margin as a symbol: x(delta) = x0 + delta * x1 (rationals).
3. Verify in exact arithmetic over the ordered field Q(delta), delta a positive infinitesimal (lexicographic pairs):
   * cost(O) = 1 and cost(U) >= 1 for every union mask U (O optimal);
   * N is a Nash equilibrium (every deviation weakly worse);
   * every profile P with cost(P) < cost(N) has a strictly improving deviation.
   The same checks are repeated at the explicit value delta0 (all conditions are affine in delta, so they then hold on
   the whole interval (0, delta0]).  Consequently PoS(c(delta)) = cost_N(x0 + delta x1) for every delta in (0, delta0]
   and sup_delta PoS = cost_N(x0) = v0, an exact rational (the delta -> 0 limit; at delta = 0 ties appear).
4. Integer instances at explicit delta values are written for certification by the three checkers.
Usage: python3 exact_family.py <spec.json> <out_prefix>   (spec: n, edges [[a,b],..], pairs [[s,t],..], x [floats])"""
import sys
import json
import itertools
from math import gcd
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from engine import Game, UB  # noqa: E402


def lp_rows(g, x, d, window=0.05):
    """rows (coef, rhs0, rhs1, kind): coef @ c <= rhs0 + rhs1 * delta.  Plus the normalisation cost(O) = 1."""
    v, N, opt = g.pos(x, margin=0.5 * d)
    cu, cp = g.costs(x)
    x = x / cu[g.minimal].min()
    cu, cp = g.costs(x)
    O = int(g.minimal[np.argmin(cu[g.minimal])])
    uN = g.Ubits[g.prof2U[N]]
    uO = g.Ubits[O]
    rows = []
    for U in g.minimal:
        if U != O:
            rows.append((uO - g.Ubits[U], 0, 0, 'opt'))
    for i in range(3):
        R, Qs = g.dev_rows(N, i)
        for r, Q in zip(R, Qs):
            rows.append((-r, 0, -1, ('neN', i, int(Q))))
    gap = g.gaps(x)
    cN = cp[N]
    for P in range(g.nprof):
        if g.prof2U[P] == g.prof2U[N]:
            continue
        if cp[P] >= cN + window:
            continue
        opts = [(uN - g.Ubits[g.prof2U[P]], 0, 0, ('nc', P))]
        for i in range(3):
            R, Qs = g.dev_rows(P, i)
            for r, Q in zip(R, Qs):
                opts.append((r, 0, -1, ('dev', P, i, int(Q))))
        slack = [o[1] + o[2] * d - o[0] @ x for o in opts]
        rows.append(opts[int(np.argmax(slack))])
    return N, O, uN, uO, rows


def solve_float(g, uN, uO, rows, d):
    A = np.array([r[0] for r in rows])
    b = np.array([r[1] + r[2] * d for r in rows], dtype=float)
    res = linprog(-uN, A_ub=A, b_ub=b, A_eq=uO[None, :], b_eq=[1.0], bounds=[(0, UB)] * g.m, method='highs')
    assert res.status == 0, res.message
    return res.x, -res.fun


def exact_rank_select(cands, m):
    """pick m linearly independent rows (Fraction vectors) from cands (list of (vec, rhs0, rhs1)), greedily."""
    basis, chosen = [], []
    for vec, r0, r1 in cands:
        v = list(vec)
        for (bv, piv) in basis:
            if v[piv] != 0:
                f = v[piv] / bv[piv]
                v = [a - f * b for a, b in zip(v, bv)]
        nz = [j for j in range(m) if v[j] != 0]
        if nz:
            basis.append((v, nz[0]))
            chosen.append((vec, r0, r1))
            if len(chosen) == m:
                break
    return chosen


def solve_exact(A, b0, b1):
    """solve A x = b0 + delta b1 exactly; returns x0, x1 (lists of Fractions)."""
    m = len(A)
    M = [list(A[i]) + [b0[i], b1[i]] for i in range(m)]
    for c in range(m):
        p = next(r for r in range(c, m) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        M[c] = [v / piv for v in M[c]]
        for r in range(m):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return [M[i][m] for i in range(m)], [M[i][m + 1] for i in range(m)]


def lex_pos(a0, a1):          # a0 + a1*delta > 0 for all small delta > 0
    return a0 > 0 or (a0 == 0 and a1 > 0)


def lex_nonneg(a0, a1):
    return a0 > 0 or (a0 == 0 and a1 >= 0)


def verify_family(g, N, O, x0, x1, delta0):
    """Exact verification that PoS(x0 + delta x1) = cost_N(delta) / cost_O(delta) for EVERY delta in (0, delta0].
    Every quantity below is affine in delta, so it suffices to check it at the two ends of the interval:
    at delta -> 0+ (lexicographic pairs (a0, a1) = a0 + a1*delta, delta infinitesimal) and at delta = delta0,
    with the SAME witness at both ends:
      * every edge cost > 0;  cost(O) = 1 (identically);  cost(U) >= cost(O) for every profile U;
      * N is a Nash equilibrium: every deviation gain own - dev <= 0;
      * every profile P != N either has cost(P) >= cost(N), or one fixed deviation (i, Q) with gain > 0 (strict)."""
    m = g.m
    paths = g.plist
    val = [(x0[e], x1[e]) for e in range(m)]
    at = [x0[e] + delta0 * x1[e] for e in range(m)]
    if any(not lex_pos(*val[e]) or at[e] <= 0 for e in range(m)):
        return False, 'non-positive edge cost'

    def ssum(es, div=None):
        a = b = c = F(0)
        for e in es:
            q = 1 if div is None else div[e]
            a += val[e][0] / q
            b += val[e][1] / q
            c += at[e] / q
        return a, b, c                       # (0+ pair, value at delta0)
    S1, S2, S3 = g.S
    profs = list(itertools.product(range(S1), range(S2), range(S3)))
    cost = []
    for pr in profs:
        U = set()
        for i in range(3):
            U |= set(paths[i][pr[i]])
        cost.append(ssum(U))
    cO = ssum([e for e in range(m) if int(g.Uuniq[O]) >> e & 1])
    if (cO[0], cO[1]) != (F(1), F(0)):
        return False, 'cost(O) is not identically 1'
    for c in cost:
        if not lex_nonneg(c[0] - cO[0], c[1] - cO[1]) or c[2] < cO[2]:
            return False, 'a profile is cheaper than O'

    def gains(P):
        pr = profs[P]
        load = [0] * m
        for i in range(3):
            for e in paths[i][pr[i]]:
                load[e] += 1
        out = []
        for i in range(3):
            own = ssum(paths[i][pr[i]], load)
            oth = [load[e] - (1 if e in paths[i][pr[i]] else 0) + 1 for e in range(m)]
            for Q in range(len(paths[i])):
                if Q != pr[i]:
                    dv = ssum(paths[i][Q], oth)
                    out.append((own[0] - dv[0], own[1] - dv[1], own[2] - dv[2]))   # > 0: improving
        return out
    for (a0, a1, c) in gains(N):
        if lex_pos(a0, a1) or c > 0:
            return False, 'N is not an NE at one end of the interval'
    cN = cost[N]
    n_dev = n_nc = 0
    for P in range(len(profs)):
        if P == N:
            continue
        d0, d1, dc = cost[P][0] - cN[0], cost[P][1] - cN[1], cost[P][2] - cN[2]
        if lex_nonneg(d0, d1) and dc >= 0:
            n_nc += 1
            continue
        if not any(lex_pos(a0, a1) and c > 0 for (a0, a1, c) in gains(P)):
            return False, f'profile {P}: neither not-cheaper nor a common improving deviation at both ends'
        n_dev += 1
    return True, (f'ok on (0, {delta0}]: cost_N = {cN[0]} + {cN[1]} delta, cost_O = 1; {n_dev} profiles '
                  f'destabilised by a common strictly improving deviation, {n_nc} not cheaper than N')


def integer_instance(g, x0, x1, delta):
    c = [x0[e] + delta * x1[e] for e in range(g.m)]
    den = 1
    for v in c:
        den = den * v.denominator // gcd(den, v.denominator)
    w = [int(v * den) for v in c]
    gg = 0
    for v in w:
        gg = gcd(gg, v)
    w = [v // gg for v in w]
    return {'players': [[f'v{s}', f'v{t}'] for s, t in g.pairs],
            'edges': {f'v{a}|v{b}': w[i] for i, (a, b) in enumerate(g.E)}}


def main():
    spec = json.load(open(sys.argv[1]))
    prefix = sys.argv[2]
    d = spec.get('d', 1e-5)
    g = Game(spec['n'], [tuple(e) for e in spec['edges']], [tuple(p) for p in spec['pairs']])
    x = np.array(spec['x'], dtype=float)
    N, O, uN, uO, rows = lp_rows(g, x, d)
    xf, vf = solve_float(g, uN, uO, rows, d)
    # active constraints at the float optimum (normalisation first, then rows, then bounds)
    m = g.m
    cands = [([F(int(v)) for v in uO], F(1), F(0))]
    for (coef, r0, r1, kind) in rows:
        if abs(coef @ xf - (r0 + r1 * d)) < 1e-9:
            cands.append(([F(c).limit_denominator(1000) for c in coef], F(r0), F(r1)))
    for e in range(m):
        if xf[e] < 1e-9:
            cands.append(([F(1) if j == e else F(0) for j in range(m)], F(0), F(0)))
        elif xf[e] > UB - 1e-9:
            cands.append(([F(1) if j == e else F(0) for j in range(m)], F(UB), F(0)))
    chosen = exact_rank_select(cands, m)
    assert len(chosen) == m, f'only {len(chosen)} independent active constraints'
    x0, x1 = solve_exact([c[0] for c in chosen], [c[1] for c in chosen], [c[2] for c in chosen])
    v0 = sum(int(uN[e]) * x0[e] for e in range(m))
    v1 = sum(int(uN[e]) * x1[e] for e in range(m))
    print(f'float LP value {vf:.10f}; exact family: cost_N = {v0} + {v1} delta  (v0 = {float(v0):.10f})')
    # largest delta0 (power of 10) at which all LP rows still hold; then full-game verification
    delta0 = None
    for k in range(4, 13):
        dd = F(1, 10 ** k)
        ok = all(sum(F(c).limit_denominator(1000) * (x0[e] + dd * x1[e]) for e, c in enumerate(coef)) <= r0 + r1 * dd
                 for (coef, r0, r1, kind) in rows)
        if ok and all(x0[e] + dd * x1[e] > 0 for e in range(m)):
            delta0 = dd
            break
    assert delta0 is not None, 'no delta0 found'
    ok, msg = verify_family(g, N, O, x0, x1, delta0)
    print('delta0 =', delta0, '| exact verification on (0, delta0]:', ok, msg)
    out = {'n': g.n, 'edges': [list(e) for e in g.E], 'pairs': [list(p) for p in g.pairs], 'N_paths':
           [[list(g.E[e]) for e in g.plist[i][g.unflat(N)[i]]] for i in range(3)],
           'O_edges': [list(g.E[e]) for e in range(m) if int(g.Uuniq[O]) >> e & 1],
           'x0': [str(v) for v in x0], 'x1': [str(v) for v in x1], 'v0': str(v0), 'v1': str(v1),
           'v0_float': float(v0), 'delta0': str(delta0), 'verified': ok, 'message': msg}
    json.dump(out, open(prefix + '_family.json', 'w'), indent=1)
    for k in (6, 8):
        dd = F(1, 10 ** k)
        if dd <= delta0:
            J = integer_instance(g, x0, x1, dd)
            J['PoS'] = str(v0 + v1 * dd)
            J['family_delta'] = str(dd)
            json.dump(J, open(f'{prefix}_delta1e-{k}.json', 'w'), indent=1)
            print(f'  instance at delta = 1e-{k}: predicted PoS = {J["PoS"]} ~ {float(v0 + v1 * dd):.10f}')


if __name__ == '__main__':
    main()
