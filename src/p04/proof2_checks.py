#!/usr/bin/env python3
"""P04 proof attempt 2: exact checks (see research/P04_PROOF_ATTEMPT_2.md).

Subcommands
  thmB6 [Q R]        build, rationalize and EXACTLY verify the continuum certificate for
                     "every H=3 cover has a modulus <= n/6" (Theorem B6), then check
                     A(n) > B(n) exactly for all n below the analytic tail bound.
  scan TH Q R        float continuum LP margin for threshold TH (e.g. 10/63)
  certs              verify the IRDCS certificates quoted in the write-up (definition level)
  bands FILE...      structural statistics of enumerated covers (lines 'SOL a,m a,m ...')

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


def load_cert(path):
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


def main(argv):
    cmd = argv[1] if len(argv) > 1 else 'thmB6'
    if cmd == 'thmB6':
        Q = int(argv[2]) if len(argv) > 2 else 60
        R = int(argv[3]) if len(argv) > 3 else 20
        res = thmB6(Q, R)
        if len(argv) > 4:
            dump_cert(res, argv[4])
    elif cmd == 'stressB6':
        stressB6(argv[2] if len(argv) > 2 else '/tmp/p04_proof2/certB6.json')
    elif cmd == 'scan':
        th = Fr(argv[2])
        Q, R = int(argv[3]), int(argv[4])
        val, _, _, nv = solve_lp(th, Q, R)
        print(f"theta={th} ({float(th):.5f}) Q={Q} R={R} vertices={nv} margin={val:.6f}")
    else:
        print(__doc__)


if __name__ == '__main__':
    main(sys.argv)
