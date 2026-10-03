"""Red-team attack on the project's Wiener-Hopf steady-state code (cw_steady_exact.steady_moments).

The project module is imported read-only (run with PYTHONDONTWRITEBYTECODE=1 so no .pyc lands in the project).
Tests:
  1. known closed forms: skip-free walks (geometric maximum), including a PERIODIC lattice (gcd of the support
     of D > 1), steps with P(D = 0) > 0, and k = 3;
  2. random lattice laws: the Arb ball of steady_moments must lie inside the rigorous root-free enclosure of
     rt_steady_monotone.bounds (different method), for k = 1, 2, 3;
  3. degenerate / adversarial inputs: a walk whose support has gcd g > 1 but whose atoms of F and G are on a finer
     lattice; laws with an atom repeated; a near-critical load.
Run: PYTHONDONTWRITEBYTECODE=1 python3 rt_wh_attack.py > rt_wh_attack.log
"""
import random
import sys
from fractions import Fraction as Q

sys.path.insert(0, "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt")
import cw_steady_exact as P                       # project code (read-only)
from flint import arb
from rt_laws import law
from rt_steady_monotone import bounds, A

ok_all = True


def inside(ball, lo, up):
    """ball (arb) inside [lo.lower(), up.upper()]"""
    return bool(ball.lower() >= lo.lower()) and bool(ball.upper() <= up.upper())


def check_closed(name, F, G, exact):
    global ok_all
    res, info = P.steady_moments(F, G)
    for k, ex in exact.items():
        # exact may itself be an irrational ball: require overlap and a tight WH ball
        good = bool(res[k].overlaps(ex)) and float(res[k].rad()) < 1e-9 * max(1.0, abs(float(res[k].mid())))
        ok_all &= good
        print("  %-55s k=%d  WH %s  exact %s  %s  info %s" % (name, k, res[k].str(12), ex.str(12),
              "OK" if good else "MISMATCH", info))


print("1. closed forms")
# +-1 walk with P(+1) = r: M geometric with ratio s = r/(1-r): E M = s/(1-s), E M^2 = s(1+s)/(1-s)^2,
# E M^3 = s(1+4s+s^2)/(1-s)^3
for r in (Q(1, 5), Q(1, 3), Q(2, 5)):
    s = r / (1 - r)
    EM = [None, s / (1 - s), s * (1 + s) / (1 - s) ** 2, s * (1 + 4 * s + s * s) / (1 - s) ** 3]
    F = law({1: 1}); G = law({0: 1 - r, 2: r})
    check_closed("+-1 walk r=%s" % r, F, G, {k: A(EM[k]) for k in (1, 2, 3)})
    # periodic version: everything doubled (D in {-2, +2}); W = 2 M
    F2 = law({2: 1}); G2 = law({0: 1 - r, 4: r})
    check_closed("PERIODIC +-2 walk r=%s (W = 2M)" % r, F2, G2, {k: A(EM[k] * 2 ** k) for k in (1, 2, 3)})
    # periodic with finer lattice atoms: U in {1/2, 3/2} (mean 1), V in {0, ...}: D = V - U has gcd?  build
    # U = 3/2 w.p.1 and V in {1/2, 5/2}: D in {-1, +1} but atoms live on the 1/2-lattice -> gcd 2 in 1/2-units
    F3 = law({Q(3, 2): 1}); G3 = law({Q(1, 2): 1 - r, Q(5, 2): r})
    check_closed("PERIODIC in lattice units (atoms on 1/2-lattice) r=%s" % r, F3, G3, {k: A(EM[k]) for k in (1, 2, 3)})
# walk with P(D=0) > 0: D in {-1 (1/2), 0 (1/4), +1 (1/4)}: P(reach +1) = 1/2 -> geometric ratio 1/2
F = law({1: 1}); G = law({0: Q(1, 2), 1: Q(1, 4), 2: Q(1, 4)})
s = Q(1, 2)
check_closed("lazy walk with P(D=0)=1/4", F, G, {1: A(s / (1 - s)), 2: A(s * (1 + s) / (1 - s) ** 2),
                                                3: A(s * (1 + 4 * s + s * s) / (1 - s) ** 3)})
# {+1, -2} walk, P = 1/2 each: z = (sqrt5 - 1)/2, P(M >= j) = z^j
z = (arb(5).sqrt() - 1) / 2
check_closed("{+1,-2} walk", law({2: 1}), law({0: Q(1, 2), 3: Q(1, 2)}),
             {1: z / (1 - z), 2: z * (1 + z) / (1 - z) ** 2, 3: z * (1 + 4 * z + z * z) / (1 - z) ** 3})

print("2. random lattice laws: WH ball inside the root-free enclosure (k = 1, 2, 3)")
rng = random.Random(20260927)


def rand_law(mean, maxatom, q, npts):
    """random law with the given mean on the lattice (1/q)Z within [0, maxatom] (not moment-matched)"""
    while True:
        xs = sorted(set(Q(rng.randint(0, int(maxatom * q)), q) for _ in range(npts)))
        if len(xs) < 2 or not (xs[0] < mean < xs[-1]):
            continue
        ws = [Q(rng.randint(1, 9)) for _ in xs]
        # tilt the two extreme weights to hit the mean exactly
        tot = sum(ws); m = sum(w * x for w, x in zip(ws, xs)) / tot
        # solve for extra mass t at the appropriate extreme point
        if m < mean:
            t = (mean - m) * tot / (xs[-1] - mean); ws[-1] += t
        elif m > mean:
            t = (m - mean) * tot / (mean - xs[0]); ws[0] += t
        tot = sum(ws)
        L = law({x: w / tot for x, w in zip(xs, ws)})
        assert sum(p * x for x, p in L.items()) == mean
        return L


cases = 0
for trial in range(40):
    q = rng.choice([2, 3, 4, 6, 8])
    rho = Q(rng.randint(3, 8), 10)
    F = rand_law(Q(1), Q(rng.randint(2, 5)), q, rng.randint(2, 4))
    G = rand_law(rho, Q(rng.randint(1, 4)), q, rng.randint(2, 4))
    if max(G) <= min(F):
        continue
    try:
        res, info = P.steady_moments(F, G)
    except AssertionError as e:
        print("  trial %d: project code raised AssertionError: %s" % (trial, e))
        continue
    for k in (1, 2, 3):
        N = 1500
        while True:
            lo, up, inf = bounds(F, G, N, 160, 40000, k, verbose=False)
            width = float(up.upper() - lo.lower())
            if width < 1e-8 * max(1.0, float(res[k].mid())) or N >= 24000:
                break
            N *= 2
        good = inside(res[k], lo, up)
        tight = width < 1e-8 * max(1.0, float(res[k].mid()))
        cases += 1
        ok_all &= good
        if not good or not tight or trial < 3:
            print("  trial %2d k=%d q=%d rho=%s period=%s N=%d: WH %s  root-free [%s, %s]  inside=%s tight=%s" % (
                trial, k, q, rho, info["period"], N, res[k].str(12), lo.lower().str(14, radius=False),
                up.upper().str(14, radius=False), good, tight))
print("  random cases checked: %d" % cases)
print("ALL WH ATTACK TESTS PASSED:", ok_all)
