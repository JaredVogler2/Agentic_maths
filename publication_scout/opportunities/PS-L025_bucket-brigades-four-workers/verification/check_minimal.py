#!/usr/bin/env python3
"""PS-L025 minimal definition-level checker (standard library only, exact Fractions).

Written from verification/SPEC.md; imports no project code. Model: ADLM 2026 (arXiv:2604.17127v1) Sec. 1.2,
n = 4: constant speeds, blocking, instantaneous walk-back. Checks M1-M6 of SPEC.md.

usage: python3 check_minimal.py                 # all checks; last line "CHECK_MINIMAL PASS", exit 0
       python3 check_minimal.py --mutate KIND   # negative control; prints "REJECT" and exits 3 if caught,
                                                # prints "ACCEPT(!)" and exits 0 if the mutation slipped through
KIND in: speeds_order speeds_guard orbit_point poly_coeff trace no_blocking schur
"""
import random
import sys
from fractions import Fraction as Fr
from itertools import combinations

MUT = None
FAILS = []
COUNT = {}


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        if MUT is None:
            print("  FAIL:", msg)
    return cond


def bump(key, k=1):
    COUNT[key] = COUNT.get(key, 0) + k


# ----------------------------------------------------------------------------------------------- the model
def event_map(x, v):
    """Definition: free worker moves at v_i; worker at its successor moves at min(v_i, successor's velocity);
    worker n at v_n; reset when x_n reaches 1: (0, x_1, ..., x_{n-1})."""
    n = len(x)
    x = list(x)
    for _ in range(10 * n + 10):
        vel = [None] * n
        vel[n - 1] = v[n - 1]
        for i in range(n - 2, -1, -1):
            vel[i] = v[i] if x[i] < x[i + 1] else min(v[i], vel[i + 1])
        t_end = (1 - x[n - 1]) / vel[n - 1]
        t = t_end
        for i in range(n - 1):
            if x[i] < x[i + 1] and vel[i] > vel[i + 1]:
                t = min(t, (x[i + 1] - x[i]) / (vel[i] - vel[i + 1]))
        x = [x[i] + vel[i] * t for i in range(n)]
        if any(x[i] > x[i + 1] for i in range(n - 1)):
            raise AssertionError("overtaking")
        if t == t_end:
            return [Fr(0)] + x[:n - 1]
    raise AssertionError("too many events")


def closed_map(x, v):
    """Prop. 2.1: z_n = 1, z_i = min(x_i + r_i s, z_{i+1}); F(x) = (0, z_1, ..., z_{n-1})."""
    n = len(x)
    s = 1 - x[-1]
    if MUT == "no_blocking":
        return [Fr(0)] + [min(x[i] + v[i] / v[-1] * s, Fr(1)) for i in range(n - 1)]
    z = [None] * n
    z[n - 1] = Fr(1)
    for i in range(n - 2, -1, -1):
        z[i] = min(x[i] + v[i] / v[-1] * s, z[i + 1])
    return [Fr(0)] + z[:n - 1]


def gaps(x):
    return [x[k + 1] - x[k] for k in range(len(x) - 1)] + [1 - x[-1]]


def zset(x):
    return frozenset(k + 1 for k, d in enumerate(gaps(x)) if d == 0)


def d_to_x(d):
    x = [Fr(0)]
    for k in range(len(d) - 1):
        x.append(x[-1] + d[k])
    return x


def rot(Z):
    return frozenset(k % 4 + 1 for k in Z)


# ----------------------------------------------------------------------------------------------- polynomials
def P(*terms):
    """polynomial in (r1, r2, r3) as {(e1, e2, e3): coefficient}"""
    out = {}
    for c, e in terms:
        out[e] = out.get(e, 0) + c
    return out


def ev(p, r):
    return sum(Fr(c) * r[0] ** e[0] * r[1] ** e[1] * r[2] ** e[2] for e, c in p.items())


