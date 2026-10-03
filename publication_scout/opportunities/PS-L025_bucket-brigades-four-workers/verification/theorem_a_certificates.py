#!/usr/bin/env python3
"""Certificate script for Theorem A (PS-L025): n = 4 bucket brigade, strict speeds v1 > v2 > v3 > v4 > 0.

Companion to manuscript/THEOREM_A_WRITEUP.md. Every claim the write-up tags "computer-verified (exact)" is
checked here. Nothing is imported from the project's other scripts.

Sections
  C0  The closed-form reset map (min formula) agrees with an event-driven exact simulation of the ODE.
  C1  Face step maps computed SYMBOLICALLY from z_i = min(x_i + r_i s, z_{i+1}) for every zero set Z with |Z| <= 2,
      resolving each min by the branch Lemma 1 (i in Z) or the rigid-phase hypothesis (i not in Z) dictates. For
      i not in Z this simply sets z_i := x_i + r_i s, i.e. it ASSUMES the rigid-phase hypothesis; the "branch
      certificate" for i in Z is a tautology on F_Z. So C1 recomputes the conclusion of Lemma 2 by a second route
      under the same hypothesis (the matrices are not hard-coded); it is NOT an independent test of the branch
      logic. The independent tests are C5(b) (face matrices vs the true min map at regime points: Lemma 3) and
      C5(c) (Lemma 1/2 along true-map orbits). Checks: agreement with the leader formula and the hand-written
      matrices of the write-up, face invariance M_Z(K_Z) in K_{rot Z}, sum preservation.
  C2  Return maps of the four rotation classes (every phase); characteristic polynomials on the direction space.
  C3  Lemma E_4 identities: (1-mu)q(mu); Schur-Cohn quantities D-1, 1+D-T, 1+D+T (hand identities and the
      substitution r3 = 1+g, r2 = r3+b, r1 = r2+a with nonnegative coefficients); r1 r3 - 1; r2 - 1.
  C4  Exceptional orbits: unique fixed point of each return map solved symbolically, compared with the closed forms;
      every gap off the zero set, in every phase, is a ratio of polynomials that become nonzero polynomials with
      nonnegative coefficients after the substitution; hand decompositions of the numerators are also checked.
  C5  Exact rational checks with the TRUE map (Python min formula, Fractions) at >= 200 random strictly decreasing
      speed vectors: the four exceptional orbits are periodic with the right period and zero sets; the face matrices
      agree with the true map at random points of each regime; random orbits obey Lemma 1 and Lemma 2 at every step
      and are classified (observed only).
  C4T Theorem A' (ties v1 > v2 >= v3 >= v4, v2 > v4): the Lemma E_4 quantities and every closed-form orbit gap are
      re-certified on the boundary faces beta = 0 (v2 = v3) and gamma = 0 (v3 = v4) of the (alpha,beta,gamma)
      substitution; expected: everything stays positive except the four O_adj gaps that carry the factor r3 - 1,
      which vanish at gamma = 0 (O_adj degenerates onto the standard cycle).
  C5N Near-tie true-map checks (added 2026-10-03 for referee issue 8): speed vectors whose consecutive ratios
      v_j/v_{j+1} are drawn from {1 + 1e-3, 1 + 1e-6, 2} (at least one near-tie ratio) plus vectors with all
      ratios 1 + k*1e-6; same tests (a), (b), (c) as C5 (orbit classification not attempted: near ties are slow).
  C5T Exact true-map checks at tie speed vectors for Theorem A' (same tests as C5, with O_adj expected only when
      v3 > v4).
  C6  Example v = (4,3,2,1) and the tie-speed scope remark (F05, v = (2,1,1,1)).
Prints counts and PASS at the end; exits nonzero on any failure.
Usage: python3 theorem_a_certificates.py [n_speed_vectors (default 240)]
"""
import sys
import random
from fractions import Fraction as Fr
from itertools import product

try:
    import sympy as sp
except ImportError:  # fail loudly
    sys.stderr.write("FATAL: sympy is required (pip install sympy). No certificate was checked.\n")
    sys.exit(2)

N4 = 4
FAILS = []
COUNT = {}
QUIET = [False]  # set only while running planted negative controls (C7)


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        if not QUIET[0]:
            print("  FAIL:", msg)


def bump(key, k=1):
    COUNT[key] = COUNT.get(key, 0) + k


r1, r2, r3 = sp.symbols('r1 r2 r3', positive=True)
R = {1: r1, 2: r2, 3: r3, 4: sp.Integer(1)}
lam, mu = sp.symbols('lam mu')
al, be, ga = sp.symbols('alpha beta gamma', positive=True)
SUB = {r3: 1 + ga, r2: 1 + ga + be, r1: 1 + ga + be + al}


def rot(Z):
    return frozenset((k % N4) + 1 for k in Z)


def nonneg_certificate(expr, label):
    """expr (polynomial or rational in r) is > 0 for r1 > r2 > r3 > 1: after SUB its numerator and denominator are
    nonzero polynomials in alpha, beta, gamma with only nonnegative coefficients (or both nonpositive)."""
    num, den = sp.fraction(sp.together(sp.expand(expr)))
    ok = True
    signs = []
    for part in (num, den):
        P = sp.Poly(sp.expand(part.subs(SUB)), al, be, ga)
        cs = P.coeffs()
        if P.is_zero or not cs:
            ok = False
            continue
        if all(c >= 0 for c in cs):
            signs.append(1)
        elif all(c <= 0 for c in cs):
            signs.append(-1)
        else:
            ok = False
    ok = ok and len(signs) == 2 and signs[0] == signs[1]
    check(ok, "nonnegative-coefficient certificate failed: " + label)
    bump("positivity certificates (alpha,beta,gamma substitution)")
    return ok


