"""Non-rigorous multistart search for planar equal-mass CCs + arb Krawczyk
certification of each class found.  This certifies EXISTENCE (and local
uniqueness up to rotation) of each listed class; it does NOT certify that the
list is complete.

usage: python3 multistart.py n n_starts seed outprefix
"""
import sys, json, time
import numpy as np
from cc_core import F, dF, newton_aug, P_invariant, reflection_axes
from krawczyk_arb import krawczyk_certify


def damped_newton(q, iters=200):
    n = len(q)
    for _ in range(iters):
        f = F(q).ravel()
        nf = np.linalg.norm(f)
        if not np.isfinite(nf):
            return None
        if nf < 1e-11:
            return q
        J = dF(q)
        step = np.linalg.lstsq(J, -f, rcond=1e-12)[0]
        t = 1.0
        while t > 1e-4:
            qn = q + t * step.reshape(n, 2)
            fn = np.linalg.norm(F(qn).ravel())
            if np.isfinite(fn) and fn < (1 - 1e-4 * t) * nf:
                break
            t *= 0.5
        else:
            return None
        q = qn
        if np.abs(q).max() > 20:
            return None
    return q if np.linalg.norm(F(q)) < 1e-9 else None


def canon(q):
    c = q.mean(0)
    qc = q - c
    D = np.linalg.norm(qc[:, None] - qc[None], axis=-1)
    return np.sort(D[np.triu_indices(len(q), 1)])


def main():
    n, ns, seed, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    rng = np.random.default_rng(seed)
    classes = []   # list of dicts
    t0 = time.time()
    hits = 0
    scale = (n / 2.0) ** (1 / 3.0)
    for s in range(ns):
        q = rng.uniform(-1, 1, size=(n, 2)) * scale
        q = damped_newton(q)
        if q is None:
            continue
        q = q - q.mean(0)
        q2 = newton_aug(q)
        if q2 is None:
            continue
        hits += 1
        key = canon(q2)
        for c in classes:
            if np.max(np.abs(c["key"] - key)) < 1e-6:
                c["hits"] += 1
                break
        else:
            classes.append({"key": key, "q": q2, "hits": 1, "first": s})
    res = []
    for c in sorted(classes, key=lambda c: -P_invariant(c["q"])):
        ok, w = krawczyk_certify(c["q"], rad=1e-9)
        if not ok:
            ok, w = krawczyk_certify(c["q"], rad=1e-7)
        res.append({"P": P_invariant(c["q"]), "krawczyk_ok": ok, "K_over_rad": w,
                    "axes": reflection_axes(c["q"]), "hits": c["hits"], "first_start": c["first"],
                    "q": c["q"].tolist()})
    summ = {"n": n, "starts": ns, "seed": seed, "converged": hits, "classes": len(res),
            "certified": sum(r["krawczyk_ok"] for r in res),
            "symmetric": sum(r["axes"] > 0 for r in res), "seconds": time.time() - t0}
    json.dump({"summary": summ, "classes": res}, open(out + ".json", "w"), indent=1)
    with open(out + ".txt", "w") as f:
        f.write(json.dumps(summ) + "\n")
        for r in res:
            f.write("P=%.9f krawczyk=%s K/rad=%.3g axes=%d hits=%d first=%d\n" % (
                r["P"], r["krawczyk_ok"], r["K_over_rad"], r["axes"], r["hits"], r["first_start"]))
        f.write("checked objects (classes Krawczyk-tested): %d\n" % len(res))
    print(open(out + ".txt").read())


if __name__ == "__main__":
    main()