GAMMA = P((1, (2, 1, 0)), (-2, (1, 0, 1)), (-1, (0, 2, 0)), (1, (0, 1, 2)), (1, (0, 0, 0)))
NG = P((1, (1, 1, 0)), (-1, (1, 0, 1)), (-1, (0, 1, 0)), (1, (0, 0, 2)), (-1, (0, 0, 1)), (1, (0, 0, 0)))
NB = P((1, (2, 0, 1)), (-1, (2, 0, 0)), (1, (1, 1, 0)), (-1, (1, 0, 2)), (-1, (0, 2, 0)), (1, (0, 1, 2)),
       (-1, (0, 1, 1)), (1, (0, 1, 0)))
NC = P((1, (2, 0, 0)), (-1, (1, 0, 1)), (-1, (1, 0, 0)), (1, (0, 1, 1)), (-1, (0, 1, 0)), (1, (0, 0, 0)))
NE = P((1, (1, 1, 1)), (-2, (1, 0, 1)), (1, (1, 0, 0)), (-1, (0, 2, 1)), (1, (0, 2, 0)), (1, (0, 1, 2)),
       (-1, (0, 1, 1)), (-1, (0, 1, 0)), (1, (0, 0, 1)))
NF = P((1, (2, 0, 0)), (1, (1, 2, 0)), (-1, (1, 1, 1)), (-1, (1, 1, 0)), (-1, (1, 0, 0)), (-1, (0, 2, 0)),
       (1, (0, 1, 2)), (1, (0, 1, 0)), (-1, (0, 0, 2)), (1, (0, 0, 1)))


def NH(r):  # (r2 - 1)(r1 - r2 + r3 - 1)
    return (r[1] - 1) * (r[0] - r[1] + r[2] - 1)


ZREP = {'empty': frozenset(), 'one': frozenset({4}), 'adjacent': frozenset({1, 2}), 'opposite': frozenset({1, 3})}
PERIOD = {'empty': 1, 'one': 4, 'adjacent': 4, 'opposite': 2}


def closed_forms(name, r):
    ph = closed_forms_exact(name, r)
    if MUT == "orbit_point":  # move each phase inside its face: +eps on the first free gap, -eps on the second
        eps = Fr(1, 10 ** 6)
        out = []
        for q in ph:
            q = list(q)
            fr = [k for k in range(4) if q[k] != 0]
            q[fr[0]] += eps
            q[fr[1]] -= eps
            out.append(q)
        ph = out
    return ph


def closed_forms_exact(name, r):
    r1, r2, r3 = r
    if name == 'empty':
        S = r1 + r2 + r3 + 1
        return [[r1 / S, r2 / S, r3 / S, 1 / S]]
    if name == 'adjacent':
        a = r1 * (r3 - 1) / (r1 * r3 - 1)
        return [[Fr(0), Fr(0), a, 1 - a], [r3 * (r1 - 1) / (r1 * r3 - 1), Fr(0), Fr(0), (r3 - 1) / (r1 * r3 - 1)],
                [a, 1 - a, Fr(0), Fr(0)], [Fr(0), a, 1 - a, Fr(0)]]
    if name == 'opposite':
        b = r2 / (1 + r2)
        return [[Fr(0), b, Fr(0), 1 - b], [b, Fr(0), 1 - b, Fr(0)]]
    nb = NB
    if MUT == "poly_coeff":
        nb = dict(NB)
        nb[(1, 1, 0)] = 2  # planted wrong coefficient of r1*r2
    G, g, bb, c, e, f, h = ev(GAMMA, r), ev(NG, r), ev(nb, r), ev(NC, r), ev(NE, r), ev(NF, r), NH(r)
    ph = [[r1 * g, bb, c, 0], [0, r1 * g, bb, c], [r2 * c, 0, e, h], [r1 * h, f, 0, g]]
    ph = [[Fr(t) / G for t in q] for q in ph]
    return ph


def chi(name, r):
    """characteristic polynomial on the direction space, coefficients low -> high degree"""
    r1, r2, r3 = r
    if name == 'empty':
        return [r1, r2, r3, Fr(1)]
    if name == 'one':
        T = 2 * r1 * r3 + r2 ** 2 - r2 * r3 ** 2
        if MUT == "trace":
            T = T + r1
        return [r1 ** 2 * r2, -T, Fr(1)]
    if name == 'adjacent':
        return [-r1 * r3, Fr(1)]
    return [r2, Fr(1)]