# ---------------------------------------------------------------------------------------------------------------
# Exact true map and event simulator (Fractions)
# ---------------------------------------------------------------------------------------------------------------
def true_map(x, v):
    """Reset map from its definition: z_n = 1, z_i = min(x_i + (v_i/v_n)(1 - x_n), z_{i+1}); x' = (0, z_1..z_{n-1}).
    x = (x_1 = 0, x_2, ..., x_n)."""
    n = len(x)
    s = 1 - x[-1]
    z = [None] * n
    z[n - 1] = Fr(1)
    for i in range(n - 2, -1, -1):
        z[i] = min(x[i] + v[i] / v[n - 1] * s, z[i + 1])
    return [Fr(0)] + z[:n - 1]


def event_map(x, v):
    """Event-driven exact simulation of the blocking dynamics (ADLM Sec. 1.2): a worker moves at its own speed
    when strictly behind its successor, otherwise at min(own speed, successor's current speed)."""
    n = len(x)
    pos = list(x)
    for _ in range(10 * n + 10):
        vel = [None] * n
        vel[n - 1] = v[n - 1]
        for i in range(n - 2, -1, -1):
            vel[i] = v[i] if pos[i] < pos[i + 1] else min(v[i], vel[i + 1])
        t_end = (1 - pos[n - 1]) / vel[n - 1]
        t = t_end
        for i in range(n - 1):
            if pos[i] < pos[i + 1] and vel[i] > vel[i + 1]:
                t = min(t, (pos[i + 1] - pos[i]) / (vel[i] - vel[i + 1]))
        pos = [pos[i] + vel[i] * t for i in range(n)]
        if any(pos[i] > pos[i + 1] for i in range(n - 1)):
            raise AssertionError("overtaking")
        if t == t_end:
            return [Fr(0)] + pos[:n - 1]
    raise AssertionError("too many events")


def gaps(x):
    return [x[k + 1] - x[k] for k in range(len(x) - 1)] + [1 - x[-1]]


def zset(x):
    return frozenset(k + 1 for k, d in enumerate(gaps(x)) if d == 0)


def d_to_x(d):
    x = [Fr(0)]
    for k in range(len(d) - 1):
        x.append(x[-1] + d[k])
    return x


def rand_speeds(rng):
    """Random strictly decreasing rational speeds with v4 = 1 (various scales, including near ties)."""
    den = rng.choice([3, 7, 10, 97, 1000, 10 ** 6])
    top = rng.choice([2, 3, 5, 50])
    while True:
        qs = sorted(rng.sample(range(den + 1, top * den + 2), 3), reverse=True)
        if len(set(qs)) == 3:
            return [Fr(q, den) for q in qs] + [Fr(1)]


def rand_state(rng, den):
    xs = sorted(Fr(rng.randint(0, den), den) for _ in range(3))
    return [Fr(0)] + xs


# ---------------------------------------------------------------------------------------------------------------
print("C0  closed-form reset map vs event-driven simulation")
rng = random.Random(20261003)
c0 = 0
for t in range(3000):
    n = rng.choice([2, 3, 4, 5])
    den = rng.choice([5, 12, 97])
    if rng.random() < 0.7:  # strictly decreasing speeds (the theorem's setting)
        qs = sorted(rng.sample(range(den + 1, 6 * den), n - 1), reverse=True)
        v = [Fr(q, den) for q in qs] + [Fr(1)]
    else:  # arbitrary positive speeds (the derivation does not need the order)
        v = [Fr(rng.randint(1, 5 * den), den) for _ in range(n)]
    x = [Fr(0)] + sorted(Fr(rng.randint(0, den), den) for _ in range(n - 1))
    if rng.random() < 0.3 and n >= 3:  # forced coincidences
        i = rng.randrange(1, n - 1)
        x[i] = x[i + 1]
    check(true_map(x, v) == event_map(x, v), "C0 mismatch v=%s x=%s" % (v, x))
    c0 += 1
bump("C0 resets compared (min formula vs event simulation)", c0)
print("    resets compared:", c0)

# ---------------------------------------------------------------------------------------------------------------
print("C1  face step maps derived symbolically from the reset-map definition")
dsym = sp.symbols('d1:5')


def symbolic_step(Z):
    """Return (matrix M with d' = M d on F_Z, branch certificates OK?).
    Definition used: x_1 = 0, x_{k+1} = d_1 + ... + d_k, s = 1 - x_4 = d_4 on the simplex, z_4 = x_4 + r_4 s (= 1),
    z_i = min(x_i + r_i s, z_{i+1}). Branches: for i in Z (d_i = 0) the min is z_{i+1} -- certified below by the
    identity (x_i + r_i s) - (x_{i+1} + r_{i+1} s) = (r_i - r_{i+1}) s >= 0 together with z_{i+1} <= x_{i+1} + r_{i+1} s;
    for i not in Z the min is x_i + r_i s -- this is the rigid-phase hypothesis Z(F x) = rot Z (Lemma 2)."""
    d = [sp.Integer(0) if (k + 1) in Z else dsym[k] for k in range(N4)]
    x = [sp.Integer(0)]
    for k in range(N4 - 1):
        x.append(x[-1] + d[k])
    s = d[N4 - 1]
    cand = [x[i] + R[i + 1] * s for i in range(N4)]  # x_i + r_i s, 0-based i
    z = [None] * N4
    z[N4 - 1] = cand[N4 - 1]
    ok = True
    for i in range(N4 - 2, -1, -1):
        if (i + 1) in Z:
            # certificate that cand[i] >= cand[i+1] >= z[i+1]: difference must be (r_i - r_{i+1}) s
            diff = sp.expand(cand[i] - cand[i + 1])
            ok = ok and sp.expand(diff - (R[i + 1] - R[i + 2]) * s) == 0
            z[i] = z[i + 1]
        else:
            z[i] = cand[i]
    zz = [sp.Integer(0)] + z
    dprime = [sp.expand(zz[k + 1] - zz[k]) for k in range(N4)]
    free = [k for k in range(1, N4 + 1) if k not in Z]
    M = sp.Matrix([[sp.diff(dprime[i], dsym[f - 1]) for f in free] for i in range(N4)])
    # linear (no constant term)
    const = [sp.expand(dp.subs({ds: 0 for ds in dsym})) for dp in dprime]
    ok = ok and all(c == 0 for c in const)
    return M, free, ok


