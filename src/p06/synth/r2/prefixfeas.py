#!/usr/bin/env python3
"""R2 probe: prefix-counting feasibility of first-conflict tail-swap programs.

Model (generalising Bettinelli's k = 2 map, research/P06_SYNTH_R2.md sec. 3):
  * a conflict predicate pi(X, t) on Magog X = (a, b, c) (F1 rows, 1-based t) and the first
    conflict K(X) = min{t : pi(X,t)}  (K = Kend if there is none);
  * the image Y = (x, y, z) keeps the *crossed* prefixes: x[1..K+ex] = c[1..K+ex],
    y[1..K+ey] = b[1..K+ey], z[1..K+ez] = a[1..K+ez]   (lengths clipped to [0, row length]).
Then for every kappa and every prefix pattern P (lengths kappa+e, clipped):
    #{X in Magog : K(X) >= kappa, prefix(X) = P}  <=  #{Y in Gog : prefix(Y) = P}      (*)
because the images of those X are distinct Gog objects with that prefix.  (*) is necessary
for any injective program of this form; it does not depend on how the tails are rewritten.

Predicate family:  pi(t) = P1(t) or P2(t+eps2) or P3(t)  with
  P1(t) = b_{t+1} > a_t + d1,  P2(t) = c_{t+1} > b_t + d2,  P3(t) = c_{t+al} > a_t + d3,
each part optionally disabled.  For k = 2 only P1 is used (x <- b, y <- a).
Usage: python3 prefixfeas.py K N1 N2 ...   (tests all combinations on the listed n in order,
passing survivors of each n to the next)
"""
import itertools
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import f1  # noqa: E402

OFF = None


def predicates(k):
    if k == 2:
        for d1 in (0, 1, 2):
            yield (d1, OFF, 0, OFF, 0)
        return
    for d1 in (0, 1, 2, OFF):
        for d2 in (0, 1, 2, OFF):
            for eps2 in ((-1, 0, 1) if d2 is not OFF else (0,)):
                for p3 in [(OFF, 0)] + [(d3, al) for al in (1, 2) for d3 in (0, 1, 2, 3)]:
                    yield (d1, d2, eps2, p3[0], p3[1])


def conflict(X, n, pred, kend):
    d1, d2, eps2, d3, al = pred
    a, b = X[0], X[1]
    c = X[2] if len(X) > 2 else ()
    for t in range(1, n + 1):
        if d1 is not OFF and t + 1 <= len(b) and b[t] > a[t - 1] + d1:
            return t
        if d2 is not OFF:
            u = t + eps2
            if 1 <= u and u + 1 <= len(c) and c[u] > b[u - 1] + d2:
                return t
        if d3 is not OFF and t + al <= len(c) and c[t + al - 1] > a[t - 1] + d3:
            return t
        if t >= kend:
            break
    return kend


def crossed_prefix(X, lens):
    # Magog X = (a,b,c) -> Gog-order rows (c,b,a); lens = lengths for Gog rows (x,y,z)
    k = len(X)
    return tuple(X[k - 1 - r][:max(0, lens[r])] for r in range(k))


def gog_prefix(Y, lens):
    return tuple(Y[r][:max(0, lens[r])] for r in range(len(Y)))


GCACHE = {}


def feasible(n, k, M, G, pred, offs, kend, Kcache):
    key = (pred, kend)
    Ks = Kcache.get(key)
    if Ks is None:
        Ks = [conflict(X, n, pred, kend) for X in M]
        Kcache[key] = Ks
    rowlen = [n - r for r in range(k)]
    worst = 0
    for kappa in range(kend, 0, -1):              # the largest prefixes are the most binding
        lens = tuple(min(rowlen[r], kappa + offs[r]) for r in range(k))
        cm = Counter(crossed_prefix(X, lens) for X, K in zip(M, Ks) if K >= kappa)
        if not cm:
            continue
        gk = (n, lens)
        cg = GCACHE.get(gk)
        if cg is None:
            cg = Counter(gog_prefix(Y, lens) for Y in G)
            GCACHE[gk] = cg
        for p, v in cm.items():
            d = v - cg.get(p, 0)
            if d > worst:
                worst = d
        if worst > 0:
            return False, worst
    return True, 0


