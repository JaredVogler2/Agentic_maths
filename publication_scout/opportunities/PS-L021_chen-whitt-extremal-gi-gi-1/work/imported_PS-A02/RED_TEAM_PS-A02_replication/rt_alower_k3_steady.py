"""Steady-state (n = infinity) search for a k = 3 counterexample to (a)-lower, E[W(F_u,G)^3] <= E[W(F,G)^3].

Screening: gradient at n = NBIG (project routine), LP at F_u, exact law on the LP support, mixtures; steady-state
E[W^3] screened with the project's Wiener-Hopf routine (Arb).  Every hit is then CERTIFIED with the red-team's
root-free method (rt_steady_monotone.bounds), which does not use Wiener-Hopf roots.
Run: PYTHONDONTWRITEBYTECODE=1 python3 rt_alower_k3_steady.py SEED TRIALS > log
"""
import math
import random
import sys
import time
from fractions import Fraction as Q

sys.path.insert(0, "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt")
from cw_stationarity import to_vec, moments_and_gradients, lp_best, exact_law_on_support, lattice_q
from cw_steady_exact import steady_moments
from rt_laws import law, check_class, Fu, fmt
from rt_steady_monotone import bounds, find_gamma_theta, phi_arb
from rt_transient import increment_law
from rt_alower_k3_search import rand_G, mix


def choose_N(F, G, k, target):
    X = increment_law(F, G)
    gamma, theta = find_gamma_theta(X)
    ph = float(phi_arb(X, theta).mid())
    C = (k / (math.e * float(theta))) ** k * float(gamma) / float(gamma - theta)
    return int(math.ceil(math.log(target / C) / math.log(ph))) + 1


def main():
    seed, trials = int(sys.argv[1]), int(sys.argv[2])
    nbig = int(sys.argv[3]) if len(sys.argv) > 3 else 120
    k = 3
    rng = random.Random(seed)
    t0 = time.time(); found = 0; tested = 0
    for t in range(trials):
        ca2 = rng.choice([Q(1, 4), Q(1, 2), Q(1), Q(2)])
        Ma = 1 + ca2 + rng.choice([Q(1, 4), Q(1, 2), Q(1), Q(2)])
        rho = rng.choice([Q(1, 2), Q(3, 4), Q(9, 10)])
        Fd = Fu(ca2, Ma)
        qF = lattice_q([Ma] + list(Fd), cap=24)
        if qF is None:
            continue
        G = rand_G(rng, rho, qF, rng.choice([Q(2), Q(3), Q(4)]))
        if G is None:
            continue
        q = lattice_q([Ma] + list(Fd) + list(G), cap=48)
        if q is None or q * (Ma + max(G)) > 240:
            continue
        tested += 1
        A_ = int(Ma * q); B_ = int(max(G) * q)
        E, phi, psi = moments_and_gradients(to_vec(Fd, q, A_ + 1), to_vec(G, q, B_ + 1), nbig, k, q)
        cur = float(sum(float(p) * phi[int(x * q)] for x, p in Fd.items()))
        best, sup = lp_best(phi, q, 1.0, 1 + float(ca2), sense=-1)
        if best is None or cur - best <= 1e-10 * abs(cur) + 1e-13:
            continue
        Qd = exact_law_on_support(sorted(sup), q, Q(1), 1 + ca2)
        if Qd is None:
            continue
        try:
            base = steady_moments(Fd, G)[0][k]
        except AssertionError:
            continue
        for gam in (Q(1), Q(1, 2), Q(1, 5), Q(1, 20)):
            F = law(Qd if gam == 1 else mix(Fd, Qd, gam))
            try:
                val = steady_moments(F, G)[0][k]
            except AssertionError:
                continue
            if val < base:
                gap = float(base.mid() - val.mid())
                N = max(choose_N(F, G, k, 1e-3 * gap), choose_N(Fd, G, k, 1e-3 * gap))
                lo_v, up_v, _ = bounds(F, G, N, 160, 10 ** 7, k, verbose=False)
                lo_e, up_e, _ = bounds(Fd, G, N, 160, 10 ** 7, k, verbose=False)
                cert = bool(up_v.upper() < lo_e.lower())
                found += cert
                print("STEADY (a)-lower k=3: ca2=%s Ma=%s rho=%s gamma=%s\n   F=%s\n   G=%s\n   WH: %s vs %s ;"
                      " root-free: [%s, %s] vs [%s, %s] (N=%d) ; certified %s ; F in class %s"
                      % (ca2, Ma, rho, gam, fmt(F), fmt(G), val.str(12), base.str(12),
                         lo_v.lower().str(12, radius=False), up_v.upper().str(12, radius=False),
                         lo_e.lower().str(12, radius=False), up_e.upper().str(12, radius=False), N, cert,
                         check_class(F, Q(1), ca2, Q(0), Ma)), flush=True)
                break
    print("seed %d: configurations %d, certified steady-state (a)-lower k=3 violations %d, %.0fs"
          % (seed, tested, found, time.time() - t0))


if __name__ == "__main__":
    main()