def leader_step(Z):
    """Leader formula of Lemma 2: d'_1 = r_{L(1)} d_4, d'_k = d_{k-1} + (r_{L(k)} - r_{L(k-1)}) d_4."""
    def L(i):
        j = i
        while j < N4 and j in Z:
            j += 1
        return j
    full = sp.zeros(N4, N4)
    full[0, N4 - 1] = R[L(1)]
    for k in range(2, N4 + 1):
        full[k - 1, k - 2] += 1
        full[k - 1, N4 - 1] += R[L(k)] - R[L(k - 1)]
    free = [k for k in range(1, N4 + 1) if k not in Z]
    return full.extract(list(range(N4)), [f - 1 for f in free])


# hand-written step maps of the write-up (Section 4), restricted to F_Z, as functions of the full gap vector
def hand(Z, d):
    d1, d2, d3, d4 = d
    table = {
        frozenset(): (r1 * d4, d1 + (r2 - r1) * d4, d2 + (r3 - r2) * d4, d3 + (1 - r3) * d4),
        frozenset({1}): (r2 * d4, 0, d2 + (r3 - r2) * d4, d3 + (1 - r3) * d4),
        frozenset({2}): (r1 * d4, d1 + (r3 - r1) * d4, 0, d3 + (1 - r3) * d4),
        frozenset({3}): (r1 * d4, d1 + (r2 - r1) * d4, d2 + (1 - r2) * d4, 0),
        frozenset({4}): (0, d1, d2, d3),
        frozenset({1, 2}): (r3 * d4, 0, 0, d3 + (1 - r3) * d4),
        frozenset({2, 3}): (r1 * d4, d1 + (1 - r1) * d4, 0, 0),
        frozenset({3, 4}): (0, d1, d2, 0),
        frozenset({4, 1}): (0, 0, d2, d3),
        frozenset({1, 3}): (r2 * d4, 0, d2 + (1 - r2) * d4, 0),
        frozenset({2, 4}): (0, d1, 0, d3),
    }
    return table[Z]


ALLZ = [frozenset(c) for c in [(), (1,), (2,), (3,), (4,), (1, 2), (2, 3), (3, 4), (4, 1), (1, 3), (2, 4)]]
STEP = {}
for Z in ALLZ:
    M, free, ok = symbolic_step(Z)
    check(ok, "C1 branch certificate / linearity failed for Z=%s" % sorted(Z))
    check(sp.simplify(M - leader_step(Z)) == sp.zeros(*M.shape), "C1 symbolic != leader formula Z=%s" % sorted(Z))
    dface = [sp.Integer(0) if (k + 1) in Z else dsym[k] for k in range(N4)]
    hv = sp.Matrix([sp.expand(t) for t in hand(Z, dface)])
    check(sp.expand(M * sp.Matrix([dsym[f - 1] for f in free]) - hv) == sp.zeros(N4, 1),
          "C1 symbolic != hand matrix Z=%s" % sorted(Z))
    # face invariance: rows of rot(Z) vanish identically on F_Z
    for k in rot(Z):
        check(all(sp.expand(e) == 0 for e in M.row(k - 1)), "C1 face invariance Z=%s row %d" % (sorted(Z), k))
    # sum preservation: column sums equal 1
    for j in range(M.shape[1]):
        check(sp.expand(sum(M.col(j)) - 1) == 0, "C1 sum preservation Z=%s col %d" % (sorted(Z), j))
    STEP[Z] = (M, free)
    bump("C1 face step maps derived and checked")
print("    step maps derived:", len(STEP))


def restricted(Z):
    """Square matrix of M_Z as a map from coordinates (d_f, f free in Z) to (d_g, g free in rot Z)."""
    M, free = STEP[Z]
    freeN = [k for k in range(1, N4 + 1) if k not in rot(Z)]
    return M.extract([g - 1 for g in freeN], list(range(len(free))))


# ---------------------------------------------------------------------------------------------------------------
print("C2  return maps and characteristic polynomials on the direction space")
T_ = 2 * r1 * r3 + r2 ** 2 - r2 * r3 ** 2
D_ = r1 ** 2 * r2
EXPECTED = {
    'empty': lam ** 3 + r3 * lam ** 2 + r2 * lam + r1,
    'one': lam ** 2 - T_ * lam + D_,
    'adjacent': lam - r1 * r3,
    'opposite': lam + r2,
}
CLASSREP = {'empty': frozenset(), 'one': frozenset({4}), 'adjacent': frozenset({1, 2}),
            'opposite': frozenset({1, 3})}
