"""Search for a finite-n k = 3 counterexample to (b)-upper, E[W_n(F,G)^3] <= E[W_n(F,G_u)^3] for all F, G.
(The project's finite certificates have none for k = 3; its steady-state log line for (b)-upper k = 3 is regenerated
and certified in rt_k3_regen.py.)  First-order LP at G = G_u for random partner laws F (project gradient routine,
float screening only); exact confirmation with the red-team's Fraction code (three methods); exact class checks.
Run: PYTHONDONTWRITEBYTECODE=1 python3 rt_bupper_k3_search.py SEED TRIALS > log
"""
import random, sys, time
from fractions import Fraction as Q
sys.path.insert(0, "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt")
from cw_stationarity import to_vec, moments_and_gradients, lp_best, exact_law_on_support, lattice_q
from rt_laws import law, check_class, F0, Fu, Gu, fmt
from rt_transient import EWk_iter, EWk
from rt_alower_k3_search import mix
from rt_common_M import rand_law_moments

seed, trials = int(sys.argv[1]), int(sys.argv[2]); k = 3
rng = random.Random(seed); t0 = time.time(); found = 0; tested = 0
for t in range(trials):
    ca2 = rng.choice([Q(1, 4), Q(1, 2), Q(1), Q(2), Q(4)]); cs2 = rng.choice([Q(1, 4), Q(1, 2), Q(1), Q(2), Q(4)])
    rho = rng.choice([Q(1, 2), Q(3, 4), Q(9, 10)])
    Ma = 1 + ca2 + rng.choice([Q(1, 2), Q(1), Q(2), Q(4)]); Ms = 1 + cs2 + rng.choice([Q(1, 2), Q(1), Q(2), Q(4)])
    Gd = Gu(rho, cs2, Ms)
    Fd = rng.choice([F0(ca2), Fu(ca2, Ma), None])
    if Fd is None:
        Fd = rand_law_moments(rng, Q(1), ca2, Ma, rng.choice([4, 6, 8]))
        if Fd is None: continue
    q = lattice_q([Ma, rho * Ms] + list(Fd) + list(Gd), cap=48)
    if q is None or q * (Ma + rho * Ms) > 500: continue
    A_, B_ = int(Ma * q), int(rho * Ms * q)
    for n in (2, 3, 4):
        tested += 1
        E, phi, psi = moments_and_gradients(to_vec(Fd, q, A_ + 1), to_vec(Gd, q, B_ + 1), n, k, q)
        cur = float(sum(float(p) * psi[int(x * q)] for x, p in Gd.items()))
        best, sup = lp_best(psi, q, float(rho), float(rho * rho * (1 + cs2)), sense=1)
        if best is None or best - cur <= 1e-10 * abs(cur) + 1e-13: continue
        Qd = exact_law_on_support(sorted(sup), q, rho, rho * rho * (1 + cs2))
        if Qd is None: continue
        base = EWk_iter(Fd, Gd, n, k)
        for gam in (Q(1), Q(1, 2), Q(1, 5), Q(1, 20), Q(1, 100)):
            G = law(Qd if gam == 1 else mix(Gd, Qd, gam))
            val = EWk_iter(Fd, G, n, k)
            if val > base:
                v3 = EWk(Fd, G, n, k, check=True); b3 = EWk(Fd, Gd, n, k, check=True)
                found += 1
                print("EXACT (b)-upper k=3: n=%d ca2=%s Ma=%s rho=%s cs2=%s Ms=%s gamma=%s\n   F=%s\n   G=%s\n"
                      "   E[W_n(F,G)^3]=%s (%.12f) > E[W_n(F,G_u)^3]=%s (%.12f) rel %+.3e ; 3-method check %s ;"
                      " F class %s ; G class %s" % (n, ca2, Ma, rho, cs2, Ms, gam, fmt(Fd), fmt(G), val, float(val),
                      base, float(base), float((val - base) / base), v3 == val and b3 == base,
                      check_class(Fd, Q(1), ca2, Q(0), Ma), check_class(G, rho, cs2, Q(0), rho * Ms)), flush=True)
                break
print("seed %d: tested %d, exact (b)-upper k=3 violations %d, %.0fs" % (seed, tested, found, time.time() - t0))
