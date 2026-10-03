"""Search for a k = 3 counterexample to (a)-lower:  E[W_n(F_u,G)^3] <= E[W_n(F,G)^3] for all F, G.

The project has no k = 3 certificate for (a)-lower (neither finite n nor steady state; its random search and its
first-order sweep at (F_u, G_0) found none).  This script runs the first-order test at F = F_u for RANDOM service laws
G (not only G_0): phi(u) = sum_i E[W_n^3 | U_i = u] is computed on the lattice (project routine, float, screening
only), an LP minimises Q.phi over the moment class, and each candidate is confirmed EXACTLY with the red-team's own
Fraction code on the mixture (1 - gamma) F_u + gamma Q.
Run: PYTHONDONTWRITEBYTECODE=1 python3 rt_alower_k3_search.py SEED TRIALS [k] > log
"""
import random
import sys
import time
from fractions import Fraction as Q

import numpy as np

sys.path.insert(0, "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt")
from cw_stationarity import to_vec, moments_and_gradients, lp_best, exact_law_on_support, lattice_q
from rt_laws import law, check_class, Fu, fmt
from rt_transient import EWk_iter


def mix(F, Qd, g):
    out = {x: (1 - g) * p for x, p in F.items()}
    for x, p in Qd.items():
        out[x] = out.get(x, Q(0)) + g * p
    return law({x: p for x, p in out.items() if p != 0})


def rand_G(rng, rho, q, maxv):
    """random law with mean rho on the lattice (1/q)Z within [0, maxv]; 2-4 atoms"""
    for _ in range(200):
        m = rng.randint(2, 4)
        xs = sorted(set(Q(rng.randint(0, int(maxv * q)), q) for _ in range(m)))
        if len(xs) < 2 or not (xs[0] < rho < xs[-1]):
            continue
        ws = [Q(rng.randint(1, 9)) for _ in xs]
        tot = sum(ws); mu = sum(w * x for w, x in zip(ws, xs)) / tot
        if mu < rho:
            ws[-1] += (rho - mu) * tot / (xs[-1] - rho)
        elif mu > rho:
            ws[0] += (mu - rho) * tot / (rho - xs[0])
        tot = sum(ws)
        G = law({x: w / tot for x, w in zip(xs, ws)})
        if sum(p * x for x, p in G.items()) == rho:
            return G
    return None


def main():
    seed = int(sys.argv[1]); trials = int(sys.argv[2]); k = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    rng = random.Random(seed)
    t0 = time.time(); found = 0; tested = 0
    for t in range(trials):
        ca2 = rng.choice([Q(1, 4), Q(1, 2), Q(1), Q(2), Q(4)])
        Ma = 1 + ca2 + rng.choice([Q(1, 4), Q(1, 2), Q(1), Q(2), Q(4)])
        rho = rng.choice([Q(1, 4), Q(1, 2), Q(3, 4), Q(9, 10), Q(11, 12)])
        Fd = Fu(ca2, Ma)
        qF = lattice_q([Ma] + list(Fd), cap=48)
        if qF is None:
            continue
        q = rng.choice([qF, 2 * qF]) if qF <= 24 else qF
        G = rand_G(rng, rho, q, rng.choice([Q(2), Q(3), Q(4), Q(6)]))
        if G is None:
            continue
        q = lattice_q([Ma] + list(Fd) + list(G), cap=96)
        if q is None or q * Ma > 400:
            continue
        A_ = int(Ma * q); B_ = int(max(G) * q)
        f = to_vec(Fd, q, A_ + 1); g = to_vec(G, q, B_ + 1)
        for n in (2, 3, 4, 6):
            tested += 1
            E, phi, psi = moments_and_gradients(f, g, n, k, q)
            cur = float(sum(float(p) * phi[int(x * q)] for x, p in Fd.items()))
            best, sup = lp_best(phi, q, 1.0, 1 + float(ca2), sense=-1)
            if best is None or cur - best <= 1e-10 * abs(cur) + 1e-13:
                continue
            Qd = exact_law_on_support(sorted(sup), q, Q(1), 1 + ca2)
            if Qd is None:
                continue
            base = EWk_iter(Fd, G, n, k)
            for gam in (Q(1), Q(1, 2), Q(1, 5), Q(1, 20), Q(1, 100), Q(1, 1000)):
                F = Qd if gam == 1 else mix(Fd, Qd, gam)
                F = law(F)
                val = EWk_iter(F, G, n, k)
                if val < base:
                    okF = check_class(F, Q(1), ca2, Q(0), Ma)
                    found += 1
                    print("EXACT (a)-lower k=%d violation: n=%d ca2=%s Ma=%s rho=%s gamma=%s\n   F=%s\n   G=%s\n"
                          "   E[W_n(F,G)^k]=%s (%.12f) < E[W_n(F_u,G)^k]=%s (%.12f) rel %.3e ; F in class %s"
                          % (k, n, ca2, Ma, rho, gam, fmt(F), fmt(G), val, float(val), base, float(base),
                             float((val - base) / base), okF), flush=True)
                    break
    print("seed %d: tested %d (config x n), exact violations %d, %.0fs" % (seed, tested, found, time.time() - t0))


if __name__ == "__main__":
    main()