RET = {}
for name, Z0 in CLASSREP.items():
    phases = [Z0]
    while rot(phases[-1]) != Z0:
        phases.append(rot(phases[-1]))
    for start in range(len(phases)):
        seq = phases[start:] + phases[:start]
        Q = sp.eye(N4 - len(Z0))
        for Z in seq:
            Q = restricted(Z) * Q
        Q = Q.applyfunc(sp.expand)
        cp = sp.expand(Q.charpoly(lam).as_expr())
        quo, rem = sp.div(cp, lam - 1, lam)
        check(sp.expand(rem) == 0, "C2 eigenvalue 1 (sum direction) missing %s" % name)
        check(sp.expand(quo - EXPECTED[name]) == 0, "C2 charpoly mismatch %s phase %s: %s" % (name, sorted(seq[0]), quo))
        # column sums 1 (sum preserved by the return map)
        for j in range(Q.shape[1]):
            check(sp.expand(sum(Q.col(j)) - 1) == 0, "C2 return map sum %s" % name)
        RET[(name, seq[0])] = (Q, seq)
        bump("C2 return maps (class x phase) with verified charpoly")
    print("    %-9s period %d  chi_V(lam) = %s" % (name, len(phases), sp.factor(EXPECTED[name])))

# ---------------------------------------------------------------------------------------------------------------
print("C3  Lemma E_4 identities")
q = 1 + r3 * mu + r2 * mu ** 2 + r1 * mu ** 3
check(sp.expand(mu ** 3 * EXPECTED['empty'].subs(lam, 1 / mu) - q) == 0, "C3 reversal")
check(sp.expand((1 - mu) * q - (1 + (r3 - 1) * mu + (r2 - r3) * mu ** 2 + (r1 - r2) * mu ** 3 - r1 * mu ** 4)) == 0,
      "C3 (1-mu)q identity")
bump("C3 identities", 2)
for c in [r3 - 1, r2 - r3, r1 - r2]:
    nonneg_certificate(c, "(1-mu)q coefficient %s" % c)
check(sp.expand((1 + D_ - T_) - ((r2 - 1) * (2 * r1 * r3 - r2 - 1) + r2 * (r1 - r3) ** 2)) == 0, "C3 id 1+D-T")
check(sp.expand((1 + D_ + T_) - (1 + 2 * r1 * r3 + r2 ** 2 + r2 * (r1 ** 2 - r3 ** 2))) == 0, "C3 id 1+D+T")
check(sp.expand((2 * r1 * r3 - r2 - 1) - ((r1 - r2) * r3 + r2 * (r3 - 1) + (r1 * r3 - 1))) == 0, "C3 id 2r1r3-r2-1")
bump("C3 identities", 3)
for e, lab in [(D_ - 1, "D-1"), (1 + D_ - T_, "1+D-T"), (1 + D_ + T_, "1+D+T"), (r1 * r3 - 1, "r1 r3 - 1"),
               (r2 - 1, "r2 - 1"), (2 * r1 * r3 - r2 - 1, "2 r1 r3 - r2 - 1")]:
    nonneg_certificate(e, lab)

# ---------------------------------------------------------------------------------------------------------------
print("C4  exceptional orbits: fixed points of the return maps, closed forms, admissibility polynomials")
DEL = 1 + D_ - T_
NG = r1 * r2 - r1 * r3 - r2 + r3 ** 2 - r3 + 1
NB = r1 ** 2 * r3 - r1 ** 2 + r1 * r2 - r1 * r3 ** 2 - r2 ** 2 + r2 * r3 ** 2 - r2 * r3 + r2
NC = r1 ** 2 - r1 * r3 - r1 + r2 * r3 - r2 + 1
NE = r1 * r2 * r3 - 2 * r1 * r3 + r1 - r2 ** 2 * r3 + r2 ** 2 + r2 * r3 ** 2 - r2 * r3 - r2 + r3
NF = r1 ** 2 + r1 * r2 ** 2 - r1 * r2 * r3 - r1 * r2 - r1 - r2 ** 2 + r2 * r3 ** 2 + r2 - r3 ** 2 + r3
NH = (r2 - 1) * (r1 - r2 + r3 - 1)
S_ = r1 + r2 + r3 + 1
aA = r1 * (r3 - 1) / (r1 * r3 - 1)
bO = r2 / (1 + r2)
# closed-form phase gap vectors (write-up Section 7), phase order = rotation order starting at the representative
CLOSED = {
    'empty': [(r1 / S_, r2 / S_, r3 / S_, 1 / S_)],
    'one': [(r1 * NG / DEL, NB / DEL, NC / DEL, 0), (0, r1 * NG / DEL, NB / DEL, NC / DEL),
            (r2 * NC / DEL, 0, NE / DEL, NH / DEL), (r1 * NH / DEL, NF / DEL, 0, NG / DEL)],
    'adjacent': [(0, 0, aA, 1 - aA), (r3 * (r1 - 1) / (r1 * r3 - 1), 0, 0, (r3 - 1) / (r1 * r3 - 1)),
                 (aA, 1 - aA, 0, 0), (0, aA, 1 - aA, 0)],
    'opposite': [(0, bO, 0, 1 - bO), (bO, 0, 1 - bO, 0)],
}
# hand decompositions of the numerators into manifestly positive terms (write-up Section 7)
HANDPOS = [
    (DEL, (r2 - 1) * (2 * r1 * r3 - r2 - 1) + r2 * (r1 - r3) ** 2, "Delta"),
    (NG, (r1 - 1) * (r2 - r3) + (r3 - 1) ** 2, "N_G"),
    (NC, (r1 - r3) * (r1 - 1) + (r2 - 1) * (r3 - 1), "N_C"),
    (NB, (r3 - 1) * (r1 - r3) ** 2 + (r3 - 1) ** 2 * (r1 + r2 - r3) + (r1 - r2) * (r2 - 1) + (r2 - r3) * (r3 - 1), "N_B"),
    (NE, r3 * (r1 - r2) * (r2 - r3) + (r1 - r2) * (r3 - 1) ** 2 + (r2 - r3) * (r2 - 1) + (r2 - r3) * (r3 - 1) ** 2
     + r3 * (r3 - 1) ** 2, "N_E"),
    (NF, (r1 - r3) ** 2 + (r1 - r2) * (r2 - r3) * (r2 - 1) + (r1 - r2) * (r3 - 1) + (r2 - r3) * (r2 - 1) ** 2
     + (r2 - r3) * (r3 ** 2 - 1) + r3 * (r3 - 1) ** 2, "N_F"),
    (NH, (r2 - 1) * (r1 - r2 + r3 - 1), "N_H"),
]
for lhs, rhs, lab in HANDPOS:
    check(sp.expand(lhs - rhs) == 0, "C4 hand decomposition " + lab)
    bump("C4 hand positivity decompositions verified")
    nonneg_certificate(lhs, lab)