# ----------------------------------------------------------------------------------------------- linear algebra
def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def inverse(M):
    k = len(M)
    A = [list(row) + [Fr(int(i == j)) for j in range(k)] for i, row in enumerate(M)]
    for c in range(k):
        piv = next(i for i in range(c, k) if A[i][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        A[c] = [a / A[c][c] for a in A[c]]
        for i in range(k):
            if i != c and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[c])]
    return [row[k:] for row in A]


def charpoly(M):
    """Faddeev-LeVerrier: det(lam I - M), coefficients low -> high."""
    m = len(M)
    c = [Fr(0)] * (m + 1)
    c[m] = Fr(1)
    Mk = [[Fr(0)] * m for _ in range(m)]
    I = [[Fr(int(i == j)) for j in range(m)] for i in range(m)]
    for k in range(1, m + 1):
        Mk = matmul(M, [[Mk[i][j] + c[m - k + 1] * I[i][j] for j in range(m)] for i in range(m)])
        c[m - k] = -sum(Mk[i][i] for i in range(m)) / k
    return c


def polymul(a, b):
    out = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def schur_inside(a):
    """Exact Schur-Cohn: True iff every root of sum a_k z^k (real coefficients, a_m != 0) has |z| < 1."""
    a = list(a)
    while len(a) > 1:
        m = len(a) - 1
        if abs(a[0]) >= abs(a[m]):
            return False
        b = [a[m] * a[k] - a[0] * a[m - k] for k in range(m + 1)]  # b[0] == 0
        a = b[1:]
    return True


def expanding(c):
    """every root of the polynomial c (low -> high) has modulus > 1 (c(0) != 0, reversal Schur-stable)"""
    if MUT == "schur":
        c = polymul([Fr(-1, 2), Fr(1)], [Fr(-3), Fr(1)])
    return c[0] != 0 and schur_inside(list(reversed(c)))


# ----------------------------------------------------------------------------------------------- speed grids
def from_r(r):
    return [Fr(r[0]), Fr(r[1]), Fr(r[2]), Fr(1)]


VALS = [Fr(11, 10), Fr(5, 4), Fr(3, 2), Fr(2), Fr(5, 2), Fr(3), Fr(4), Fr(7), Fr(10)]
GRID = [from_r(c) for c in combinations(sorted(VALS, reverse=True), 3)]  # 84 strictly decreasing
NEAR = [from_r((1 + Fr(3, 1000), 1 + Fr(2, 1000), 1 + Fr(1, 1000))),
        from_r((Fr(4) + Fr(1, 1000), Fr(4), Fr(2))), from_r((Fr(3), Fr(2) + Fr(1, 1000), Fr(2))),
        from_r((Fr(3), Fr(2), 1 + Fr(1, 1000))), from_r((1 + Fr(2, 10 ** 6), 1 + Fr(1, 10 ** 6), Fr(1) + Fr(1, 10 ** 7)))]
TIES = [from_r(c) for c in [(3, 2, 2), (5, Fr(3, 2), Fr(3, 2)), (4, 3, 3), (Fr(11, 10), Fr(21, 20), Fr(21, 20)),
                            (3, 2, 1), (5, 3, 1), (Fr(7, 2), Fr(3, 2), 1), (Fr(3, 2), Fr(5, 4), 1),
                            (Fr(1001, 1000), Fr(1000001, 1000000), 1)]]


def guard(v):
    """hypothesis of Theorem A' (includes Theorem A): v1 > v2 >= v3 >= v4 > 0 and v2 > v4"""
    return v[0] > v[1] >= v[2] >= v[3] > 0 and v[1] > v[3]


def classes_at(v):
    return [c for c in ZREP if not (c == 'adjacent' and v[2] == v[3])]


