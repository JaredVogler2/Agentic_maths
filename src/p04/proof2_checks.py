#!/usr/bin/env python3
"""P04 proof attempt 2: exact checks (see research/P04_PROOF_ATTEMPT_2.md).

Subcommands
  verifyB6 [NMAX]    LP-free exact verification of the embedded Theorem B6 certificate
                     (vertex check of the class bound; A(n)-B(n) exactly for 7<=n<=NMAX)
  smallB6            exact per-n Farkas certificates for 6<=n<=53 (moduli > n/6), brute force at n=11
  stressB6 [JSON]    random-point and all-discrete-class stress test of the class bound
  thmB6 [Q R]        build, rationalize and EXACTLY verify the continuum certificate for
                     "every H=3 cover has a modulus <= n/6" (Theorem B6), then check
                     A(n) > B(n) exactly for all n below the analytic tail bound.
  scan TH Q R        float continuum LP margin for threshold TH (e.g. 10/63)
  certs              verify the IRDCS certificates quoted in the write-up (definition level)
  referee [NA ND]    REFEREE: independent re-check of Theorem B6 (refined arrangement, all classes
                     m>n/6 for n<=ND, exact A(n)-B(n) for n<=NA, fresh small-n Farkas certificates)

Everything marked 'exact' uses fractions.Fraction only; the LP (OR-Tools GLOP) is used
solely to *find* candidate weights, which are then rationalized and re-checked exactly.
"""
import sys
import itertools
from fractions import Fraction as Fr
from math import floor, ceil

HALF = Fr(1, 2)


# ----------------------------------------------------------------------------------------
# piecewise-linear functions on a uniform grid
# ----------------------------------------------------------------------------------------
class PL:
    """continuous piecewise-linear function on [lo, hi] with values vals at lo + i*(hi-lo)/N"""

    def __init__(self, lo, hi, vals):
        self.lo, self.hi, self.v = Fr(lo), Fr(hi), [Fr(x) for x in vals]
        self.N = len(vals) - 1
        self.h = (self.hi - self.lo) / self.N

    def __call__(self, x):
        x = Fr(x)
        if x < self.lo or x > self.hi:
            raise ValueError("outside domain")
        t = (x - self.lo) / self.h
        i = floor(t)
        if i >= self.N:
            return self.v[self.N]
        f = t - i
        return self.v[i] * (1 - f) + self.v[i + 1] * f

    def integral(self):
        return self.h * (sum(self.v) - (self.v[0] + self.v[-1]) / 2)

    def lip(self):
        return max(abs(self.v[i + 1] - self.v[i]) for i in range(self.N)) / self.h

    def vmax(self):
        return max(self.v)

    def vmin(self):
        return min(self.v)


# ----------------------------------------------------------------------------------------
# the arrangement / vertex check (exact)
# ----------------------------------------------------------------------------------------
def domain_vertices(theta, Q, cs):
    """All points of the closed domain D = {theta<=mu<=1/2, 0<=alpha<=mu, alpha+2mu<=1}
    lying on two non-parallel lines of the arrangement
      alpha + j*mu = i/Q   (0<=j<=J, 0<=i<=Q),  mu = c (c in cs),  alpha = mu.
    Every vertex of every cell of the arrangement restricted to D is among them."""
    J = floor(1 / theta) + 1
    lines = set()
    for j in range(J + 1):
        for i in range(Q + 1):
            lines.add((Fr(1), Fr(j), Fr(i, Q)))
    for c in cs:
        lines.add((Fr(0), Fr(1), Fr(c)))
    lines.add((Fr(1), Fr(-1), Fr(0)))
    # domain boundary lines are in the list: mu=theta (cs[0]), mu=1/2 (cs[-1]),
    # alpha=0 (j=0,i=0), alpha+2mu=1 (j=2,i=Q), alpha=mu.
    lines = sorted(lines)
    verts = set()
    for (A1, B1, C1), (A2, B2, C2) in itertools.combinations(lines, 2):
        det = A1 * B2 - A2 * B1
        if det == 0:
            continue
        al = (C1 * B2 - C2 * B1) / det
        mu = (A1 * C2 - A2 * C1) / det
        if theta <= mu <= HALF and 0 <= al <= mu and al + 2 * mu <= 1:
            verts.add((al, mu))
    return sorted(verts)