check(sp.expand(r1 * NG + NB + NC - DEL) == 0, "C4 one-zero gaps sum to 1")
bump("C4 identities")

for name, Z0 in CLASSREP.items():
    Q, seq = RET[(name, Z0)]
    m = Q.shape[0]
    u = sp.symbols('u0:%d' % m)
    eqs = [sp.expand(e) for e in (Q * sp.Matrix(u) - sp.Matrix(u))[:-1]] + [sum(u) - 1]
    sol = sp.solve(eqs, u, dict=True)
    check(len(sol) == 1, "C4 fixed point not unique %s" % name)
    sol = sol[0]
    free = [k for k in range(1, N4 + 1) if k not in Z0]
    dvec = [sp.Integer(0)] * N4
    for j, f in enumerate(free):
        dvec[f - 1] = sp.factor(sol[u[j]])
    for t, Z in enumerate(seq):
        # compare with the closed form
        check(all(sp.simplify(dvec[k] - CLOSED[name][t][k]) == 0 for k in range(N4)),
              "C4 closed form mismatch %s phase %d" % (name, t))
        # zero exactly on Z, positive off Z (certificate)
        for k in range(N4):
            if (k + 1) in Z:
                check(sp.simplify(dvec[k]) == 0, "C4 nonzero gap on zero set %s phase %d" % (name, t))
            else:
                nonneg_certificate(dvec[k], "%s phase %d gap %d" % (name, t, k + 1))
                bump("C4 orbit gaps proved positive")
        # advance with the symbolic step map
        M, fr = STEP[Z]
        dvec = list((M * sp.Matrix([dvec[f - 1] for f in fr])).applyfunc(sp.factor))
    check(all(sp.simplify(dvec[k] - CLOSED[name][0][k]) == 0 for k in range(N4)), "C4 orbit does not close %s" % name)
    bump("C4 exceptional orbits (symbolic)")
    print("    %-9s fixed point of the return map matches the closed form; all off-Z gaps certified > 0" % name)

# ---------------------------------------------------------------------------------------------------------------
print("C4T Theorem A' tie faces: certificates restricted to beta = 0 (v2 = v3) and gamma = 0 (v3 = v4)")


def tie_status(expr, zero_var):
    """After SUB and zero_var = 0: return 'pos' if numerator and denominator are nonzero polynomials in the remaining
    variables with same-sign coefficients (so expr > 0 when alpha > 0 and the other variable > 0), 'zero' if the
    numerator vanishes identically (denominator still nonzero, same-sign), else 'bad'."""
    num, den = sp.fraction(sp.together(sp.expand(expr)))
    out = []
    for part in (num, den):
        P = sp.Poly(sp.expand(part.subs(SUB).subs(zero_var, 0)), al, be, ga)
        if P.is_zero:
            out.append(0)
            continue
        cs = P.coeffs()
        out.append(1 if all(c >= 0 for c in cs) else (-1 if all(c <= 0 for c in cs) else None))
    if out[1] in (0, None) or out[0] is None:
        return 'bad'
    if out[0] == 0:
        return 'zero'
    return 'pos' if out[0] == out[1] else 'bad'


# Lemma E_4 quantities that must stay strictly positive on both tie faces
for e, lab in [(r1 - r2, "r1 - r2"), (D_ - 1, "D-1"), (1 + D_ - T_, "1+D-T"), (1 + D_ + T_, "1+D+T"),
               (r1 * r3 - 1, "r1 r3 - 1"), (r2 - 1, "r2 - 1"), (2 * r1 * r3 - r2 - 1, "2 r1 r3 - r2 - 1"),
               (r1 - r3, "r1 - r3"), (r1 - 1, "r1 - 1")]:
    for zv, zl in [(be, "beta=0"), (ga, "gamma=0")]:
        check(tie_status(e, zv) == 'pos', "C4T Lemma E quantity %s not positive at %s" % (lab, zl))
        bump("C4T tie-face certificates (positive)")
# coefficients of (1-mu)q may vanish on a tie face but must stay >= 0 (already certified in C3); r1 - r2 stays > 0
# every closed-form gap off Z: positive on both faces, except the O_adj gaps carrying r3 - 1, which vanish at gamma = 0
vanish = []
for name in CLOSED:
    for t, ph in enumerate(CLOSED[name]):
        Zt = CLASSREP[name]
        for _ in range(t):
            Zt = rot(Zt)
        for k in range(N4):
            if (k + 1) in Zt:
                continue
            for zv, zl in [(be, "beta=0"), (ga, "gamma=0")]:
                st = tie_status(ph[k], zv)
                check(st in ('pos', 'zero'), "C4T gap %s phase %d gap %d bad at %s" % (name, t, k + 1, zl))
                if st == 'zero':
                    vanish.append((name, t, k + 1, zl))
                else:
                    bump("C4T tie-face certificates (positive)")