# ----------------------------------------------------------------------------------------------- M1
def m1():
    rng = random.Random(11)
    n_ok = 0
    for _ in range(2000):
        n = rng.choice([2, 3, 4, 5])
        den = rng.choice([4, 9, 31])
        if rng.random() < 0.6:
            v = [Fr(q, den) for q in sorted(rng.sample(range(den + 1, 7 * den), n - 1), reverse=True)] + [Fr(1)]
        else:
            v = [Fr(rng.randint(1, 6 * den), den) for _ in range(n)]
        x = [Fr(0)] + sorted(Fr(rng.randint(0, den), den) for _ in range(n - 1))
        if n >= 3 and rng.random() < 0.3:
            i = rng.randrange(1, n - 1)
            x[i] = x[i + 1]
        n_ok += check(closed_map(x, v) == event_map(x, v), "M1 closed form != event map v=%s x=%s" % (v, x))
    bump("M1 resets: closed form == event simulation", n_ok)


# ----------------------------------------------------------------------------------------------- M2
def m2(vs):
    std = [[Fr(0), Fr(0), Fr(0), Fr(0)], [Fr(0), Fr(1), Fr(1), Fr(1)], [Fr(0), Fr(0), Fr(1), Fr(1)],
           [Fr(0), Fr(0), Fr(0), Fr(1)]]
    for v in vs:
        ok = all(closed_map(std[t], v) == std[(t + 1) % 4] and event_map(std[t], v) == std[(t + 1) % 4]
                 for t in range(4))
        if check(ok, "M2 standard cycle fails at v=%s" % v):
            bump("M2 speed vectors with exact standard 4-cycle")


# ----------------------------------------------------------------------------------------------- M3
def orbit_ok(name, v, ph, use_event):
    Z = ZREP[name]
    p = PERIOD[name]
    ok = len(ph) == p
    for t in range(p):
        d = ph[t]
        if not (sum(d) == 1 and all(c >= 0 for c in d)):
            return False  # not a state of the simplex
        ok &= zset(d_to_x(d)) == Z
        ok &= all(d[k] > 0 for k in range(4) if (k + 1) not in Z)
        y = closed_map(d_to_x(d), v)
        ok &= gaps(y) == ph[(t + 1) % p]
        if use_event:
            ok &= event_map(d_to_x(d), v) == y
        Z = rot(Z)
    x0 = d_to_x(ph[0])
    y = x0
    for t in range(1, p):
        y = closed_map(y, v)
        ok &= y != x0  # minimal period p
    return ok


def m3(vs, use_guard=True):
    for v in vs:
        if use_guard and not check(guard(v), "M3 input guard: v=%s violates v1>v2>=v3>=v4, v2>v4" % v):
            continue
        r = (v[0] / v[3], v[1] / v[3], v[2] / v[3])
        for name in ZREP:
            ph = closed_forms(name, r) if not (name == 'adjacent' and r[2] == 1) else None
            if name == 'adjacent' and r[2] == 1:
                # Theorem A': O_adj degenerates onto the standard cycle (a = 0)
                a = r[0] * (r[2] - 1) / (r[0] * r[2] - 1)
                degen = [[Fr(0), Fr(0), a, 1 - a], [r[2] * (r[0] - 1) / (r[0] * r[2] - 1), 0, 0,
                                                    (r[2] - 1) / (r[0] * r[2] - 1)], [a, 1 - a, 0, 0], [0, a, 1 - a, 0]]
                if check(all(sorted(q) == [0, 0, 0, 1] for q in degen), "M3 O_adj not degenerate at v3=v4 v=%s" % v):
                    bump("M3 degenerate O_adj (v3 = v4) on the standard cycle")
                continue
            if check(orbit_ok(name, v, ph, use_event=True), "M3 orbit %s fails at v=%s" % (name, v)):
                bump("M3 exceptional orbits exact (true map, event sim, zero sets, min period)")
        S = sum(v)
        xs = [Fr(0), v[0] / S, (v[0] + v[1]) / S, (v[0] + v[1] + v[2]) / S]
        if check(d_to_x(closed_forms('empty', r)[0]) == xs and closed_map(xs, v) == xs, "M3 x* != ADLM formula v=%s" % v):
            bump("M3 balanced fixed point == ADLM p.3 formula")


