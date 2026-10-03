"""A3: the ZC&C online-appendix 'general single-server scenario' design (supplement Table 1, Section A.4):
lam1 = 3, K2 = 1, corners lam2 in {0,1}, mu1, mu2 in {4,12}, b1, b2 in {0.1,3}, p in {0.25,1} (64 corners);
costs h1, h2, K1 ~ U[0.1, 3].  We draw NS cost samples per corner (seeded) and count parameter sets whose
average-cost optimal policy (float PI, block rule, box L) has a strict violation in [1,M]^2 (relative tolerance 1e-8).
Checkpoints: one JSON line per corner in the output file; a rerun skips corners already present."""
import sys, json, random, itertools, os
import numpy as np
sys.path.insert(0, "../A1_float_policy_iteration")
from mdp import solve, delta_grid

NS = int(sys.argv[1]); L = int(sys.argv[2]); M = int(sys.argv[3]); out = sys.argv[4]
shard = int(sys.argv[5]); nshard = int(sys.argv[6])
done = set()
if os.path.exists(out):
    for l in open(out):
        done.add(json.loads(l)["corner"])
corners = list(itertools.product([0, 1], [4, 12], [4, 12], [0.1, 3], [0.1, 3], [0.25, 1]))
for ci, (lam2, mu1, mu2, b1, b2, p) in enumerate(corners):
    if ci % nshard != shard or ci in done:
        continue
    rng = random.Random(1000 + ci)
    hits = []
    for s in range(NS):
        h1, h2, K1 = [round(rng.uniform(0.1, 3), 3) for _ in range(3)]
        par = dict(lam1=3, lam2=lam2, mu1=mu1, mu2=mu2, b1=b1, b2=b2, h1=h1, h2=h2, K1=K1, K2=1, p=p)
        r = solve(par, L)
        Dg = delta_grid(r)
        tol = 1e-8 * (1 + np.abs(r["w"]).max())
        v = []
        for a in range(1, M + 1):
            for b in range(1, M + 1):
                if Dg[a, b] < -tol and Dg[a + 1, b] > tol: v.append(("x1", a, b))
                if Dg[a, b] > tol and Dg[a, b + 1] < -tol: v.append(("x2", a, b))
        if v:
            hits.append(dict(h1=h1, h2=h2, K1=K1, v=v[:4]))
    rec = dict(corner=ci, lam2=lam2, mu1=mu1, mu2=mu2, b1=b1, b2=b2, p=p, NS=NS, L=L, M=M,
               n_hits=len(hits), hits=hits[:5])
    with open(out, "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    print(ci, (lam2, mu1, mu2, b1, b2, p), "hits", len(hits), "/", NS, flush=True)
