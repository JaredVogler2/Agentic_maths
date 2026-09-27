"""Check of the project's gradient code (cw_stationarity.moments_and_gradients) against an independent exact
computation, and of the first-order identity used by the LP test.

phi(u) = sum_{i<n} E[W_n^k | U_i = u] (others ~ F),  psi(v) = sum_{i<n} E[W_n^k | V_i = v] (others ~ G).
Independent evaluation: exact Fractions, per-step laws (step i uses the point mass at u instead of F), no
backward value functions.  Also checks the identities F.phi = n E and G.psi = n E, and that the directional
derivative d/dt E[W_n((1-t)F + tQ, G)^k] at t = 0 equals Q.phi - n E (exact, by differentiating the exact
degree-n polynomial in t obtained from n+1 exact evaluations).
Run: PYTHONDONTWRITEBYTECODE=1 python3 rt_gradient_check.py > rt_gradient_check.log
"""
import random
import sys
from fractions import Fraction as Q

import numpy as np

sys.path.insert(0, "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt")
import cw_stationarity as S                      # project code (read-only)
from rt_laws import law


def EWk_steps(Fs, Gs, k):
    """E[W_n^k], step i uses interarrival law Fs[i] and service law Gs[i] (exact)."""
    dist = {Q(0): Q(1)}
    for Fi, Gi in zip(Fs, Gs):
        nd = {}
        for w, pw in dist.items():
            for u, pu in Fi.items():
                for v, pv in Gi.items():
                    y = max(w + v - u, Q(0))
                    nd[y] = nd.get(y, Q(0)) + pw * pu * pv
        dist = nd
    return sum(p * w ** k for w, p in dist.items())


def phi_exact(F, G, n, k, u):
    return sum(EWk_steps([F] * i + [{u: Q(1)}] + [F] * (n - i - 1), [G] * n, k) for i in range(n))


def psi_exact(F, G, n, k, v):
    return sum(EWk_steps([F] * n, [G] * i + [{v: Q(1)}] + [G] * (n - i - 1), k) for i in range(n))


def mixlaw(F, Qd, t):
    out = {x: (1 - t) * p for x, p in F.items()}
    for x, p in Qd.items():
        out[x] = out.get(x, Q(0)) + t * p
    return {x: p for x, p in out.items() if p != 0}


def deriv_at_zero(fun, n):
    """exact derivative at 0 of a polynomial of degree <= n given by fun(t) (Lagrange on t = 0..n)."""
    ts = [Q(j) for j in range(n + 1)]
    vals = [fun(t) for t in ts]
    # derivative of the interpolating polynomial at 0
    d = Q(0)
    for j, tj in enumerate(ts):
        # L_j'(0) = sum_{m != j} [prod_{l != j, m} (0 - t_l)] / prod_{l != j} (t_j - t_l)
        denom = Q(1)
        for l, tl in enumerate(ts):
            if l != j:
                denom *= (tj - tl)
        s = Q(0)
        for m, tm in enumerate(ts):
            if m == j:
                continue
            pr = Q(1)
            for l, tl in enumerate(ts):
                if l != j and l != m:
                    pr *= (0 - tl)
            s += pr
        d += vals[j] * s / denom
    return d


rng = random.Random(7)
worst = 0.0
ok = True
for trial in range(12):
    q = rng.choice([2, 3, 4])
    A_ = rng.randint(3, 8); B_ = rng.randint(2, 6)
    # random lattice laws (any moments: the identity does not need the moment constraints)
    fx = sorted(set(rng.randint(0, A_) for _ in range(3)) | {A_})
    gx = sorted(set(rng.randint(0, B_) for _ in range(3)) | {B_})
    F = law({Q(x, q): Q(rng.randint(1, 5)) for x in fx}); tot = sum(F.values()); F = {x: p / tot for x, p in F.items()}
    G = law({Q(x, q): Q(rng.randint(1, 5)) for x in gx}); tot = sum(G.values()); G = {x: p / tot for x, p in G.items()}
    n = rng.choice([2, 3, 4]); k = rng.choice([2, 3])
    f = S.to_vec(F, q, A_ + 1); g = S.to_vec(G, q, B_ + 1)
    E, phi, psi = S.moments_and_gradients(f, g, n, k, q)
    Eex = EWk_steps([F] * n, [G] * n, k)
    err = abs(E - float(Eex))
    for u in range(A_ + 1):
        err = max(err, abs(phi[u] - float(phi_exact(F, G, n, k, Q(u, q)))))
    for v in range(B_ + 1):
        err = max(err, abs(psi[v] - float(psi_exact(F, G, n, k, Q(v, q)))))
    # identities
    id1 = sum(p * phi_exact(F, G, n, k, x) for x, p in F.items()) == n * Eex
    id2 = sum(p * psi_exact(F, G, n, k, x) for x, p in G.items()) == n * Eex
    # directional derivative towards a random law Qd on the F-lattice
    Qd = {Q(x, q): Q(1, 2) for x in rng.sample(range(A_ + 1), 2)}
    dd = deriv_at_zero(lambda t: EWk_steps([mixlaw(F, Qd, t)] * n, [G] * n, k), n)
    rhs = sum(p * phi_exact(F, G, n, k, x) for x, p in Qd.items()) - n * Eex
    id3 = dd == rhs
    good = err < 1e-9 * max(1.0, float(Eex)) and id1 and id2 and id3
    ok &= good
    worst = max(worst, err / max(1.0, float(Eex)))
    print("trial %2d q=%d n=%d k=%d: max|project float - exact| over E, phi, psi = %.2e ; F.phi = nE: %s ; "
          "G.psi = nE: %s ; d/dt E((1-t)F+tQ)|0 = Q.phi - nE (exact): %s" % (trial, q, n, k, err, id1, id2, id3))
print("worst relative error %.2e ; ALL GRADIENT CHECKS PASSED: %s" % (worst, ok))