def F(w, al, mu):
    s = Fr(0)
    j = 0
    while al + j * mu <= 1:
        s += w(al + j * mu)
        j += 1
    return s


def class_bound_check(w, U, theta, Q):
    cs = [U.lo + U.h * i for i in range(U.N + 1)]
    assert cs[0] == theta and cs[-1] == HALF
    verts = domain_vertices(theta, Q, cs)
    worst = None
    for al, mu in verts:
        g = F(w, al, mu) - U(mu)
        if worst is None or g > worst[0]:
            worst = (g, al, mu)
    return len(verts), worst


# ----------------------------------------------------------------------------------------
# discrete sums A(n), B(n)
# ----------------------------------------------------------------------------------------
def A_of(w, n):
    return sum(w(Fr(x, n)) for x in range(1, n + 1))


def B_of(U, theta, n):
    m0 = floor(theta * n) + 1
    M1 = (n - 1) // 2
    return sum(U(Fr(m, n)) for m in range(max(m0, 2), M1 + 1))


# ----------------------------------------------------------------------------------------
# LP (float) to find candidate weights
# ----------------------------------------------------------------------------------------
def solve_lp(theta, Q, R, wbound=1.0, lipw=None):
    from ortools.linear_solver import pywraplp
    cs = [theta + (HALF - theta) * Fr(i, R) for i in range(R + 1)]
    verts = domain_vertices(theta, Q, cs)
    s = pywraplp.Solver.CreateSolver('GLOP')
    inf = s.infinity()
    wv = {}
    for i in range(1, Q):
        j = min(i, Q - i)
        if j not in wv:
            wv[j] = s.NumVar(-wbound, wbound, f'w{j}')

    def Wv(i):
        j = min(i, Q - i)
        return None if j == 0 else wv[j]

    uv = [s.NumVar(0, inf, f'u{i}') for i in range(R + 1)]
    h = (HALF - theta) / R
    for al, mu in verts:
        expr = {}
        j = 0
        while al + j * mu <= 1:
            p = (al + j * mu) * Q
            i = floor(p)
            f = p - i
            for ii, c in ((i, 1 - f), (i + 1, f)):
                if c == 0 or ii > Q:
                    continue
                v = Wv(ii)
                if v is not None:
                    expr[v] = expr.get(v, 0.0) + float(c)
            j += 1
        t = (mu - theta) / h
        i = floor(t)
        f = t - i
        for ii, c in ((i, 1 - f), (i + 1, f)):
            if c == 0 or ii > R:
                continue
            expr[uv[ii]] = expr.get(uv[ii], 0.0) - float(c)
        ct = s.Constraint(-inf, 0)
        for v, c in expr.items():
            ct.SetCoefficient(v, c)
    if lipw is not None:
        for i in range(Q):
            ct = s.Constraint(-lipw / Q, lipw / Q)
            for ii, c in ((i, -1), (i + 1, 1)):
                v = Wv(ii)
                if v is not None:
                    ct.SetCoefficient(v, ct.GetCoefficient(v) + c)
    obj = s.Objective()
    for i in range(1, Q):
        obj.SetCoefficient(Wv(i), obj.GetCoefficient(Wv(i)) + 1.0 / Q)
    for i in range(R + 1):
        obj.SetCoefficient(uv[i], -float(h) * (0.5 if i in (0, R) else 1.0))
    obj.SetMaximization()
    s.Solve()
    wf = [0.0] + [Wv(i).solution_value() for i in range(1, Q)] + [0.0]
    uf = [u.solution_value() for u in uv]
    return obj.Value(), wf, uf, len(verts)


