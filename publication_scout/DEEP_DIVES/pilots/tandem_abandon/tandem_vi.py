"""Pilot (float): single server, two-stage tandem with abandonment (model as described in the scout notes for
Zayas-Caban & Cochran, PEIS 2023): arrivals lam1 -> station 1, lam2 -> station 2; serving station i completes at rate
mu_i; a station-1 completion joins station 2 w.p. p (else leaves); every customer at station i (incl. in service)
abandons at rate beta_i; holding cost h_i per customer per unit time, lump cost K_i per abandonment; preemptive
choice of the station to serve (must serve a non-empty station). Discounted cost, uniformised value iteration on a
truncated grid (arrivals blocked at the cap N). Flags non-monotone optimal policies in the interior.
Exploratory only: truncation effects are not controlled."""
import numpy as np, random, sys
def solve(lam1, lam2, mu1, mu2, b1, b2, h1, h2, K1, K2, p, N, disc=0.9995, iters=40000, tol=1e-10):
    Lam = lam1 + lam2 + max(mu1, mu2) + N * (b1 + b2)   # uniformisation constant
    V = np.zeros((N + 1, N + 1))
    x1 = np.arange(N + 1)[:, None] * np.ones((1, N + 1)); x2 = np.ones((N + 1, 1)) * np.arange(N + 1)[None, :]
    alpha = disc
    for it in range(iters):
        up1 = np.vstack([V[1:, :], V[-1:, :]]); up2 = np.hstack([V[:, 1:], V[:, -1:]])
        dn1 = np.vstack([V[:1, :], V[:-1, :]]); dn2 = np.hstack([V[:, :1], V[:, :-1]])
        # move from station 1 to 2: (x1-1, x2+1)
        mv = np.full_like(V, 0.0); mv[1:, :-1] = V[:-1, 1:]; mv[1:, -1] = V[:-1, -1]
        cost = h1 * x1 + h2 * x2
        base = lam1 * up1 + lam2 * up2 + b1 * x1 * (dn1 + K1) + b2 * x2 * (dn2 + K2)
        rest = Lam - lam1 - lam2 - b1 * x1 - b2 * x2
        # action 1: serve station 1 (if x1>0): rate mu1 -> w.p. p move, else leave
        a1 = mu1 * (p * mv + (1 - p) * dn1) + (rest - mu1) * V
        a2 = mu2 * dn2 + (rest - mu2) * V
        Q1 = np.where(x1 > 0, a1, np.inf); Q2 = np.where(x2 > 0, a2, np.inf)
        best = np.minimum(Q1, Q2); best = np.where((x1 == 0) & (x2 == 0), rest * V, best)
        Vn = (cost + alpha * (base + best)) / Lam
        if np.max(np.abs(Vn - V)) < tol: V = Vn; break
        V = Vn
    pol = np.where(Q1 <= Q2, 1, 2); pol = np.where(x1 == 0, 2, pol); pol = np.where(x2 == 0, 1, pol)
    return V, pol, it
def nonmonotone(pol, M):
    bad = []
    for a in range(1, M):
        for b in range(1, M):
            if pol[a, b] == 1 and pol[a + 1, b] == 2: bad.append(("x1-up", a, b))
            if pol[a, b] == 2 and pol[a, b + 1] == 1: bad.append(("x2-up", a, b))
    return bad
if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1])); trials = int(sys.argv[2]); N = 40; M = 18; found = 0
    for t in range(trials):
        par = dict(lam1=rng.uniform(0.1, 2), lam2=rng.uniform(0, 1.5), mu1=rng.uniform(0.5, 4), mu2=rng.uniform(0.5, 4),
                   b1=rng.uniform(0.01, 1), b2=rng.uniform(0.01, 1), h1=rng.uniform(0, 3), h2=rng.uniform(0, 3),
                   K1=rng.uniform(0, 10), K2=rng.uniform(0, 10), p=rng.choice([1.0, rng.uniform(0, 1)]))
        V, pol, it = solve(N=N, **par)
        bad = nonmonotone(pol, M)
        if bad:
            found += 1; print(f"trial {t}: non-monotone at {bad[:4]} params {({k: round(v, 3) for k, v in par.items()})}", flush=True)
    print("trials", trials, "with interior non-monotonicity:", found)
