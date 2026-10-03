#!/usr/bin/env python3
"""Cross-validation of the exhaustive K5 run for the P3+K2 structure (results/exhaustive_K5_P3+K2.jsonl, FastBnB):
every canonical pattern whose root LP value exceeds tau is re-run with the independent scipy/HiGHS branch and bound of
engine.BnB (cold-started LPs), and the resulting leaf values are compared with the FastBnB run.
Usage: python3 validate_k5_p3k2.py <out.json>"""
import sys
import json
import time
import itertools

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from engine import Game, BnB, polish  # noqa: E402
from fastroot import FastRoot  # noqa: E402
from exhaustive_bnb import symmetry_group  # noqa: E402

tau = 1.5737
g = Game(5, list(itertools.combinations(range(5), 2)), [(0, 1), (2, 3), (4, 1)])
group = symmetry_group(g)
S1, S2, S3 = g.S


def image(N, el):
    pi, pmap, umap = el
    a = g.unflat(N)
    img = [0, 0, 0]
    for i in range(3):
        img[pi[i]] = int(pmap[i][a[i]])
    return img[0] * S2 * S3 + img[1] * S3 + img[2]


t0 = time.time()
surv = []
npat = 0
for N in range(g.nprof):
    imgs = [(image(N, el), el) for el in group]
    if any(N2 < N for N2, _ in imgs):
        continue
    stab = [el for N2, el in imgs if N2 == N]
    fr = None
    for O in g.minimal:
        O = int(O)
        if g.prof2U[N] == O or any(int(el[2][O]) < O for el in stab):
            continue
        npat += 1
        if fr is None:
            fr = FastRoot(g, N)
        v, x = fr.root(O)
        if v is not None and v > tau + 1e-9:
            surv.append((N, O, v))
t1 = time.time()
res = []
for N, O, v in surv:
    b = BnB(g, N, O, incumbent=tau, node_limit=50000, time_limit=120)
    val, x = b.run()
    rec = {'N': N, 'O': O, 'root': v, 'nodes': b.nodes, 'exhausted': b.exhausted, 'leaf': None}
    if x is not None:
        xp, vp = polish(g, x)
        rec['leaf'] = vp
    res.append(rec)
out = {'canonical_patterns': npat, 'root_survivors': len(surv), 'root_s': round(t1 - t0, 1),
       'bnb_s': round(time.time() - t1, 1), 'not_exhausted': sum(1 for r in res if not r['exhausted']),
       'leaves': [(r['N'], r['O'], r['leaf']) for r in res if r['leaf'] is not None], 'runs': res}
json.dump(out, open(sys.argv[1], 'w'), indent=1)
print({k: v for k, v in out.items() if k != 'runs'})