def dominated(c, others):
    """c = (pred, offs, dk) is dominated if another passing candidate with the same predicate
    preserves prefixes at least as long everywhere (and is different)."""
    pred, offs, dk = c
    for o in others:
        if o is c or o[0] != pred:
            continue
        if o[2] >= dk and all(x >= y for x, y in zip(o[1], offs)) and (o[2], o[1]) != (dk, offs):
            return True
    return False


def main():
    import json
    k = int(sys.argv[1])
    ns = [int(v) for v in sys.argv[2:] if not v.startswith("--")]
    out = [v for v in sys.argv[2:] if v.startswith("--out=")]
    cands = []
    rng = (-2, -1, 0, 1)
    for pred in predicates(k):
        for offs in itertools.product(rng, repeat=k):
            for dk in (-4, -3, -2, -1, 0):
                cands.append((pred, offs, dk))
    print(f"k={k}: {len(cands)} (predicate, offsets, Kend) combinations", flush=True)
    log = {"k": k, "stages": []}
    for idx, n in enumerate(ns):
        M = list(f1.gen_f1(n, k, 'M'))
        G = list(f1.gen_f1(n, k, 'G'))
        Kcache = {}
        if idx >= 2:
            # from the third n on, test only Pareto-maximal survivors (monotonicity of (*))
            cands = [c for c in cands if not dominated(c, cands)]
        surv = []
        for pred, offs, dk in cands:
            kend = n + dk
            if kend < 1:
                continue
            ok, _ = feasible(n, k, M, G, pred, offs, kend, Kcache)
            if ok:
                surv.append((pred, offs, dk))
        print(f"n={n}: {len(surv)} of {len(cands)} tested pass (*)", flush=True)
        log["stages"].append({"n": n, "tested": len(cands), "pass": len(surv)})
        cands = surv
    maximal = [c for c in cands if not dominated(c, cands)]
    log["maximal"] = [list(map(lambda v: list(v) if isinstance(v, tuple) else v, c)) for c in maximal]
    for pred, offs, dk in sorted(maximal, key=lambda c: -(sum(c[1]) + len(c[1]) * c[2])):
        print("  pred(d1,d2,eps2,d3,al)=", pred, " offsets(x,y,z)=", offs, " Kend=n%+d" % dk)
    if out:
        with open(out[0].split("=", 1)[1], "w") as f:
            json.dump(log, f, indent=0)


if __name__ == "__main__":
    main()


def frontier(k, ns, preds, erange=(-2, -1, 0, 1), dks=(-4, -3, -2, -1, 0)):
    """Exact maximal feasible (offsets, dk) for each predicate, feasibility required at every n
    in ns.  Uses monotonicity: shorter preserved prefixes (smaller offsets / Kend) only make (*)
    easier, so the feasible set is a down-set."""
    data = {n: (list(f1.gen_f1(n, k, 'M')), list(f1.gen_f1(n, k, 'G'))) for n in ns}
    out = {}
    for pred in preds:
        Kc = {n: {} for n in ns}
        feas, infeas = [], []
        combos = sorted(itertools.product(itertools.product(erange, repeat=k), dks),
                        key=lambda c: -(sum(c[0]) + k * c[1]))
        ntest = 0

        def le(c1, c2):
            return c1[1] <= c2[1] and all(x <= y for x, y in zip(c1[0], c2[0]))
        for c in combos:
            if any(le(c, f) for f in feas):
                continue                      # dominated by a feasible combo: feasible
            if any(le(g, c) for g in infeas):
                continue                      # dominates an infeasible combo: infeasible
            ok = True
            for n in ns:
                kend = n + c[1]
                if kend < 1:
                    ok = False
                    break
                ntest += 1
                if not feasible(n, k, data[n][0], data[n][1], pred, c[0], kend, Kc[n])[0]:
                    ok = False
                    break
            (feas if ok else infeas).append(c)
        maximal = [c for c in feas if not any(le(c, f) and c != f for f in feas)]
        out[pred] = maximal
        print("pred", pred, "maximal feasible (offsets x,y,z ; Kend=n+dk):",
              [(c[0], c[1]) for c in maximal], " tests", ntest, flush=True)
    return out
