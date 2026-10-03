"""A1 float screen: search for violations of display (1), line 1 (F-line), of Chen-Whitt:
E[W_n(F_u,G)^k] <= E[W_n(F,G)^k] <= E[W_n(F_0,G)^k], W_0=0, Lindley recursion, F in P_2(1,c2,[0,M]).
Random 3-point F (exact moment match via 3x3 solve), random 1-3 point G with mean rho.
Reports the largest relative violations found (float; must be confirmed exactly by exact.py)."""
import numpy as np, sys, json
def moment(Fx, Fp, Gx, Gp, n, ks):
    dx = (Gx[:, None] - Fx[None, :]).ravel(); dp = (Gp[:, None] * Fp[None, :]).ravel()
    wx = np.array([0.0]); wp = np.array([1.0]); out = {}
    for i in range(1, n + 1):
        wx = np.maximum((wx[:, None] + dx[None, :]).ravel(), 0.0); wp = (wp[:, None] * dp[None, :]).ravel()
        # merge (round) to control size
        r = np.round(wx, 12); u, inv = np.unique(r, return_inverse=True)
        wp = np.bincount(inv, weights=wp); wx = u
        out[i] = {k: float(wp @ wx ** k) for k in ks}
    return out
def F0(c2): return np.array([0.0, 1 + c2]), np.array([c2 / (1 + c2), 1 / (1 + c2)])
def Fu(c2, M): return np.array([1 - c2 / (M - 1), M]), np.array([(M - 1) ** 2 / (c2 + (M - 1) ** 2), c2 / (c2 + (M - 1) ** 2)])
def threept(xs, c2):
    A = np.array([[1, 1, 1], xs, xs ** 2], float); b = np.array([1, 1, 1 + c2])
    try: p = np.linalg.solve(A, b)
    except np.linalg.LinAlgError: return None
    return p if (p > 1e-9).all() else None
if __name__ == "__main__":
    seed = int(sys.argv[1]); trials = int(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    rng = np.random.default_rng(seed); ks = (2, 3, 4); best = []
    for t in range(trials):
        c2 = float(rng.choice([0.1, 0.25, 0.5, 1, 2, 4])); M = 1 + c2 + float(rng.choice([0.05, 0.3, 1, 3, 10]))
        p = None
        for _ in range(50):
            xs = np.sort(rng.uniform(0, M, 3))
            if rng.random() < 0.3: xs[0] = 0.0
            if rng.random() < 0.3: xs[2] = M
            p = threept(xs, c2)
            if p is not None: break
        if p is None: continue
        rho = float(rng.choice([0.3, 0.5, 0.7, 0.9, 0.95]))
        m = int(rng.integers(1, 4))
        if m == 1: Gx = np.array([rho]); Gp = np.array([1.0])
        else:
            Gx = np.sort(rng.uniform(0, rng.choice([2, 5, 10]) * rho, m)); w = rng.dirichlet(np.ones(m))
            # shift to mean rho by scaling
            s = rho / (w @ Gx); Gx = Gx * s; Gp = w
        R = moment(xs, p, Gx, Gp, N, ks); R0 = moment(*F0(c2), Gx, Gp, N, ks); Ru = moment(*Fu(c2, M), Gx, Gp, N, ks)
        for n in R:
            for k in ks:
                up = R[n][k] / R0[n][k] - 1 if R0[n][k] > 0 else 0
                lo = 1 - R[n][k] / Ru[n][k] if Ru[n][k] > 0 else (1.0 if R[n][k] < 0 else 0)
                for side, v in (("upper", up), ("lower", lo)):
                    if v > 1e-9:
                        best.append(dict(v=v, side=side, n=n, k=k, c2=c2, M=M, rho=rho, Fx=xs.tolist(), Fp=p.tolist(), Gx=Gx.tolist(), Gp=Gp.tolist()))
    best.sort(key=lambda d: -d["v"])
    with open(f"screen_all_seed{seed}_n{N}.jsonl", "w") as fh:
        for b in best: fh.write(json.dumps(b) + "\n")
    import collections; print("by (side,n,k):", dict(collections.Counter((b["side"], b["n"], b["k"]) for b in best)))
    print("violations(float, rel>1e-9):", len(best))
    for b in best[:15]: print(json.dumps(b))