# ----------------------------------------------------------------------------------------------- M4
def Fp(x, v, p):
    for _ in range(p):
        x = closed_map(x, v)
    return x


def m4(vs):
    for v in vs:
        r = (v[0] / v[3], v[1] / v[3], v[2] / v[3])
        for name in classes_at(v):
            Z = ZREP[name]
            p = PERIOD[name]
            free = [k for k in range(4) if (k + 1) not in Z]
            m = len(free)
            dstar = closed_forms(name, r)[0]
            minpos = min(dstar[k] for k in free)
            Qs = []
            for h in (minpos / 1000, minpos / 3000):
                cols_in, cols_out = [], []
                for j in range(m):
                    d = list(dstar)
                    if j > 0:  # direction e_{f_j} - e_{f_0} inside the face, sum zero
                        d[free[j]] += h
                        d[free[0]] -= h
                    y = gaps(Fp(d_to_x(d), v, p))
                    if not check(all(y[k] == 0 for k in range(4) if (k + 1) in Z), "M4 left face %s v=%s" % (name, v)):
                        break
                    cols_in.append([d[k] for k in free])
                    cols_out.append([y[k] for k in free])
                if len(cols_in) < m:
                    Qs.append(None)
                    continue
                B = [[cols_in[j][i] for j in range(m)] for i in range(m)]
                Bp = [[cols_out[j][i] for j in range(m)] for i in range(m)]
                Qs.append(matmul(Bp, inverse(B)))
            ok_aff = check(Qs[0] is not None and Qs[0] == Qs[1], "M4 F^p not affine near the orbit %s v=%s" % (name, v))
            if not ok_aff:
                continue
            cp = charpoly(Qs[0])
            ok_cp = check(cp == polymul([Fr(-1), Fr(1)], chi(name, r)), "M4 charpoly mismatch %s v=%s" % (name, v))
            ok_ex = check(expanding(chi(name, r)), "M4 not expanding %s v=%s" % (name, v))
            if ok_aff and ok_cp and ok_ex:
                bump("M4 return maps: affine, charpoly = (lam-1)chi, chi expanding (exact Schur-Cohn)")


# ----------------------------------------------------------------------------------------------- M5
def m5(vs, starts, cap):
    rng = random.Random(2026)
    out = {'STD': 0, 'EXC': 0, 'UNDECIDED': 0}
    steps = 0
    for v in vs:
        r = (v[0] / v[3], v[1] / v[3], v[2] / v[3])
        exc = set()
        for name in classes_at(v):
            for d in closed_forms(name, r):
                exc.add(tuple(d_to_x(d)))
        for _ in range(starts):
            den = rng.choice([7, 60, 997])
            x = [Fr(0)] + sorted(Fr(rng.randint(0, den), den) for _ in range(3))
            st = 'UNDECIDED'
            for _k in range(cap):
                if len(zset(x)) == 3:
                    st = 'STD'
                    break
                if tuple(x) in exc:
                    st = 'EXC'
                    break
                y = closed_map(x, v)
                check(zset(y) >= rot(zset(x)), "M5 Lemma 1 (glue never lost) violated v=%s x=%s" % (v, x))
                steps += 1
                x = y
            out[st] += 1
    check(out['UNDECIDED'] == 0, "M5 undecided orbits: %s" % out)
    bump("M5 orbits reaching the standard cycle", out['STD'])
    bump("M5 orbits landing exactly on an exceptional orbit", out['EXC'])
    bump("M5 reset steps checked for Lemma 1", steps)
    return out


# ----------------------------------------------------------------------------------------------- M6
def m6():
    v = [Fr(2), Fr(1), Fr(1), Fr(1)]
    for k in range(1, 10):
        a = Fr(k, 10)
        x = [Fr(0), Fr(0), a, a]
        if check(Fp(x, v, 4) == x and len(zset(x)) == 2, "M6 tie family a=%s" % a):
            bump("M6 neutral-family points at v=(2,1,1,1) (scope: v2=v3=v4 excluded)")


