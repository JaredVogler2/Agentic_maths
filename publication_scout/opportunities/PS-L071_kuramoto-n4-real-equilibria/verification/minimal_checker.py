#!/usr/bin/env python3
"""PS-L071 reviewer-sized minimal checker (standard library only; independent of all other project code).

Mirrors verification/SPEC.md.  For one parameter file (b_ik, P_i rational) it certifies, in exact rational
arithmetic, how many complex solutions the K4 equilibrium system has and how many of them are real.

System (node 4 is the reference: s4 = 0, c4 = 1; variables s1, c1, s2, c2, s3, c3):
    E_i  : sum_{k != i} b_ik (s_i c_k - c_i s_k) - P_i = 0          i = 1, 2, 3
    C_i  : s_i^2 + c_i^2 - 1 = 0                                      i = 1, 2, 3
(s_i, c_i) = (sin theta_i, cos theta_i); E_i is P_i = sum_k b_ik sin(theta_i - theta_k).

Steps (all exact; see SPEC.md for the argument):
  S1  Buchberger: a Groebner basis G (grevlex) of I = <E_1..3, C_1..3> over Q, fraction-free.
  S2  Independent audit of G: every input reduces to 0 modulo G (I subset <G>), every S-pair of G reduces to 0
      (Buchberger criterion, no pair skipped); G subset I holds by construction (only S-polys and reductions).
  S3  Zero-dimensionality + D = number of standard monomials (= dim_Q Q[x]/I >= number of complex solutions).
  S4  For a linear form u, the vectors NF(u^k), k = 0..D; if 1, u, .., u^(D-1) are independent then the minimal
      polynomial chi of u has degree D; express each variable x_j = g_j(u) mod chi (rational univariate representation).
  S5  chi squarefree (gcd(chi, chi') = 1)  ->  D distinct roots.
  S6  Back-substitution: every input equation f satisfies f(g_1(u), .., g_6(u)) == 0 mod chi, and
      sum_j u_j g_j(u) == u mod chi.  Hence every root r of chi gives a solution (g_j(r)) with u-value r: D distinct
      complex solutions; with S3, exactly D.
  S7  Sturm sequence of chi: number of distinct real roots R.  A real root gives real coordinates (g_j in Q[u]);
      a non-real root gives a non-real point.  So #real solutions = R.
Output: JSON with D, squarefree, n_real, objects_checked.  Exits non-zero if --expect-real/--expect-D mismatch.
"""
import argparse
import itertools
import json
import math
import sys
import time
from fractions import Fraction

NV = 6  # s1 c1 s2 c2 s3 c3
VARNAMES = ['s1', 'c1', 's2', 'c2', 's3', 'c3']
ZERO = (0,) * NV


# ---------------------------------------------------------------- monomials / grevlex
def mkey(m):
    """grevlex sort key: larger key = larger monomial."""
    return (sum(m), tuple(-e for e in reversed(m)))


