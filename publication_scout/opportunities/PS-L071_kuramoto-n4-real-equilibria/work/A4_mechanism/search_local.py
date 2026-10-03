"""Search (beta, pi) small integers such that all three local models have 5 real solutions (predict 20 real)."""
import sympy as sp, random, json, sys, itertools
from localmodel import *
models = {nm: local_model(nm)[1:] for nm in 'ABC'}
def counts(beta, piv):
    sub = {B[p]: beta[p] for p in pairs}; sub.update({PI[j]: piv[j] for j in range(3)})
    out = []
    for nm in 'ABC':
        Q, l = models[nm]
        out.append(count_local(Q.subs(sub), l.subs(sub)))
    return out
if __name__ == '__main__':
    rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
    R = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    hist = {}; found = []
    for it in range(int(sys.argv[3]) if len(sys.argv) > 3 else 3000):
        beta = {p: sp.Integer(rng.randint(-R, R)) for p in pairs}
        piv = [sp.Integer(rng.randint(-R, R)) for _ in range(3)]
        c = counts(beta, piv)
        if None in c: continue
        tot = 5 + sum(c); hist[tot] = hist.get(tot, 0) + 1
        if tot == 20 and len(found) < 20:
            found.append(({f'{p[0]}{p[1]}': int(beta[p]) for p in pairs}, [int(v) for v in piv], c))
    print('histogram of predicted totals (5 + sum local real counts):', dict(sorted(hist.items())))
    for f in found: print(json.dumps(f))
