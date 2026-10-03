"""Float search for N-vortex relative equilibria by two methods that are NOT multistart Newton:
  (A) gradient flow (L-BFGS minimisation) of the unconstrained invariant function F  -> local minima
  (B) eigenvector following (mode-partitioned, trust-region) targeting Morse index k = 1..2N-4
      from random starts -> saddles of prescribed index.
Results are written as JSON (raw hits + classes).  Not a completeness proof.
Usage: python3 search.py N n_min n_ef_per_index seed
"""
import os, sys, json, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.optimize import minimize
from multiprocessing import Pool
from core import *

def random_start(rng, N):
    kind = rng.integers(3)
    if kind == 0:
        P = rng.normal(size=(N, 2))
    elif kind == 1:
        r = np.sqrt(rng.uniform(size=N)); t = rng.uniform(0, 2 * np.pi, N)
        P = np.column_stack([r * np.cos(t), r * np.sin(t)])
    else:  # near-collinear starts, to give the collinear branch a fair chance
        P = np.column_stack([rng.normal(size=N), 0.05 * rng.normal(size=N)])
    return normalise(P.ravel(), N)

def gradnorm(x, N):
    return np.linalg.norm(gradF_np(normalise(x, N), N))

def run_min(args):
    N, seed = args
    rng = np.random.default_rng(seed)
    x0 = random_start(rng, N)
    res = minimize(F_np, x0, args=(N,), jac=gradF_np, method="L-BFGS-B",
                   options=dict(maxiter=5000, gtol=1e-13, ftol=1e-16))
    x = normalise(res.x, N)
    # short eigenvector-following polish with target index 0 (a pure descent-type step)
    x, ok, it = ef(x, N, 0, maxit=60)
    return dict(method="min", seed=seed, ok=bool(ok), x=x.tolist(), g=gradnorm(x, N))

def ef(x, N, k, maxit=500, trust=0.3, delta=1e-3):
    n = 2 * N
    for it in range(maxit):
        x = normalise(x, N)
        g = gradF_np(x, N)
        if np.linalg.norm(g) < 1e-12:
            return x, True, it
        Hm = hessF_np(x, N)
        G = sym_generators(x, N)
        Qo, _ = np.linalg.qr(G)
        U, s, Vt = np.linalg.svd(np.eye(n) - Qo @ Qo.T)
        Bc = U[:, :n - 4]
        b, V = np.linalg.eigh(Bc.T @ Hm @ Bc)
        gi = V.T @ (Bc.T @ g)
        h = np.maximum(np.abs(b), delta)
        h[:k] *= -1
        st = -gi / h
        nr = np.linalg.norm(st)
        if nr > trust:
            st *= trust / nr
        x = x + Bc @ (V @ st)
        # reject collisions
        P = x.reshape(N, 2)
        dmin = min(np.linalg.norm(P[i] - P[j]) for i in range(N) for j in range(i + 1, N))
        if dmin < 1e-4:
            return x, False, it
    x = normalise(x, N)
    return x, np.linalg.norm(gradF_np(x, N)) < 1e-12, maxit

def run_ef(args):
    N, k, seed = args
    rng = np.random.default_rng(10**6 * (k + 1) + seed)
    x0 = random_start(rng, N)
    x, ok, it = ef(x0, N, k)
    return dict(method="ef%d" % k, seed=seed, ok=bool(ok), x=x.tolist(), g=gradnorm(x, N))

def classify(hits, N):
    classes = []
    for h in hits:
        if not h["ok"]:
            continue
        x = np.array(h["x"])
        P = x.reshape(N, 2)
        # residual of normalised equations must be tiny
        if np.linalg.norm(residual_np(x, N)) > 1e-9:
            h["ok"] = False
            continue
        D = delta_np(x, N)
        found = None
        for c in classes:
            if abs(c["delta"] - D) < 1e-6 * max(1, D):
                if procrustes_match(np.array(c["x"]).reshape(N, 2), P, True) < 1e-6:
                    found = c; break
        if found is None:
            idx, ev = morse_index_float(x, N)
            found = dict(x=x.tolist(), delta=D, index=idx, shape_hess_eigs=ev.tolist(), hits={})
            classes.append(found)
        found["hits"][h["method"]] = found["hits"].get(h["method"], 0) + 1
    classes.sort(key=lambda c: -c["delta"])
    return classes

if __name__ == "__main__":
    N = int(sys.argv[1]); nmin = int(sys.argv[2]); nef = int(sys.argv[3]); seed0 = int(sys.argv[4])
    out = "search_N%d.json" % N
    t0 = time.time()
    jobs_min = [(N, seed0 + s) for s in range(nmin)]
    jobs_ef = [(N, k, seed0 + s) for k in range(1, 2 * N - 3) for s in range(nef)]
    with Pool(2) as pool:
        hits = pool.map(run_min, jobs_min, chunksize=20)
        hits += pool.map(run_ef, jobs_ef, chunksize=20)
    classes = classify(hits, N)
    nok = sum(h["ok"] for h in hits)
    summary = dict(N=N, starts=len(hits), converged=nok, n_classes=len(classes),
                   seconds=time.time() - t0,
                   per_method_converged={m: sum(1 for h in hits if h["method"] == m and h["ok"])
                                         for m in sorted(set(h["method"] for h in hits))},
                   per_method_starts={m: sum(1 for h in hits if h["method"] == m)
                                      for m in sorted(set(h["method"] for h in hits))},
                   classes=classes)
    json.dump(summary, open(out, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("N=%d starts=%d converged=%d classes=%d time=%.1fs" % (N, len(hits), nok, len(classes), time.time() - t0))
    for c in classes:
        P = np.array(c["x"]).reshape(N, 2)
        print("  Delta=%.12f  index=%d  symorder=%d  hits=%s" % (c["delta"], c["index"],
              symmetry_order(P), c["hits"]))
        print("     shape-Hessian eigs:", np.round(c["shape_hess_eigs"], 6).tolist())
    assert len(hits) == nmin + nef * (2 * N - 4)
    print("CHECKED %d starts" % len(hits))