def mmul(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mdiv(a, b):
    """a / b if b divides a else None."""
    q = tuple(x - y for x, y in zip(a, b))
    return q if min(q) >= 0 else None


def mlcm(a, b):
    return tuple(max(x, y) for x, y in zip(a, b))


def unit(j):
    return tuple(1 if t == j else 0 for t in range(NV))


# ---------------------------------------------------------------- integer polynomials (dict mono -> int)
def lead(p):
    return max(p, key=mkey)


def primitive(p):
    g = 0
    for c in p.values():
        g = math.gcd(g, c)
        if g == 1:
            break
    lm = lead(p)
    if p[lm] < 0:
        g = -g
    return {m: c // g for m, c in p.items()}


def reduce_full(f, G, LM):
    """Fraction-free full reduction of f modulo G (list of integer polys with leading monomials LM).
    Returns a primitive integer polynomial r with lambda*f - r in <G> for some nonzero integer lambda."""
    f = dict(f)
    r = {}
    steps = 0
    while f:
        m = lead(f)
        c = f[m]
        for g, lg in zip(G, LM):
            q = mdiv(m, lg)
            if q is not None:
                b = g[lg]
                h = math.gcd(c, b)
                fa, fb = b // h, c // h
                if fa != 1:
                    for k in f:
                        f[k] *= fa
                    for k in r:
                        r[k] *= fa
                for gm, gc in g.items():
                    mm = mmul(gm, q)
                    v = f.get(mm, 0) - fb * gc
                    if v:
                        f[mm] = v
                    else:
                        f.pop(mm, None)
                steps += 1
                if steps % 20 == 0 and f:
                    cg = 0
                    for v in itertools.chain(f.values(), r.values()):
                        cg = math.gcd(cg, v)
                        if cg == 1:
                            break
                    if cg > 1:
                        f = {k: v // cg for k, v in f.items()}
                        r = {k: v // cg for k, v in r.items()}
                break
        else:
            r[m] = c
            del f[m]
    return primitive(r) if r else {}


def spoly(f, g):
    lf, lg = lead(f), lead(g)
    L = mlcm(lf, lg)
    qf, qg = mdiv(L, lf), mdiv(L, lg)
    a, b = f[lf], g[lg]
    h = math.gcd(a, b)
    a, b = a // h, b // h
    out = {}
    for m, c in f.items():
        mm = mmul(m, qf)
        out[mm] = out.get(mm, 0) + b * c
    for m, c in g.items():
        mm = mmul(m, qg)
        v = out.get(mm, 0) - a * c
        if v:
            out[mm] = v
        else:
            out.pop(mm, None)
    return {m: c for m, c in out.items() if c}


def buchberger(F):
    G = []
    LM = []
    pairs = []
    for f in F:
        r = reduce_full(f, G, LM)
        if r:
            G.append(r)
            LM.append(lead(r))
    pairs = [(i, j) for i in range(len(G)) for j in range(i)]
    done = set()
    while pairs:
        # normal selection strategy: smallest lcm first
        pairs.sort(key=lambda ij: mkey(mlcm(LM[ij[0]], LM[ij[1]])), reverse=True)
        i, j = pairs.pop()
        done.add((i, j))
        li, lj = LM[i], LM[j]
        if all(min(x, y) == 0 for x, y in zip(li, lj)):
            continue  # product criterion (coprime leading monomials): S-poly reduces to 0
        L = mlcm(li, lj)
        # chain criterion: skip if some k with LM[k] | L and pairs (i,k), (j,k) already treated
        skip = False
        for k in range(len(G)):
            if k in (i, j) or mdiv(L, LM[k]) is None:
                continue
            if (max(i, k), min(i, k)) in done and (max(j, k), min(j, k)) in done:
                skip = True
                break
        if skip:
            continue
        r = reduce_full(spoly(G[i], G[j]), G, LM)
        if r:
            n = len(G)
            G.append(r)
            LM.append(lead(r))
            pairs.extend((n, k) for k in range(n))
    return G


def interreduce(G):
    """Minimal Groebner basis: drop every element whose leading monomial is divisible by the leading monomial of
    another kept element (ties: keep the earliest).  Normal forms below do not need a reduced basis."""
    LM = [lead(g) for g in G]
    keep = []
    for i in range(len(G)):
        if any(j != i and mdiv(LM[i], LM[j]) is not None and (LM[i] != LM[j] or j < i) for j in range(len(G))):
            continue
        keep.append(G[i])
    return keep


# ---------------------------------------------------------------- rational normal forms (monic basis)
def to_monic(g):
    lg = lead(g)
    c = Fraction(g[lg])
    return {m: Fraction(v) / c for m, v in g.items()}, lg


def nf_rat(f, GM):
    """Normal form of a Fraction polynomial modulo the monic Groebner basis GM = [(poly, lm)]."""
    f = dict(f)
    r = {}
    while f:
        m = lead(f)
        c = f.pop(m)
        if c == 0:
            continue
        for g, lg in GM:
            q = mdiv(m, lg)
            if q is not None:
                for gm, gc in g.items():
                    if gm == lg:
                        continue
                    mm = mmul(gm, q)
                    v = f.get(mm, 0) - c * gc
                    if v:
                        f[mm] = v
                    else:
                        f.pop(mm, None)
                break
        else:
            r[m] = c
    return r


def standard_monomials(LM):
    """All monomials not divisible by any leading monomial; None if infinite (not zero-dimensional)."""
    for j in range(NV):
        if not any(sum(l) == l[j] and l[j] > 0 for l in LM):
            return None
    bound = [min(l[j] for l in LM if sum(l) == l[j] and l[j] > 0) for j in range(NV)]
    std = []
    for m in itertools.product(*[range(b) for b in bound]):
        if not any(mdiv(m, l) is not None for l in LM):
            std.append(m)
    return std


# ---------------------------------------------------------------- univariate polynomials over Q (lists, low degree first)
def utrim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def uadd(a, b):
    n = max(len(a), len(b))
    return utrim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)])


def uscale(a, c):
    return utrim([c * x for x in a])


def umul(a, b):
    if not a or not b:
        return []
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return utrim(out)


def udivmod(a, b):
    a = utrim(a)
    b = utrim(b)
    assert b, 'division by zero polynomial'
    q = [Fraction(0)] * max(len(a) - len(b) + 1, 1)
    a = list(a)
    lb = b[-1]
    while len(a) >= len(b) and a:
        c = a[-1] / lb
        d = len(a) - len(b)
        q[d] = c
        for i, y in enumerate(b):
            a[i + d] -= c * y
        a = utrim(a)
    return utrim(q), a


def umod(a, b):
    return udivmod(a, b)[1]


def uderiv(a):
    return utrim([i * a[i] for i in range(1, len(a))])


def ugcd(a, b):
    a, b = utrim(a), utrim(b)
    while b:
        a, b = b, umod(a, b)
    return [x / a[-1] for x in a]


def sign(x):
    return (x > 0) - (x < 0)


def sturm_real_roots(p):
    """Number of distinct real roots of p (Sturm's theorem; sign variations at -inf minus +inf)."""
    seq = [utrim(p), uderiv(p)]
    while seq[-1]:
        r = umod(seq[-2], seq[-1])
        seq.append([-x for x in r])
    seq.pop()

    def var(signs):
        s = [x for x in signs if x != 0]
        return sum(1 for a, b in zip(s, s[1:]) if a != b)
    at_pinf = [sign(q[-1]) for q in seq]
    at_minf = [sign(q[-1]) * (-1) ** (len(q) - 1) for q in seq]
    return var(at_minf) - var(at_pinf), seq


def positive_integer_multiple(q):
    """q times a POSITIVE rational, with coprime integer coefficients (same sign everywhere as q)."""
    den = 1
    for c in q:
        den = den * c.denominator // math.gcd(den, c.denominator)
    z = [int(c * den) for c in q]
    g = 0
    for c in z:
        g = math.gcd(g, c)
    return [c // g for c in z]


def sturm_count_interval(iseq, lo, hi):
    """Distinct roots of the Sturm sequence's first member in (lo, hi]; iseq = integer-coefficient Sturm sequence,
    lo and hi Fractions; evaluation in exact integer arithmetic (x = n/d scaled by d^deg > 0)."""
    def var(x):
        n, d = x.numerator, x.denominator
        s = []
        for q in iseq:
            deg = len(q) - 1
            v = sum(c * n ** i * d ** (deg - i) for i, c in enumerate(q))
            if v:
                s.append(1 if v > 0 else -1)
        return sum(1 for a, b in zip(s, s[1:]) if a != b)
    return var(lo) - var(hi)


# ---------------------------------------------------------------- linear algebra over Q
def solve_columns(A, rhs_list):
    """Solve A x = b for each b (A square, Fractions). Returns list of solutions, or None if A singular."""
    n = len(A)
    M = [list(A[i]) + [b[i] for b in rhs_list] for i in range(n)]
    w = len(M[0])
    for col in range(n):
        piv = next((r for r in range(col, n) if M[r][col] != 0), None)
        if piv is None:
            return None
        M[col], M[piv] = M[piv], M[col]
        inv = 1 / M[col][col]
        M[col] = [x * inv for x in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [x - f * y for x, y in zip(M[r], M[col])]
    return [[M[i][n + k] for i in range(n)] for k in range(len(rhs_list))]


# ---------------------------------------------------------------- the system, from the definition
def parse_params(path):
    d = json.load(open(path))
    b = {}
    for key, val in d['b'].items():
        i, k = int(key[0]), int(key[1])
        b[(i, k)] = b[(k, i)] = Fraction(val)
    assert len(b) == 12, 'need all six couplings b12,b13,b14,b23,b24,b34'
    P = [Fraction(x) for x in d['P']]
    assert len(P) == 3
    return b, P


def system_rational(b, P):
    """The six defining polynomials as {monomial: Fraction}, written from the definition."""
    def var(name):
        return unit(VARNAMES.index(name))
    S = {i: ('s%d' % i) for i in (1, 2, 3)}
    Cc = {i: ('c%d' % i) for i in (1, 2, 3)}
    eqs = []
    for i in (1, 2, 3):
        e = {}
        def add(m, c):
            e[m] = e.get(m, 0) + c
            if e[m] == 0:
                del e[m]
        for k in (1, 2, 3, 4):
            if k == i:
                continue
            bik = b[(i, k)]
            # sin(theta_i - theta_k) = s_i c_k - c_i s_k  with s4 = 0, c4 = 1
            if k == 4:
                add(var(S[i]), bik)
            else:
                add(mmul(var(S[i]), var(Cc[k])), bik)
                add(mmul(var(Cc[i]), var(S[k])), -bik)
        add(ZERO, -P[i - 1])
        eqs.append(e)
        circ = {mmul(var(S[i]), var(S[i])): Fraction(1), mmul(var(Cc[i]), var(Cc[i])): Fraction(1), ZERO: Fraction(-1)}
        eqs.append(circ)
    return eqs


def to_integer_poly(p):
    den = 1
    for c in p.values():
        den = den * c.denominator // math.gcd(den, c.denominator)
    return primitive({m: int(c * den) for m, c in p.items() if c})


def eval_poly_in_u(p, G_u, chi):
    """p(g_1(u), .., g_6(u)) mod chi, p a Fraction polynomial in the 6 variables."""
    acc = []
    powcache = {}

    def vpow(j, e):
        key = (j, e)
        if key not in powcache:
            if e == 0:
                powcache[key] = [Fraction(1)]
            else:
                powcache[key] = umod(umul(vpow(j, e - 1), G_u[j]), chi)
        return powcache[key]
    for m, c in p.items():
        t = [Fraction(c)]
        for j, e in enumerate(m):
            if e:
                t = umod(umul(t, vpow(j, e)), chi)
        acc = uadd(acc, t)
    return umod(acc, chi)


def certify(b, P, u_coeffs=(3, -7, 5, 11, -2, 13), verbose=True, tamper=None):
    """tamper (negative controls only): 'drop_gb' removes one Groebner element, 'rur' perturbs g_1."""
    t0 = time.time()
    F = system_rational(b, P)
    Fint = [to_integer_poly(f) for f in F]
    # S1
    G = buchberger(Fint)
    G = interreduce(G)
    if tamper == 'drop_gb':
        G = G[:-1]
    LM = [lead(g) for g in G]
    # S2: audit of G, every S-pair (no criterion) and every input reduces to zero
    n_spairs = 0
    for i in range(len(G)):
        for j in range(i):
            assert reduce_full(spoly(G[i], G[j]), G, LM) == {}, 'S-pair (%d,%d) does not reduce to 0' % (i, j)
            n_spairs += 1
    for f in Fint:
        assert reduce_full(f, G, LM) == {}, 'input polynomial not in <G>'
    # S3
    std = standard_monomials(LM)
    assert std is not None, 'ideal is not zero-dimensional'
    D = len(std)
    idx = {m: k for k, m in enumerate(std)}
    GM = [to_monic(g) for g in G]

    def coords(poly):
        r = nf_rat(poly, GM)
        v = [Fraction(0)] * D
        for m, c in r.items():
            v[idx[m]] = c
        return v
    # S4: multiplication-by-u matrix columns, then Krylov vectors NF(u^k)
    upoly = {unit(j): Fraction(u_coeffs[j]) for j in range(NV) if u_coeffs[j]}
    cols = []
    for m in std:
        prod = {}
        for um, uc in upoly.items():
            mm = mmul(um, m)
            prod[mm] = prod.get(mm, 0) + uc
        cols.append(coords(prod))

    def mul_u(v):
        out = [Fraction(0)] * D
        for k, x in enumerate(v):
            if x:
                col = cols[k]
                for r in range(D):
                    if col[r]:
                        out[r] += x * col[r]
        return out
    one = coords({ZERO: Fraction(1)})
    kry = [one]
    for _ in range(D):
        kry.append(mul_u(kry[-1]))
    # matrix A with columns kry[0..D-1]; A is the change of basis from (1,u,..,u^(D-1)) to std
    A = [[kry[k][r] for k in range(D)] for r in range(D)]
    var_coords = [coords({unit(j): Fraction(1)}) for j in range(NV)]
    sols = solve_columns(A, [kry[D]] + var_coords)
    assert sols is not None, 'u is not a cyclic vector: 1,u,..,u^(D-1) dependent (u not separating or I not radical)'
    a = sols[0]
    chi = [-x for x in a] + [Fraction(1)]  # u^D - sum a_k u^k
    G_u = [utrim(s) for s in sols[1:]]
    if tamper == 'rur':
        G_u[0] = uadd(G_u[0], [Fraction(0), Fraction(1, 10 ** 30)])
    # S5
    g = ugcd(chi, uderiv(chi))
    squarefree = (len(g) == 1)
    # S6 back-substitution
    for f in F:
        assert eval_poly_in_u(f, G_u, chi) == [], 'an input equation does not vanish on V(chi)'
    lin = []
    for j in range(NV):
        lin = uadd(lin, uscale(G_u[j], Fraction(u_coeffs[j])))
    assert umod(lin, chi) == [Fraction(0), Fraction(1)], 'sum u_j g_j(u) != u mod chi'
    # S7
    n_real, seq = sturm_real_roots(chi)
    # isolate real roots (bisection with Sturm counts) and report angles numerically (illustration only)
    iseq = [positive_integer_multiple(q) for q in seq]
    bnd = 1 + max(abs(c) for c in chi[:-1])          # Cauchy bound on |roots| (chi monic)
    intervals = []
    stack = [(Fraction(-bnd), Fraction(bnd))]
    while stack:
        lo, hi = stack.pop()
        k = sturm_count_interval(iseq, lo, hi)
        if k == 0:
            continue
        if k == 1 and hi - lo < Fraction(1, 10 ** 7):
            intervals.append((lo, hi))
            continue
        mid = (lo + hi) / 2
        stack += [(lo, mid), (mid, hi)]
    # Sturm's theorem counts roots in (lo, hi]; a root exactly at a midpoint is counted once in the left half.
    angles = []
    for lo, hi in sorted(intervals):
        r = (lo + hi) / 2
        pt = [float(sum(c * r ** i for i, c in enumerate(gj))) for gj in G_u]
        angles.append([round(math.atan2(pt[2 * i], pt[2 * i + 1]), 6) for i in range(3)])
    assert len(intervals) == n_real
    res = {
        'D': D, 'groebner_basis_size': len(G), 'spairs_audited': n_spairs, 'chi_degree': len(chi) - 1,
        'squarefree': squarefree, 'back_substitution_ok': True, 'n_real': n_real,
        'n_complex_distinct': D if squarefree else None, 'u_coeffs': list(u_coeffs),
        'real_isolating_intervals': len(intervals),
        'angles_theta1_theta2_theta3_float_illustration': angles,
        'seconds': round(time.time() - t0, 2),
    }
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('params', nargs='+', help='parameter JSON files {"b": {"12": ..}, "P": [P1, P2, P3]}')
    ap.add_argument('--expect-real', type=int, nargs='*', help='expected real counts, one per file')
    ap.add_argument('--expect-D', type=int, default=20)
    ap.add_argument('--u', type=int, nargs=6, default=[3, -7, 5, 11, -2, 13])
    ap.add_argument('--json', help='write results JSON here')
    args = ap.parse_args()
    results = []
    bad = []
    for n, path in enumerate(args.params):
        b, P = parse_params(path)
        r = certify(b, P, tuple(args.u))
        r['params'] = path
        exp = args.expect_real[n] if args.expect_real else None
        r['expected_real'] = exp
        ok = (r['D'] == args.expect_D and r['squarefree'] and (exp is None or r['n_real'] == exp))
        r['ok'] = ok
        if not ok:
            bad.append(path)
        results.append(r)
        print(json.dumps({k: v for k, v in r.items() if k != 'angles_theta1_theta2_theta3_float_illustration'}))
        sys.stdout.flush()
    print('objects checked: %d parameter files; mismatches: %d' % (len(results), len(bad)))
    if args.json:
        json.dump({'objects_checked': len(results), 'mismatches': bad, 'results': results}, open(args.json, 'w'), indent=1)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