expected_vanish = [('adjacent', 0, 3, 'gamma=0'), ('adjacent', 1, 4, 'gamma=0'), ('adjacent', 2, 1, 'gamma=0'),
                   ('adjacent', 3, 2, 'gamma=0')]
check(sorted(vanish) == sorted(expected_vanish), "C4T unexpected vanishing pattern: %s" % vanish)
bump("C4T gaps vanishing exactly as predicted (O_adj at v3 = v4)", len(vanish))
# at r3 = 1 every O_adj phase collapses to a unit gap vector (a standard-cycle state)
for t, ph in enumerate(CLOSED['adjacent']):
    vals = [sp.simplify(sp.sympify(c).subs(r3, 1)) for c in ph]
    check(sorted(vals) == [0, 0, 0, 1], "C4T O_adj phase %d at r3 = 1 is not a unit vector: %s" % (t, vals))
print("    O_adj gaps vanishing at v3 = v4:", len(vanish), "(predicted 4); all other tie-face certificates positive")

# ---------------------------------------------------------------------------------------------------------------
NV = int(sys.argv[1]) if len(sys.argv) > 1 else 240
print("C5  exact rational true-map checks at %d random strictly decreasing speed vectors" % NV)
rng = random.Random(4321)
def to_fr(e):
    e = sp.nsimplify(e) if not isinstance(e, sp.Rational) else e
    e = sp.Rational(e)
    return Fr(int(e.p), int(e.q))


def numeric_mats(v):
    """Fraction matrices of all step maps at speed vector v (substituted once into the symbolic matrices)."""
    sub = {r1: sp.Rational(v[0].numerator, v[0].denominator), r2: sp.Rational(v[1].numerator, v[1].denominator),
           r3: sp.Rational(v[2].numerator, v[2].denominator)}
    out = {}
    for Z in ALLZ:
        M, fr = STEP[Z]
        out[Z] = ([[to_fr(M[i, j].subs(sub)) for j in range(M.shape[1])] for i in range(N4)], fr)
    return out


def step_numeric(mats, Z, d):
    Mn, fr = mats[Z]
    return [sum(Mn[i][j] * d[fr[j] - 1] for j in range(len(fr))) for i in range(N4)]


def closed_numeric(name, v):
    sub = {r1: sp.Rational(v[0].numerator, v[0].denominator), r2: sp.Rational(v[1].numerator, v[1].denominator),
           r3: sp.Rational(v[2].numerator, v[2].denominator)}
    return [[to_fr(sp.sympify(c).subs(sub)) for c in ph] for ph in CLOSED[name]]


outcomes = {'STD': 0, 'EXC': 0, 'UNDECIDED': 0}
maxsteps_std = 0
lemma_steps = 0
regime_points = 0
for iv in range(NV):
    v = rand_speeds(rng)
    mats = numeric_mats(v)
    # (a) the four exceptional orbits under the TRUE map
    cands = {}
    for name, Z0 in CLASSREP.items():
        ph = closed_numeric(name, v)
        p = len(ph)
        x = d_to_x(ph[0])
        y = x
        Zt = Z0
        good = True
        for t in range(p):
            good &= (zset(y) == Zt) and all(g >= 0 for g in gaps(y))
            good &= (gaps(y) == ph[t])
            y = true_map(y, v)
            Zt = rot(Zt)
        good &= (y == x)
        # exact minimal period p
        y = x
        for t in range(1, p):
            y = true_map(y, v)
            good &= (y != x)
        check(good, "C5 exceptional orbit %s fails under the true map at v=%s" % (name, v))
        bump("C5 exceptional orbits checked with the true map")
    cands = {}
    for name, Z0 in CLASSREP.items():
        for t, ph in enumerate(closed_numeric(name, v)):
            cands[zset(d_to_x(ph))] = d_to_x(ph)
    # (b) face matrices vs true map at random regime points
    for Z in ALLZ:
        fr = [k for k in range(1, N4 + 1) if k not in Z]
        for _ in range(3):
            w = [Fr(rng.randint(1, 50)) for _ in fr]
            tot = sum(w)
            d = [Fr(0)] * N4
            for j, f in enumerate(fr):
                d[f - 1] = w[j] / tot
            dn = step_numeric(mats, Z, d)
            inreg = all(dn[k - 1] > 0 for k in range(1, N4 + 1) if k not in rot(Z))
            if inreg:
                check(gaps(true_map(d_to_x(d), v)) == dn, "C5 regime point mismatch Z=%s v=%s" % (sorted(Z), v))
                regime_points += 1
    # (c) random orbits: Lemma 1 and Lemma 2 at every step; classification (observed only)
    for _ in range(4):
        x = rand_state(rng, rng.choice([7, 60, 997]))
        status = 'UNDECIDED'
        for step in range(400):
            Z = zset(x)
            if len(Z) == 3:
                status = 'STD'
                maxsteps_std = max(maxsteps_std, step)
                # standard cycle: period 4 through the unit gap vectors
                y = x
                for _k in range(4):
                    y = true_map(y, v)
                    check(len(zset(y)) == 3, "C5 standard cycle left")
                check(y == x, "C5 standard cycle not 4-periodic")
                break
            if Z in cands and cands[Z] == x:
                status = 'EXC'
                break
            y = true_map(x, v)
            Zy = zset(y)
            check(Zy >= rot(Z), "C5 Lemma 1 violated v=%s x=%s" % (v, x))
            if len(Zy) == len(Z):
                check(gaps(y) == step_numeric(mats, Z, gaps(x)), "C5 Lemma 2 violated v=%s x=%s" % (v, x))
            lemma_steps += 1
            x = y
            if max(c.denominator for c in x) > 10 ** 400:
                break
        outcomes[status] += 1