# ----------------------------------------------------------------------------------------------- main
def run_mutation(kind):
    global MUT
    MUT = kind
    sample = GRID[::7] + TIES[:3]
    if kind == "speeds_order":
        bad = [from_r(c) for c in [(4, 2, 3), (3, 2, Fr(5, 2)), (5, Fr(3, 2), 2), (Fr(5, 2), Fr(5, 4), Fr(3, 2))]]
        m3(bad, use_guard=False)
    elif kind == "speeds_guard":
        m3([from_r((4, 2, 3))], use_guard=True)
    elif kind == "orbit_point":
        m3(sample)
        n_orb = sum(len(classes_at(v)) for v in sample)
        n_rej = sum(1 for f in FAILS if f.startswith("M3 orbit"))
        print("perturbed orbits rejected: %d of %d" % (n_rej, n_orb))
        if n_rej != n_orb:
            print("MUTATION orbit_point: ACCEPT(!) -- %d perturbed orbits were accepted" % (n_orb - n_rej))
            sys.exit(0)
    elif kind == "poly_coeff":
        m3(sample)
    elif kind in ("trace", "schur"):
        m4(sample)
    elif kind == "no_blocking":
        m1()
    else:
        print("unknown mutation", kind)
        sys.exit(2)
    if FAILS:
        print("MUTATION %s: REJECT (%d failed checks; first: %s)" % (kind, len(FAILS), FAILS[0]))
        sys.exit(3)
    print("MUTATION %s: ACCEPT(!) -- the checker did not catch the planted error" % kind)
    sys.exit(0)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--mutate":
        run_mutation(sys.argv[2])
    if len(sys.argv) != 1:
        print(__doc__)
        sys.exit(2)
    # self-test of the Schur-Cohn routine on polynomials with known roots
    st = [(polymul([Fr(-1, 2), Fr(1)], [Fr(1, 3), Fr(1)]), True), (polymul([Fr(-1, 2), Fr(1)], [Fr(-2), Fr(1)]), False),
          ([Fr(1), Fr(0), Fr(1)], False), ([Fr(1, 4), Fr(0), Fr(1)], True), ([Fr(-1), Fr(1)], False)]
    for c, want in st:
        if check(schur_inside(c) == want, "Schur-Cohn self-test %s" % c):
            bump("Schur-Cohn self-tests")
    print("M1 closed form vs event simulation"); m1()
    allv = GRID + NEAR + TIES
    print("M2 standard cycle at %d speed vectors" % len(allv)); m2(allv)
    print("M3 exceptional orbits at %d speed vectors" % len(allv)); m3(allv)
    print("M4 return maps / charpolys / expansion"); m4(allv)
    print("M5 landing of random exact orbits"); o = m5(GRID + TIES[:8], 8, 3000); print("    outcomes:", o)
    print("M6 scope family at v = (2,1,1,1)"); m6()
    expected_keys = ["Schur-Cohn self-tests", "M1 resets: closed form == event simulation",
                     "M2 speed vectors with exact standard 4-cycle",
                     "M3 exceptional orbits exact (true map, event sim, zero sets, min period)",
                     "M3 degenerate O_adj (v3 = v4) on the standard cycle", "M3 balanced fixed point == ADLM p.3 formula",
                     "M4 return maps: affine, charpoly = (lam-1)chi, chi expanding (exact Schur-Cohn)",
                     "M5 orbits reaching the standard cycle", "M5 reset steps checked for Lemma 1",
                     "M6 neutral-family points at v=(2,1,1,1) (scope: v2=v3=v4 excluded)"]
    for k in expected_keys:
        check(COUNT.get(k, 0) > 0, "zero objects checked for: " + k)
    print("Objects checked:")
    for k in sorted(COUNT):
        print("  %-82s %d" % (k, COUNT[k]))
    print("speed vectors: grid=%d near-tie=%d tie=%d" % (len(GRID), len(NEAR), len(TIES)))
    print("Failures:", len(FAILS))
    if FAILS:
        print("CHECK_MINIMAL FAIL")
        sys.exit(1)
    print("CHECK_MINIMAL PASS")


if __name__ == "__main__":
    main()