def rationalize(vals, den):
    return [Fr(round(v * den), den) for v in vals]


# ----------------------------------------------------------------------------------------
# Theorem B6
# ----------------------------------------------------------------------------------------
def thmB6(Q=60, R=20, den=4000, lipw=12, theta=Fr(1, 6), verbose=True):
    val, wf, uf, nv = solve_lp(theta, Q, R, lipw=lipw)
    if verbose:
        print(f"LP: theta={theta} Q={Q} R={R} vertices={nv} float margin={val:.6f}")
    wq = rationalize(wf, den)
    wq = [min(wq[i], wq[Q - i]) for i in range(Q + 1)]      # exact symmetry
    wq[0] = wq[Q] = Fr(0)
    w = PL(0, 1, wq)
    uq = [max(Fr(0), x) for x in rationalize(uf, den)]
    U = PL(theta, HALF, uq)
    nverts, worst = class_bound_check(w, U, theta, Q)
    delta = max(Fr(0), worst[0])
    if delta > 0:
        # raise U uniformly; rounding up delta to 1/den keeps denominators small
        delta = Fr(ceil(delta * den), den)
        U = PL(theta, HALF, [x + delta for x in uq])
        nverts, worst = class_bound_check(w, U, theta, Q)
    assert worst[0] <= 0, worst
    Iw, IU = w.integral(), U.integral()
    margin = Iw - IU
    Lw, LU, Umax = w.lip(), U.lip(), U.vmax()
    const = Lw / 2 + Umax + LU * (HALF - theta) / 4
    N0 = floor(const / margin) + 1
    if verbose:
        print(f"exact: vertices={nverts} max(F-U) at vertices = {worst[0]} (at alpha={worst[1]}, mu={worst[2]}); delta={delta}")
        print(f"exact: int w = {Iw} ({float(Iw):.6f}), int U = {IU} ({float(IU):.6f}), margin = {float(margin):.6f}")
        print(f"exact: Lip(w) = {float(Lw):.4f}, Lip(U) = {float(LU):.4f}, max U = {float(Umax):.4f}, min U = {float(U.vmin()):.4f}, max w = {float(w.vmax()):.4f}")
        print(f"tail: A(n)-B(n) >= n*margin - {float(const):.4f} > 0 for n >= N0 = {N0}")
    bad = []
    minrat = None
    for n in range(7, N0 + 1):
        if (n - 1) // 2 < floor(theta * n) + 1:
            continue  # no admissible modulus > theta n: nothing to prove
        d = A_of(w, n) - B_of(U, theta, n)
        if d <= 0:
            bad.append(n)
        elif n >= 13:
            r = d / n
            if minrat is None or r < minrat[0]:
                minrat = (r, n)
    if verbose:
        print(f"finite: n in [7,{N0}] with A(n) <= B(n): {bad}")
        if minrat:
            print(f"finite: min (A-B)/n over 13<=n<=N0 = {float(minrat[0]):.5f} at n={minrat[1]}")
    return dict(w=wq, U=[x + delta for x in uq], margin=margin, N0=N0, bad=bad, const=const)


def dump_cert(res, path):
    import json
    with open(path, 'w') as fh:
        json.dump({'theta': '1/6', 'w_grid_Q': len(res['w']) - 1, 'w': [str(x) for x in res['w']],
                   'U_grid_R': len(res['U']) - 1, 'U_on': '[1/6,1/2]', 'U': [str(x) for x in res['U']],
                   'margin': str(res['margin']), 'N0': res['N0'], 'finite_failures': res['bad']}, fh, indent=1)


