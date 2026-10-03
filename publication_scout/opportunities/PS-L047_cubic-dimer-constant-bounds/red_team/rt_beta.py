#!/usr/bin/env python3
"""Red-team (wave 2) independent computation of beta~(a,b) = rho(B~(a,b)).
Written from the definition in FP 2005 (B~[S,T] = [S cap T = 0] * #PM(T(a,b) minus (S u T))), NOT from torus_rho.c.
Algorithm: Lanczos (scipy eigsh) per invariant class on a numpy reshape-view subset-convolution matvec
  z[W] = sum_{T subset W} x_T PM(W\\T)  (one pass per torus edge, multiedges kept),  (B~x)_S = z[V\\S].
Certification: exact integer Collatz-Wielandt in C (__int128), see rt_cert.c.
Usage: rt_beta.py a b  -> writes vec_a_b.u64 (per-class integer vectors) and calls rt_cert."""
import sys, numpy as np, subprocess, os
from scipy.sparse.linalg import eigsh, LinearOperator

def torus_edges(a, b):
    idx = lambda i, j: i * b + j
    E = []
    if a >= 2:
        for i in range(a):
            for j in range(b): E.append((idx(i, j), idx((i + 1) % a, j)))
    if b >= 2:
        for i in range(a):
            for j in range(b): E.append((idx(i, j), idx(i, (j + 1) % b)))
    return E  # a==2 gives each vertical pair twice (T(2) = 2-cycle with two parallel edges)

def make_matvec(n, E, simple=False):
    if simple: E = sorted(set(tuple(sorted(e)) for e in E))
    shapes = []
    for (u, v) in E:
        lo, hi = min(u, v), max(u, v)
        shapes.append((2 ** (n - 1 - hi), 2, 2 ** (hi - lo - 1), 2, 2 ** lo))
    def mv(x):
        z = np.array(x, dtype=np.float64).ravel().copy()
        for sh in shapes:
            z4 = z.reshape(sh)
            z4[:, 1, :, 1, :] += z4[:, 0, :, 0, :]
        return z[::-1].copy()
    return mv, E

def classes(a, b):
    n = a * b
    S = np.arange(2 ** n, dtype=np.int64)
    pc = np.zeros(2 ** n, dtype=np.int64); d = np.zeros(2 ** n, dtype=np.int64)
    for i in range(a):
        for j in range(b):
            bit = (S >> (i * b + j)) & 1
            pc += bit; d += bit if (i + j) % 2 == 0 else -bit
    if a % 2 == 0 and b % 2 == 0: return np.abs(d)
    if n % 2 == 1: return np.zeros(2 ** n, dtype=np.int64)
    return pc % 2

if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    simple = len(sys.argv) > 3 and sys.argv[3] == "simple"
    n = a * b; N = 2 ** n
    mv, E = make_matvec(n, torus_edges(a, b), simple)
    cl = classes(a, b)
    X = np.zeros(N); best = (-1, None); masks = {}
    def solve(c, tol):
        m = (cl == c).astype(np.float64); sz = int(m.sum())
        if sz <= 2:
            ids = np.nonzero(m)[0]; M = np.zeros((sz, sz))
            for k, s in enumerate(ids):
                e = np.zeros(N); e[s] = 1; r = mv(e); M[:, k] = r[ids]
            w, V = np.linalg.eigh(M); vec = np.zeros(N); vec[ids] = np.abs(V[:, -1]); return w[-1], vec, sz
        op = LinearOperator((N, N), matvec=lambda x: m * mv(m * x), dtype=np.float64)
        w, V = eigsh(op, k=1, which='LA', v0=m.copy(), ncv=min(16, sz), tol=tol, maxiter=20000)
        vec = V[:, 0] * m
        if vec.sum() < 0: vec = -vec
        assert np.abs(mv(m) * (1 - m)).max() == 0.0, "class not invariant"
        return w[0], vec, sz
    for c in np.unique(cl):
        lam, vec, sz = solve(c, 1e-7)
        X += vec / np.abs(vec).max()
        print(f"class {c}: size {sz} lambda~{lam:.15g}", flush=True)
        if lam > best[0]: best = (lam, c)
    lam, vec, sz = solve(best[1], 0)   # machine-precision refine of the Perron class
    X = np.where(cl == best[1], vec / np.abs(vec).max(), X); best = (lam, best[1])
    print(f"float estimate beta~({a},{b}) = {best[0]:.15g} (class {best[1]}), log = {np.log(best[0]):.12f}")
    # integer vectors: full positive vector for upper bound; best class only for lower bound
    def dump(vec, fn):
        mant, ex = np.frexp(vec)            # vec = mant * 2^ex, 0.5 <= mant < 1 : exact integer mantissa * 2^(ex-53)
        mi = np.ldexp(mant, 53).astype(np.int64); ei = (ex - 53).astype(np.int32)
        with open(fn, "wb") as f: mi.tofile(f); ei.tofile(f)
    # polish: shifted power steps (B + lam I) keep every component positive and settle sub-dominant blocks
    # (the classes may split further into invariant sub-blocks; symmetric => block diagonal)
    Xa = np.abs(X); Xa = np.where(Xa > 0, Xa, Xa[Xa > 0].min())
    nit = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    for it in range(nit):   # componentwise relative accuracy: sums of positive terms only
        Y = mv(Xa) + 0.5 * best[0] * Xa; Xa = Y / Y.max()
    Xu = Xa                                                # strictly positive everywhere
    r = mv(Xa) / Xa
    supp = (cl == best[1]) & (r > best[0] * (1 - 1e-5))  # Perron sub-block of the best class
    Xl = np.where(supp, Xa, 0.0)
    print(f"polish: {nit} steps; max ratio {r.max():.15g}; min ratio on lower support {r[supp].min():.15g}; support {int(supp.sum())}/{int((cl==best[1]).sum())}")
    tag = f"{a}_{b}" + ("_simple" if simple else "")
    dump(Xu, f"/tmp/claude-0/rt_u_{tag}.u64"); dump(Xl, f"/tmp/claude-0/rt_l_{tag}.u64")
    del X
    out = subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)), "rt_cert"), str(a), str(b),
                          f"/tmp/claude-0/rt_u_{tag}.u64", f"/tmp/claude-0/rt_l_{tag}.u64", "1" if simple else "0"],
                         capture_output=True, text=True)
    print(out.stdout.strip()); print(out.stderr.strip(), file=sys.stderr)
    os.remove(f"/tmp/claude-0/rt_u_{tag}.u64"); os.remove(f"/tmp/claude-0/rt_l_{tag}.u64")