bump("C5 speed vectors", NV)
bump("C5 regime points (face matrix == true map)", regime_points)
bump("C5 orbit steps checked for Lemma 1/Lemma 2", lemma_steps)
print("    speed vectors:", NV, " regime points:", regime_points, " Lemma 1/2 steps:", lemma_steps)
print("    random orbits (observed, cap 400 resets):", outcomes, " max resets to standard cycle:", maxsteps_std)



def true_map_block(vlist, label, classes_expected, n_starts, max_steps, classify):
    """Tests (a), (b), (c) of C5 at the given speed vectors (v4 = 1). classes_expected(v) -> the class names whose
    closed-form orbit must exist (others must degenerate onto the standard cycle)."""
    rngb = random.Random(97531)
    nreg = nsteps = norb = 0
    outc = {'STD': 0, 'EXC': 0, 'UNDECIDED': 0}
    for v in vlist:
        mats = numeric_mats(v)
        exp_cls = classes_expected(v)
        cands = {}
        for name, Z0 in CLASSREP.items():
            ph = closed_numeric(name, v)
            if name not in exp_cls:
                check(all(len(zset(d_to_x(q))) == 3 for q in ph), "%s degenerate %s not on standard cycle v=%s"
                      % (label, name, v))
                continue
            p = len(ph)
            x = d_to_x(ph[0])
            y, Zt, good = x, Z0, True
            for t in range(p):
                good &= (zset(y) == Zt) and (gaps(y) == ph[t])
                y = true_map(y, v)
                Zt = rot(Zt)
            good &= (y == x)
            y = x
            for t in range(1, p):
                y = true_map(y, v)
                good &= (y != x)
            check(good, "%s exceptional orbit %s fails under the true map at v=%s" % (label, name, v))
            norb += 1
            for q in ph:
                cands[zset(d_to_x(q))] = d_to_x(q)
        for Z in ALLZ:
            fr = [k for k in range(1, N4 + 1) if k not in Z]
            for _ in range(3):
                w = [Fr(rngb.randint(1, 50)) for _ in fr]
                tot = sum(w)
                d = [Fr(0)] * N4
                for j, f in enumerate(fr):
                    d[f - 1] = w[j] / tot
                dn = step_numeric(mats, Z, d)
                if all(dn[k - 1] > 0 for k in range(1, N4 + 1) if k not in rot(Z)):
                    check(gaps(true_map(d_to_x(d), v)) == dn, "%s regime mismatch Z=%s v=%s" % (label, sorted(Z), v))
                    nreg += 1
        for _ in range(n_starts):
            x = rand_state(rngb, rngb.choice([7, 60, 997]))
            status = 'UNDECIDED'
            for step in range(max_steps):
                Z = zset(x)
                if len(Z) == 3:
                    status = 'STD'
                    break
                if Z in cands and cands[Z] == x:
                    status = 'EXC'
                    break
                y = true_map(x, v)
                Zy = zset(y)
                check(Zy >= rot(Z), "%s Lemma 1 violated v=%s x=%s" % (label, v, x))
                if len(Zy) == len(Z):
                    check(gaps(y) == step_numeric(mats, Z, gaps(x)), "%s Lemma 2 violated v=%s x=%s" % (label, v, x))
                nsteps += 1
                x = y
                if max(c.denominator for c in x) > 10 ** 400:
                    break
            outc[status] += 1
    bump("%s speed vectors" % label, len(vlist))
    bump("%s exceptional orbits checked with the true map" % label, norb)
    bump("%s regime points (face matrix == true map)" % label, nreg)
    bump("%s orbit steps checked for Lemma 1/Lemma 2" % label, nsteps)
    print("    speed vectors:", len(vlist), " exceptional orbits:", norb, " regime points:", nreg,
          " Lemma 1/2 steps:", nsteps)
    if classify:
        print("    random orbits (observed, cap %d resets):" % max_steps, outc)


def from_ratios(rho):
    """v4 = 1, v3 = rho3, v2 = rho2 rho3, v1 = rho1 rho2 rho3 (rho = (rho1, rho2, rho3) consecutive ratios)."""
    v3 = rho[2]
    v2 = rho[1] * v3
    return [rho[0] * v2, v2, v3, Fr(1)]


print("C5N near-tie true-map checks (consecutive speed ratios 1 + 1e-3, 1 + 1e-6)")
RHO = [Fr(1001, 1000), Fr(1000001, 1000000), Fr(2)]
near = [from_ratios(c) for c in product(RHO, repeat=3) if c != (Fr(2),) * 3]
rngn5 = random.Random(8642)
for _ in range(14):
    near.append(from_ratios([1 + Fr(rngn5.randint(1, 9), 10 ** 6) for _ in range(3)]))
true_map_block(near, "C5N", lambda v: set(CLASSREP), 2, 60, False)

print("C5T tie speed vectors for Theorem A' (v1 > v2 >= v3 >= v4, v2 > v4)")
ties = [[Fr(3), Fr(2), Fr(2), Fr(1)], [Fr(5), Fr(3, 2), Fr(3, 2), Fr(1)], [Fr(4), Fr(3), Fr(3), Fr(1)],
        [Fr(3), Fr(2), Fr(1), Fr(1)], [Fr(5), Fr(3), Fr(1), Fr(1)], [Fr(7, 2), Fr(3, 2), Fr(1), Fr(1)],
        [Fr(3), Fr(3, 2), Fr(1), Fr(1)], [Fr(1001, 1000), Fr(1000001, 1000000), Fr(1000001, 1000000), Fr(1)],
        [Fr(1001, 1000), Fr(1000001, 1000000), Fr(1), Fr(1)]]