# ----------------------------------------------------------------------------------------
# covers: verification and statistics
# ----------------------------------------------------------------------------------------
def verify_cover(n, classes, H=2):
    cov = [0] * (n + 1)
    mods = set()
    for a, m in classes:
        assert 1 <= a <= m and m >= 2, (a, m)
        assert m not in mods, m
        mods.add(m)
        k = 0
        for x in range(a, n + 1, m):
            cov[x] += 1
            k += 1
        assert k >= H, (a, m, k)
    assert all(c == 1 for c in cov[1:]), "not an exact cover"
    return True


def hits(n, a, m):
    return (n - a) // m + 1


def load_cert(path=None):
    if path is None or path == 'embedded':
        return PL(0, 1, [Fr(x) for x in B6_W]), PL(Fr(1, 6), HALF, [Fr(x) for x in B6_U]), None
    import json
    d = json.load(open(path))
    w = PL(0, 1, [Fr(x) for x in d['w']])
    U = PL(Fr(1, 6), HALF, [Fr(x) for x in d['U']])
    return w, U, d


def stressB6(path, samples=100000, seed=1):
    """independent checks of the class bound F <= U: random rational points of D, and every
    admissible class (a,m), m > n/6, for several n (exact arithmetic)"""
    import random
    w, U, d = load_cert(path)
    rnd = random.Random(seed)
    th = Fr(1, 6)
    worst = None
    for _ in range(samples):
        mu = th + (HALF - th) * Fr(rnd.randrange(10**6 + 1), 10**6)
        amax = min(mu, 1 - 2 * mu)
        al = amax * Fr(rnd.randrange(10**6 + 1), 10**6)
        g = F(w, al, mu) - U(mu)
        if worst is None or g > worst:
            worst = g
    print(f"random points: {samples}, max(F-U) = {float(worst):.6f}")
    for n in (60, 97, 113, 150, 211, 300):
        cnt = 0
        mx = None
        for m in range(n // 6 + 1, (n - 1) // 2 + 1):
            for a in range(1, min(m, n - 2 * m) + 1):
                g = sum(w(Fr(x, n)) for x in range(a, n + 1, m)) - U(Fr(m, n))
                cnt += 1
                if mx is None or g > mx:
                    mx = g
        print(f"n={n}: {cnt} admissible classes with m>n/6, max(W-U) = {float(mx):.6f}")


def farkas_n(n, mmin, D=840):
    """exact Farkas certificate that no fractional H=3 cover of [1,n] uses only moduli >= mmin:
    point weights w_x (rationalized LP optimum), u_m = max(0, max_a W(a,m)) computed exactly,
    success iff sum_x w_x - sum_m u_m > 0 (independent re-implementation of the referee's check)"""
    from ortools.linear_solver import pywraplp
    C = [(a, m, list(range(a, n + 1, m))) for m in range(max(2, mmin), (n - 1) // 2 + 1)
         for a in range(1, min(m, n - 2 * m) + 1)]
    if not C:
        return True, None
    lp = pywraplp.Solver.CreateSolver('GLOP')
    w = {x: lp.NumVar(-1, 1, '') for x in range(1, n + 1)}
    ms = sorted({m for _, m, _ in C})
    u = {m: lp.NumVar(0, lp.infinity(), '') for m in ms}
    for a, m, S in C:
        lp.Add(sum(w[x] for x in S) <= u[m])
    lp.Maximize(sum(w.values()) - sum(u.values()))
    lp.Solve()
    wr = {x: Fr(round(w[x].solution_value() * D), D) for x in w}
    ur = {m: Fr(0) for m in ms}
    for a, m, S in C:
        ur[m] = max(ur[m], sum(wr[x] for x in S))
    gap = sum(wr.values()) - sum(ur.values())
    return gap > 0, gap


def h3_exists_bruteforce(n):
    """plain leftmost-point backtracking for an H=3 cover of [1,n] (tiny n only)"""
    cls = {}
    for m in range(2, n):
        for a in range(1, m + 1):
            if a + 2 * m <= n:
                cls.setdefault(a, []).append((m, frozenset(range(a, n + 1, m))))
    def rec(covered, used):
        x = next((y for y in range(1, n + 1) if y not in covered), None)
        if x is None:
            return True
        for m in range(2, n):
            if m in used:
                continue
            a = (x - 1) % m + 1
            if a != x and a not in covered:
                continue
            S = frozenset(range(a, n + 1, m))
            if len(S) < 3 or (S & covered):
                continue
            if rec(covered | S, used | {m}):
                return True
        return False
    return rec(frozenset(), frozenset())


def smallB6(lo=6, hi=53):
    bad = []
    for n in range(lo, hi + 1):
        ok, gap = farkas_n(n, n // 6 + 1)
        if not ok:
            bad.append(n)
    print(f"exact per-n Farkas certificates (moduli > n/6), n={lo}..{hi}: missing at {bad}")
    for n in bad:
        print(f"  n={n}: brute-force H=3 cover exists? {h3_exists_bruteforce(n)}")


CERTS = [  # one cover per reflection pair: every IRDCS with at most two 2-hit classes, n = 53..58
    (53, [(6, 9), (9, 10), (10, 11), (4, 12), (5, 13), (8, 14), (11, 15), (14, 16), (3, 17), (17, 18), (7, 20),
          (13, 21), (1, 22), (2, 23), (12, 26)]),
    (55, [(4, 9), (7, 10), (8, 11), (12, 13), (6, 14), (14, 15), (10, 16), (16, 17), (3, 18), (5, 19), (15, 20),
          (11, 21), (1, 22), (2, 26), (9, 27), (18, 28)]),
    (57, [(4, 7), (10, 10), (5, 11), (12, 12), (8, 13), (9, 17), (15, 18), (3, 19), (17, 20), (14, 21), (1, 22),
          (6, 23), (7, 24), (19, 25), (2, 26), (13, 29)]),
    (57, [(6, 9), (10, 10), (5, 11), (11, 12), (13, 13), (4, 14), (14, 15), (2, 17), (7, 18), (3, 19), (17, 20),
          (12, 22), (8, 23), (21, 24), (1, 27), (9, 39)]),
    (57, [(4, 8), (6, 9), (9, 10), (2, 12), (8, 13), (3, 14), (10, 15), (16, 16), (5, 18), (18, 19), (1, 21),
          (13, 22), (7, 23), (27, 27), (11, 35)]),
    (58, [(9, 9), (10, 10), (5, 12), (8, 13), (7, 15), (12, 16), (15, 17), (6, 18), (19, 19), (3, 20), (14, 21),
          (11, 22), (2, 23), (1, 25), (13, 26), (4, 27), (16, 30)]),
]


def certs():
    for n, cl in CERTS:
        verify_cover(n, cl, H=2)
        two = [(a, a + m) for a, m in cl if hits(n, a, m) == 2]
        h0 = sum(1 for a, m in cl if (0 - a) % m == 0)
        h1 = sum(1 for a, m in cl if (n + 1 - a) % m == 0)
        print(f"n={n}: valid IRDCS, {len(cl)} classes, 2-hit classes {two}, h(0)={h0}, h(n+1)={h1}, "
              f"min modulus {min(m for _, m in cl)}, heft {float(sum(Fr(1, m) for _, m in cl)):.4f}")


# Theorem B6 certificate (exact; found by thmB6 with Q=60, R=20, den=4000, lipw=12)
B6_W = ['0', '67/500', '457/2000', '311/1000', '1551/4000', '473/1000', '2253/4000', '1297/2000', '367/500', '3253/4000', '3571/4000', '377/400', '3969/4000', '249/250', '1', '1941/2000', '114/125', '1667/2000', '2949/4000', '491/800', '1907/4000', '617/2000', '217/2000', '-73/1000', '-873/4000', '-1481/4000', '-387/800', '-2253/4000', '-2579/4000', '-2857/4000', '-1473/2000', '-2857/4000', '-2579/4000', '-2253/4000', '-387/800', '-1481/4000', '-873/4000', '-73/1000', '217/2000', '617/2000', '1907/4000', '491/800', '2949/4000', '1667/2000', '114/125', '1941/2000', '1', '249/250', '3969/4000', '377/400', '3571/4000', '3253/4000', '367/500', '1297/2000', '2253/4000', '473/1000', '1551/4000', '311/1000', '457/2000', '67/500', '0']  # w(i/60), i=0..60
B6_U = ['2167/1000', '246/125', '7511/4000', '277/160', '1239/800', '591/400', '2761/2000', '5113/4000', '4993/4000', '1171/1000', '4327/4000', '539/500', '4199/4000', '3709/4000', '3097/4000', '2091/4000', '501/2000', '1/4000', '1/4000', '1/4000', '1/4000']  # U(1/6 + j/60), j=0..20


def verifyB6(nmax_exact=None):
    """LP-free exact verification of the embedded Theorem B6 certificate."""
    th = Fr(1, 6)
    w = PL(0, 1, [Fr(x) for x in B6_W])
    U = PL(th, HALF, [Fr(x) for x in B6_U])
    assert w.v[0] == 0 and w.v[-1] == 0 and min(U.v) >= 0 and max(w.v) == 1
    nverts, worst = class_bound_check(w, U, th, 60)
    print(f"class bound: {nverts} vertices of the arrangement in D, max(F-U) = {worst[0]}  -> {'OK' if worst[0] <= 0 else 'FAIL'}")
    margin = w.integral() - U.integral()
    Lw, LU, Umax = w.lip(), U.lip(), U.vmax()
    const = Lw / 2 + Umax + LU / 12
    N0 = floor(const / margin) + 1
    print(f"int w = {w.integral()}, int U = {U.integral()}, margin = {margin} = {float(margin):.6f}")
    print(f"Lip w = {Lw}, Lip U = {LU}, max U = {Umax}; tail constant = {const} = {float(const):.4f}; tail valid for n >= {N0}")
    hi = nmax_exact or N0
    bad, bad2 = [], []
    for n in range(7, hi + 1):
        if (n - 1) // 2 < n // 6 + 1:
            continue
        dlt = A_of(w, n) - B_of(U, th, n)
        if dlt <= 0:
            bad.append(n)
        if dlt <= 2:
            bad2.append(n)
    print(f"exact A(n)-B(n) for 7<=n<={hi}: A<=B exactly at n in {bad}")
    print(f"exact: A(n)-B(n) <= 2 at n in [..] with max n = {max(bad2)}; tail gives A-B>2 for n >= {floor((const + 2) / margin) + 1}")
    return worst[0] <= 0


# ----------------------------------------------------------------------------------------
# REFEREE (independent) checks of Theorem B6 / Theorem C -- added by the referee of attempt 2.
# Shares no function with the code above (no PL, F, domain_vertices, A_of, B_of, farkas_n):
# the certificate is read from the markdown write-up AND from B6_W/B6_U and compared, the
# arrangement is rebuilt independently, n-loops use scaled integers, and small-n Farkas
# certificates are re-derived and checked in integer arithmetic.
# ----------------------------------------------------------------------------------------
def referee(nmax_amb=2000, nmax_disc=400):
    import os, re
    doc = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'research', 'P04_PROOF_ATTEMPT_2.md')
    txt = open(doc).read()
    blk = txt[txt.index('W_0 … W_30 are:'):]
    blk = blk[blk.index(':') + 1:blk.index('So w(0)')]
    W31 = [Fr(s.replace('−', '-')) for s in re.findall(r'[−-]?\d+(?:/\d+)?', blk)]
    blk = txt[txt.index('values U_0 … U_20:') + len('values U_0 … U_20:'):]
    U21 = [Fr(s) for s in re.findall(r'\d+(?:/\d+)?', blk[:blk.index('All U_j')])]
    Wn = W31 + W31[-2::-1]
    assert len(Wn) == 61 and len(U21) == 21
    assert Wn == [Fr(x) for x in B6_W] and U21 == [Fr(x) for x in B6_U], 'markdown and code certificates differ'
    assert Wn[0] == Wn[60] == 0 and max(Wn) == 1 and min(U21) > 0
    Wi, Ui = [int(v * 4000) for v in Wn], [int(v * 4000) for v in U21]
    assert [Fr(v, 4000) for v in Wi] == Wn and [Fr(v, 4000) for v in Ui] == U21

    def wq(x):                                   # exact w at a rational x in [0,1]
        t = 60 * x
        i = t.numerator // t.denominator
        return Wn[60] if i == 60 else Wn[i] + (t - i) * (Wn[i + 1] - Wn[i])

    def uq(mu):                                  # exact U at a rational mu in [1/6,1/2]
        t = 60 * mu - 10
        j = t.numerator // t.denominator
        return U21[20] if j == 20 else U21[j] + (t - j) * (U21[j + 1] - U21[j])

    def ws(x, n):                                # 4000*n*w(x/n), integer
        i, r = divmod(60 * x, n)
        return Wi[60] * n if i == 60 else Wi[i] * (n - r) + Wi[i + 1] * r

    def us(m, n):                                # 4000*n*U(m/n), integer
        j, r = divmod(60 * m - 10 * n, n)
        return Ui[20] * n if j == 20 else Ui[j] * (n - r) + Ui[j + 1] * r

    # (1) class bound on a REFINED arrangement: alpha + j mu = i/120 (j<=8), mu = i/120, alpha = mu, alpha = mu/2
    L = {(Fr(1), Fr(j), Fr(i, 120)) for j in range(9) for i in range(121)}
    L |= {(Fr(0), Fr(1), Fr(i, 120)) for i in range(20, 61)} | {(Fr(1), Fr(-1), Fr(0)), (Fr(2), Fr(-1), Fr(0))}
    L = list(L)
    best, nv = None, 0
    seen = set()
    for p in range(len(L)):
        a1, b1, c1 = L[p]
        for q in range(p + 1, len(L)):
            a2, b2, c2 = L[q]
            det = a1 * b2 - a2 * b1
            if det == 0:
                continue
            al, mu = (c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det
            if not (Fr(1, 6) <= mu <= HALF and 0 <= al <= mu and al + 2 * mu <= 1) or (al, mu) in seen:
                continue
            seen.add((al, mu))
            s, x = Fr(0), al
            while x <= 1:
                s += wq(x)
                x += mu
            g = s - uq(mu)
            if best is None or g > best:
                best = g
    print(f"[referee] refined arrangement: {len(L)} lines, {len(seen)} vertices in D, max(F-U) = {best} -> {'OK' if best <= 0 else 'FAIL'}")
    # (2) every admissible class with m > n/6, 7 <= n <= nmax_disc
    worst, cnt = None, 0
    for n in range(7, nmax_disc + 1):
        wv = [0] + [ws(x, n) for x in range(1, n + 1)]
        for m in range(n // 6 + 1, (n - 1) // 2 + 1):
            u = us(m, n)
            for a in range(1, min(m, n - 2 * m) + 1):
                g = sum(wv[a::m]) - u
                cnt += 1
                if worst is None or g > worst:
                    worst = g
    print(f"[referee] discrete class bound: {cnt} classes (7<=n<={nmax_disc}), max 4000n(W-U) = {worst} -> {'OK' if worst <= 0 else 'FAIL'}")
    # (3) exact A(n)-B(n), 1 <= n <= nmax_amb, and the tail inequality
    h = Fr(1, 60)
    delta = h * (sum(Wn) - (Wn[0] + Wn[-1]) / 2) - h * (sum(U21) - (U21[0] + U21[-1]) / 2)
    c = Fr(12, 2) + max(U21) + (max(abs(U21[j + 1] - U21[j]) for j in range(20)) / h) / 12
    assert max(abs(Wn[i + 1] - Wn[i]) for i in range(60)) / h == 12
    bad, le2, tail = [], [], []
    for n in range(1, nmax_amb + 1):
        if (n - 1) // 2 < max(2, n // 6 + 1):
            continue
        d = Fr(sum(ws(x, n) for x in range(1, n + 1)) - sum(us(m, n) for m in range(max(2, n // 6 + 1), (n - 1) // 2 + 1)), 4000 * n)
        if d <= 0: bad.append(n)
        if d <= 2: le2.append(n)
        if d < delta * n - c: tail.append(n)
    print(f"[referee] delta = {delta}, tail constant = {c}; A<=B at {bad}; max n with A-B<=2: {max(le2)}; tail inequality violated at {tail}")
    # (4) small n: fresh exact Farkas certificates (moduli > n/6) for every n where A(n) <= B(n), and n=11 by search
    from ortools.linear_solver import pywraplp
    for n in bad:
        C = [(m, list(range(a, n + 1, m))) for m in range(n // 6 + 1, (n - 1) // 2 + 1) for a in range(1, min(m, n - 2 * m) + 1)]
        s = pywraplp.Solver.CreateSolver('GLOP')
        wv = [None] + [s.NumVar(-1, 1, '') for _ in range(n)]
        ms = sorted({m for m, _ in C})
        uv = {m: s.NumVar(0, s.infinity(), '') for m in ms}
        for m, S in C:
            s.Add(sum(wv[x] for x in S) <= uv[m])
        s.Maximize(sum(wv[1:]) - sum(uv.values()))
        s.Solve()
        ci = [0] + [round(wv[x].solution_value() * 5040) for x in range(1, n + 1)]
        gap = sum(ci) - sum(max([0] + [sum(ci[x] for x in S) for mm, S in C if mm == m]) for m in ms)
        if gap > 0:
            print(f"[referee] n={n}: exact Farkas certificate, gap = {Fr(gap, 5040)}")
        else:
            cov, used = [False] * (n + 1), set()
            def rec():
                x = next((y for y in range(1, n + 1) if not cov[y]), None)
                if x is None:
                    return True
                for m in range(max(2, x, n // 6 + 1), n):
                    S = range(x, n + 1, m)
                    if m in used or len(S) < 3 or any(cov[y] for y in S):
                        continue
                    for y in S: cov[y] = True
                    used.add(m)
                    if rec():
                        return True
                    used.discard(m)
                    for y in S: cov[y] = False
                return False
            print(f"[referee] n={n}: no Farkas certificate; exhaustive search finds an H=3 cover with moduli > n/6: {rec()}")


def main(argv):
    cmd = argv[1] if len(argv) > 1 else 'thmB6'
    if cmd == 'referee':
        referee(*(int(a) for a in argv[2:4]))
        return
    if cmd == 'thmB6':
        Q = int(argv[2]) if len(argv) > 2 else 60
        R = int(argv[3]) if len(argv) > 3 else 20
        res = thmB6(Q, R)
        if len(argv) > 4:
            dump_cert(res, argv[4])
    elif cmd == 'stressB6':
        stressB6(argv[2] if len(argv) > 2 else 'embedded')
    elif cmd == 'verifyB6':
        verifyB6(int(argv[2]) if len(argv) > 2 else 900)
    elif cmd == 'smallB6':
        smallB6()
    elif cmd == 'certs':
        certs()
    elif cmd == 'scan':
        th = Fr(argv[2])
        Q, R = int(argv[3]), int(argv[4])
        val, _, _, nv = solve_lp(th, Q, R)
        print(f"theta={th} ({float(th):.5f}) Q={Q} R={R} vertices={nv} margin={val:.6f}")
    else:
        print(__doc__)


if __name__ == '__main__':
    main(sys.argv)
