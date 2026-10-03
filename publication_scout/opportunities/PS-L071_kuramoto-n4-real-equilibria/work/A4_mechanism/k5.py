"""K5 probe (numerical screening, NOT a certificate): count real equilibria of
F_i = sum_k b_ik sin(th_i - th_k) - P_i, i=1..4, th_5 = 0, by vectorised many-start damped Newton on the real torus
with deduplication.  Gives a LOWER estimate of the real count (no completeness check).  BB bound C(8,4) = 70."""
import numpy as np, sys, json, itertools
n = 5
PAIRS = list(itertools.combinations(range(n), 2))
def Bmat(bvec):
    Bm = np.zeros((n, n))
    for (i, k), v in zip(PAIRS, bvec): Bm[i, k] = Bm[k, i] = v
    return Bm
def solve_real(bvec, P, nstart=4000, iters=60, rng=None):
    rng = rng or np.random.default_rng(0)
    Bm = Bmat(bvec); P = np.asarray(P, float)
    th = rng.uniform(-np.pi, np.pi, size=(nstart, n - 1))
    for it in range(iters):
        T = np.concatenate([th, np.zeros((nstart, 1))], 1)
        D = T[:, :, None] - T[:, None, :]
        F = (Bm[None] * np.sin(D)).sum(2)[:, :n-1] - P
        C = Bm[None] * np.cos(D)
        J = -C[:, :n-1, :n-1].copy()
        idx = np.arange(n - 1)
        J[:, idx, idx] = C[:, :n-1, :].sum(2)[:, :n-1] - C[:, idx, idx]
        try: step = np.linalg.solve(J, F[..., None])[..., 0]
        except np.linalg.LinAlgError:
            step = np.linalg.lstsq(J[0], F[0], rcond=None)[0][None] * 0
        nrm = np.linalg.norm(step, axis=1, keepdims=True)
        th = th - step * np.minimum(1, 0.5 / np.maximum(nrm, 1e-300))
        th = (th + np.pi) % (2 * np.pi) - np.pi
    T = np.concatenate([th, np.zeros((nstart, 1))], 1)
    D = T[:, :, None] - T[:, None, :]
    F = (Bm[None] * np.sin(D)).sum(2)[:, :n-1] - P
    ok = np.abs(F).max(1) < 1e-10 * max(1, np.abs(bvec).max())
    sols = []
    for t in th[ok]:
        if all(np.abs(np.angle(np.exp(1j * (t - s)))).max() > 1e-6 for s in sols): sols.append(t)
    return np.array(sols)
if __name__ == '__main__':
    rng = np.random.default_rng(1)
    for name, b, P in [('uniform+tiny', 1 + 1e-3 * rng.normal(size=10), 1e-3 * rng.normal(size=4)),
                       ('random gaussian', rng.normal(size=10), 0.1 * rng.normal(size=4))]:
        s = solve_real(b, P, rng=rng)
        print(name, 'real found:', len(s))