rngt = random.Random(1357)
for _ in range(12):
    den = rngt.choice([7, 97, 1000])
    a, b = sorted(rngt.sample(range(den + 1, 5 * den), 2), reverse=True)
    ties.append([Fr(a, den), Fr(b, den), Fr(b, den), Fr(1)] if rngt.random() < 0.5
                else [Fr(a, den), Fr(b, den), Fr(1), Fr(1)])
true_map_block(ties, "C5T", lambda v: set(CLASSREP) - ({'adjacent'} if v[2] == v[3] else set()), 20, 400, True)

# ---------------------------------------------------------------------------------------------------------------
print("C6  example v = (4,3,2,1) and tie-speed scope check")
v = [Fr(4), Fr(3), Fr(2), Fr(1)]
claimed = {
    'empty': [(Fr(2, 5), Fr(7, 10), Fr(9, 10))],
    'opposite': [(0, Fr(3, 4), Fr(3, 4)), (Fr(3, 4), Fr(3, 4), 1)],
    'adjacent': [(0, 0, Fr(4, 7)), (Fr(6, 7), Fr(6, 7), Fr(6, 7)), (Fr(4, 7), 1, 1), (0, Fr(4, 7), 1)],
    'one': [(Fr(4, 9), Fr(7, 9), 1), (0, Fr(4, 9), Fr(7, 9)), (Fr(2, 3), Fr(2, 3), Fr(8, 9)), (Fr(4, 9), Fr(8, 9), Fr(8, 9))],
}
for name in CLASSREP:
    orb = [tuple(d_to_x(ph)[1:]) for ph in closed_numeric(name, v)]
    check(orb == [tuple(Fr(c) for c in s) for s in claimed[name]], "C6 example orbit %s: %s" % (name, orb))
    x = [Fr(0)] + list(orb[0])
    y = x
    for t in range(len(orb)):
        check(tuple(y[1:]) == orb[t], "C6 true-map order %s" % name)
        y = true_map(y, v)
    check(y == x, "C6 closure %s" % name)
    bump("C6 example orbits")
# tie speeds v = (2,1,1,1): (0,a,a) -> (1-a,1-a,1) -> (0,1-a,1-a) -> (a,a,1) is 4-periodic for every a (F05)
v = [Fr(2), Fr(1), Fr(1), Fr(1)]
for k in range(1, 40):
    a = Fr(k, 40)
    x = [Fr(0), Fr(0), a, a]
    orb = [x]
    for _ in range(4):
        orb.append(true_map(orb[-1], v))
    check(orb[4] == x and orb[1] == [0, 1 - a, 1 - a, 1] and orb[2] == [0, 0, 1 - a, 1 - a] and orb[3] == [0, a, a, 1],
          "C6 tie family a=%s" % a)
    bump("C6 tie-family points (scope remark)")
check(sp.expand(EXPECTED['opposite'].subs({r2: 1})) == lam + 1, "C6 opposite multiplier -1 at r2 = 1")

# ---------------------------------------------------------------------------------------------------------------
print("C7  negative controls (each checker must reject a planted error)")
nfails_before = len(FAILS)


def rejects(fn):
    """Run a checker on planted wrong input; it must record a failure (which is then removed)."""
    k = len(FAILS)
    saved = dict(COUNT)
    QUIET[0] = True
    fn()
    QUIET[0] = False
    COUNT.clear()
    COUNT.update(saved)
    caught = len(FAILS) > k
    del FAILS[k:]
    return caught


# (i) a mixed-sign polynomial must fail the positivity certificate
check(rejects(lambda: nonneg_certificate(r1 - 2 * r2 + r3, "planted")), "C7 certificate accepted r1-2r2+r3")
# (ii) a wrong trace must fail the charpoly comparison
Qp, _ = RET[('one', frozenset({4}))]
wrong = lam ** 2 - (T_ + r1) * lam + D_
check(rejects(lambda: check(sp.expand(sp.div(Qp.charpoly(lam).as_expr(), lam - 1, lam)[0] - wrong) == 0, "planted")),
      "C7 wrong charpoly accepted")
# (iii) a no-blocking map must disagree with the event simulation somewhere
def noblock(x, v):
    s = 1 - x[-1]
    return [Fr(0)] + [min(x[i] + v[i] / v[-1] * s, Fr(1)) for i in range(len(x) - 1)]
rngn = random.Random(5)
dis = 0
for _ in range(200):
    v = [Fr(4), Fr(3), Fr(2), Fr(1)]
    x = rand_state(rngn, 97)
    dis += noblock(x, v) != event_map(x, v)
check(dis > 0, "C7 no-blocking map not distinguished from event simulation")
# (iv) a perturbed exceptional point (inside its face) is not periodic with the same period
v = [Fr(4), Fr(3), Fr(2), Fr(1)]
x = [Fr(0), Fr(4, 9) + Fr(1, 10 ** 6), Fr(7, 9), Fr(1)]
y = x
for _ in range(4):
    y = true_map(y, v)
check(y != x, "C7 perturbed one-zero point is 4-periodic")
# (v) a wrong closed form (adjacent a with r1 and r3 swapped) must fail the true-map orbit test
aw = Fr(2) * (4 - 1) / (4 * 2 - 1)
x = [Fr(0), Fr(0), Fr(0), aw]
y = x
for _ in range(4):
    y = true_map(y, v)
check(y != x, "C7 wrong adjacent closed form passes")
bump("C7 negative controls rejected", 5)
check(len(FAILS) == nfails_before, "C7 negative-control bookkeeping")

# ---------------------------------------------------------------------------------------------------------------
print()
print("Objects checked:")
for k in sorted(COUNT):
    print("  %-62s %d" % (k, COUNT[k]))
print("Failures:", len(FAILS))
if FAILS:
    print("FAIL")
    sys.exit(1)
print("PASS")
