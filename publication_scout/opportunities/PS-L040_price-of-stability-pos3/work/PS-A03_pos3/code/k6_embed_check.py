#!/usr/bin/env python3
"""Sanity check of the K6 machinery: the 8-edge K5 pattern (value 1.57375 at margin 1e-5) embedded in K6 (vertex 5 a
Steiner vertex) must be found by FastBnB for N = direct edges, O = {02, 03, 13, 24}."""
import sys, time, itertools, json
import numpy as np
sys.path.insert(0, '.')
from engine import Game, polish
from fastroot import FastRoot, FastBnB
g = Game(6, list(itertools.combinations(range(6), 2)), [(0, 1), (2, 3), (4, 1)])
eidx = {e: i for i, e in enumerate(g.E)}
mask = sum(1 << eidx[e] for e in [(0, 2), (0, 3), (1, 3), (2, 4)])
O = int(np.nonzero(g.Uuniq == mask)[0][0])
dm = [sum(1 << eidx[e] for e in [(0, 1)]), sum(1 << eidx[e] for e in [(2, 3)]), sum(1 << eidx[e] for e in [(1, 4)])]
a = [int(np.nonzero(g.pmask[i] == dm[i])[0][0]) for i in range(3)]
N = a[0] * g.S[1] * g.S[2] + a[1] * g.S[2] + a[2]
fr = FastRoot(g, N)
t0 = time.time()
b = FastBnB(fr, O, 1.57, node_limit=int(sys.argv[1]) if len(sys.argv) > 1 else 20000, time_limit=300)
v, x = b.run()
res = {'N': N, 'O': O, 'nodes': b.nodes, 'exhausted': b.exhausted, 'time_s': round(time.time() - t0, 1),
       'value': None if x is None else v}
if x is not None:
    xp, vp = polish(g, x)
    res['polished'] = vp
    res['x'] = [float(t) for t in xp]
print(json.dumps(res))
