"""Smooth search for a second-order reversal in a general n-state chain (deterministic unit service):
maximise Delta/Var f = [A(c2)-A(c1)]/Var f over all off-diagonal rates (log-params), f, log c1 and
log(c2/c1 - 1). Start: directed cycle + small noise, f = cosine character with random phase. L-BFGS-B,
numerical gradient. float64 exploration only -> candidates must be certified (A2_certify).
Usage: python3 grad_search.py n1,n2,... restarts seed"""
import numpy as np, scipy.optimize as so, sys, json, time


def stat(Q):
    n = len(Q); A = np.vstack([Q.T, np.ones(n)]); b = np.zeros(n + 1); b[-1] = 1
    return np.linalg.lstsq(A, b, rcond=None)[0]


def Aval(Q, f, c):
    """A(c)-a^2/2 = sum_j beta_j (z-1+e^{-z})/z^2, z=-lambda_j c ; returns (value, Var f)."""
    pi = stat(Q); a = pi @ f; g = f - a
    lam, V = np.linalg.eig(Q); Vi = np.linalg.inv(V)
    beta = ((pi * g) @ V) * (Vi @ g); keep = np.abs(lam) > 1e-9; z = -lam[keep] * c
    return float((beta[keep] * (z - 1 + np.exp(-z)) / z ** 2).sum().real), float(pi @ (g * g))


def unpack(p, n):
    R = np.exp(np.clip(p[:n * n], -40, 6)).reshape(n, n); np.fill_diagonal(R, 0)
    Q = R - np.diag(R.sum(1)); f = p[n * n:n * n + n]
    c1 = np.exp(p[-2]); c2 = c1 * (1 + np.exp(p[-1])); return Q, f, c1, c2


def obj(p, n):
    Q, f, c1, c2 = unpack(p, n)
    try:
        A1, v = Aval(Q, f, c1); A2, _ = Aval(Q, f, c2)
    except Exception:
        return 1.0
    if not np.isfinite(A1 + A2) or v < 1e-9:
        return 1.0
    return -(A2 - A1) / v


if __name__ == "__main__":
    ns = [int(a) for a in sys.argv[1].split(',')]; restarts = int(sys.argv[2])
    rng = np.random.default_rng(int(sys.argv[3]))
    for n in ns:
        best = (np.inf, None); t0 = time.time()
        for t in range(restarts):
            L = np.full((n, n), -12.0) + rng.normal(0, 1, (n, n))
            for j in range(n):
                L[j, (j + 1) % n] = rng.normal(0, 0.05)
            th = 2 * np.pi / n; s = np.sin(th)
            c1 = 2 * np.pi / s * rng.uniform(0.9, 1.1)
            f = np.cos(th * np.arange(n) + rng.uniform(0, 2 * np.pi))
            p0 = np.concatenate([L.ravel(), f, [np.log(c1), np.log(0.5)]])
            r = so.minimize(obj, p0, args=(n,), method='L-BFGS-B', options={'maxiter': 3000, 'maxfun': 400000})
            print(f"  n={n} restart {t}: normalized Delta {-r.fun:.4e}", flush=True)
            if r.fun < best[0]:
                best = (r.fun, r.x)
        Q, f, c1, c2 = unpack(best[1], n); ev = np.linalg.eigvals(Q); ev = ev[np.abs(ev) > 1e-9]
        print(json.dumps({"n": n, "restarts": restarts, "best_normalized_Delta": -best[0], "c1": c1, "c2": c2,
                          "min_damping_ratio": float(min(-ev.real / np.maximum(np.abs(ev.imag), 1e-300))),
                          "secs": round(time.time() - t0, 1), "p": list(map(float, best[1]))}), flush=True)
