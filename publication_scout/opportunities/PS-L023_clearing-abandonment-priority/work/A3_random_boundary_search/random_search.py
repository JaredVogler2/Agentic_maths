#!/usr/bin/env python3
"""A3: random rational search for counterexamples to Conjecture 1(ii) and observation O1, near the boundary of (C).

Discovery tool only (float64 screening). Every flagged point is re-checked with the exact DP (A1) on the same rational
parameters; only an exact negative Delta counts.

Sampling (seeded): rates are random rationals p/q with 1 <= p, q <= 40 (range 1/40 .. 40), normalised so that the
time unit is gamma2 = 1 (or mu2 = 1 for O1) and w2 = 1. The binding parameter is placed exactly on the boundary of (C)
or at relative slack s in {1e-6, 1e-4, 1e-2} (still exact rationals), so every sampled point satisfies (C).
  G : gamma1 = gamma2 = 1, w1 = max(mu2/mu1, (mu2+1)/(mu1+1)) * (1+s)
  W : w1 = w2 = 1, mu1 > mu2, gamma1 = (mu2/mu1) * (1+s)
  O : mu2 = 1, mu1 >= 1, w1 = max(1, g2 (1+g1)/(g1 (mu1+g2))) * (1+s)
Screen: float64 DP on the box [0..B]^2 plus strips [0..1]x[0..L] and [0..L]x[0..1]; flag if min Delta < tol
(relative to max(w1,w2)). Flagged points -> exact DP on the box [0..B]^2 and the strips (exact strips up to L_exact).
Usage: python3 random_search.py CASE N_SAMPLES [seed] [B] [L]
"""
import json, os, random, sys, time
import numpy as np
from fractions import Fraction as Fr

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "A1_exact_dp"))
from clearing_dp import screen_float, solve_exact, cond_C  # noqa: E402

SLACKS = [Fr(0), Fr(1, 10**6), Fr(1, 10**4), Fr(1, 100)]


def rq(rng, lo=1, hi=40):
    return Fr(rng.randint(lo, hi), rng.randint(lo, hi))


def sample(case, rng):
    s = rng.choice(SLACKS)
    one = Fr(1)
    if case == "G":
        mu1, mu2 = rq(rng), rq(rng)
        if mu1 == mu2:
            return None
        w1 = max(mu2 / mu1, (mu2 + 1) / (mu1 + 1)) * (1 + s)
        return (mu1, mu2, one, one, w1, one)
    if case == "W":
        mu1, mu2 = rq(rng), rq(rng)
        if mu1 <= mu2:
            mu1, mu2 = mu2, mu1
        if mu1 == mu2:
            return None
        return (mu1, mu2, (mu2 / mu1) * (1 + s), one, one, one)
    if case == "O":
        mu1 = max(rq(rng), one)
        g1, g2 = rq(rng), rq(rng)
        w1 = max(one, g2 * (1 + g1) / (g1 * (mu1 + g2))) * (1 + s)
        return (mu1, one, g1, g2, w1, one)
    raise ValueError(case)


def strip_float(P, L, transpose=False):
    """float64 DP on [0..1]x[0..L] (or [0..L]x[0..1] if transpose): returns Delta along the long edge."""
    if transpose:  # swap the roles of the two types: Delta changes sign
        Q = P[:, [1, 0, 3, 2, 5, 4]]
        return -strip_float(Q, L, False)
    mu1, mu2, g1, g2, w1, w2 = (P[:, i] for i in range(6))
    K = P.shape[0]
    R0 = np.zeros((L + 1, K)); W10 = np.zeros((L + 1, K)); W20 = np.zeros((L + 1, K))
    R1 = np.zeros((L + 1, K)); W11 = np.zeros((L + 1, K)); W21 = np.zeros((L + 1, K))
    D = np.full((L + 1, K), np.inf)
    for k in range(L + 1):
        if k >= 1:
            R0[k] = w2 + W20[k - 1]
        for (W, mu) in ((W10, mu1), (W20, mu2)):
            W[k] = (mu * R0[k] + (k * g2 * W[k - 1] if k >= 1 else 0)) / (mu + k * g2)
        a1 = w1 + W10[k]
        if k >= 1:
            a2 = w2 + W21[k - 1]
            D[k] = a1 - a2
            R1[k] = np.maximum(a1, a2)
        else:
            R1[k] = a1
        for (W, Wz, mu) in ((W11, W10, mu1), (W21, W20, mu2)):
            W[k] = (mu * R1[k] + g1 * Wz[k] + (k * g2 * W[k - 1] if k >= 1 else 0)) / (mu + g1 + k * g2)
    return D[1:]


def main():
    case, n = sys.argv[1], int(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    B = int(sys.argv[4]) if len(sys.argv) > 4 else 30
    L = int(sys.argv[5]) if len(sys.argv) > 5 else 2000
    rng = random.Random(seed)
    pts = []
    while len(pts) < n:
        p = sample(case, rng)
        if p is not None:
            pts.append(p)
    t0 = time.time()
    flagged, mins = [], []
    batch = 500
    for b0 in range(0, n, batch):
        chunk = pts[b0:b0 + batch]
        P = np.array([[float(x) for x in p] for p in chunk])
        scale = np.maximum(P[:, 4], P[:, 5])
        m_box, arg, _ = screen_float(P, B, B)
        m_s1 = strip_float(P, L).min(axis=0)
        m_s2 = strip_float(P, L, transpose=True).min(axis=0)
        mn = np.minimum(np.minimum(m_box, m_s1), m_s2) / scale
        for i, p in enumerate(chunk):
            mins.append(float(mn[i]))
            if mn[i] < 1e-12:  # negative or numerically zero: needs an exact decision
                flagged.append(p)
    # exact re-check of flagged points (box B and strips up to 600)
    exact = []
    for p in flagged:
        ps = tuple("%d/%d" % (x.numerator, x.denominator) for x in p)
        c1, c2, _, _ = cond_C(ps)
        D = {}
        for (a, bb) in ((B, B), (1, 600), (600, 1)):
            D.update(solve_exact(ps, a, bb)["Delta"])
        neg = sorted((m for m, d in D.items() if d < 0), key=lambda m: (m[0] + m[1], m))
        nzero = sum(1 for d in D.values() if d == 0)
        exact.append(dict(params=ps, C=[bool(c1), bool(c2)], n_neg=len(neg), first_neg=neg[0] if neg else None,
                          first_neg_value=str(D[neg[0]]) if neg else None, n_zero=nzero, states=len(D)))
    os.makedirs("results", exist_ok=True)
    out = dict(case=case, n_samples=n, seed=seed, box=B, strip=L, float_states_per_point=B * B + 2 * L,
               n_flagged=len(flagged), exact_rechecks=exact,
               min_normalised_delta=min(mins), quantiles=[float(np.quantile(mins, q)) for q in (0, .01, .1, .5)],
               seconds=round(time.time() - t0, 1))
    json.dump(out, open("results/%s_n%d_seed%d.json" % (case, n, seed), "w"), indent=1, default=str)
    n_cex = sum(1 for e in exact if e["n_neg"] > 0 and all(e["C"]))
    print("case %s: %d samples screened (box %d^2 + strips 2x%d, float64), %d flagged (min Delta < 1e-12), "
          "%d exact re-checks, %d exact counterexamples; min normalised Delta %.3e; %.0fs"
          % (case, n, B, L, len(flagged), len(exact), n_cex, min(mins), time.time() - t0))
    for e in exact:
        if e["n_neg"] > 0:
            print("  EXACT NEGATIVE:", e)


if __name__ == "__main__":
    main()
