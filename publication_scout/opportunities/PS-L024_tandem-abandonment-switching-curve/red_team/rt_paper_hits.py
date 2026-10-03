"""Red-team float re-check of the stored paper-design hits (F05) with an independent float average-cost policy
iteration (numpy dense, block rule L=30). Design: lam1=3, K2=1, corner values from paper_design.jsonl (data only)."""
import json, numpy as np
from fractions import Fraction as F
from rt_replicate import Model
def avg_pi(m):
    n = len(m.S); c = np.array([float(m.cost(s)) for s in m.S])
    G = {}
    for act in (1, 2):
        Q = np.zeros((n, n))
        for k, s in enumerate(m.S):
            for q, t in m.trans(s, act): Q[k, m.idx[t]] += float(q); Q[k, k] -= float(q)
        G[act] = Q
    pol = np.array([1 if s[0] > 0 else 2 for s in m.S])
    for it in range(60):
        Q = np.where(pol[:, None] == 1, G[1], G[2])
        A = -Q.copy(); A[:, 0] = 1.0           # unknowns: g in column 0 (w(0,0)=0)
        x = np.linalg.solve(A, c); g = x[0]; w = x.copy(); w[0] = 0
        q1, q2 = G[1] @ w, G[2] @ w
        new = np.where(q1 < q2 - 1e-10, 1, np.where(q2 < q1 - 1e-10, 2, pol))
        if (new == pol).all(): return g, w, q1 - q2
        pol = new
    raise RuntimeError
L = 30; tot = 0; ok = 0; bad = []
for line in open('../work/A3_sweep/paper_design.jsonl'):
    d = json.loads(line)
    for h in d['hits']:
        P = dict(lam1=F(3), lam2=F(d['lam2']), mu1=F(d['mu1']), mu2=F(d['mu2']), b1=F(str(d['b1'])), b2=F(str(d['b2'])),
                 h1=F(str(h['h1'])), h2=F(str(h['h2'])), K1=F(str(h['K1'])), K2=F(1), p=F(str(d['p'])))
        m = Model(P, 'block', L); g, w, D = avg_pi(m)
        for half, i, j in h['v'][:1]:
            nxt = (i + 1, j) if half == 'x1' else (i, j + 1)
            d0, d1 = D[m.idx[(i, j)]], D[m.idx[nxt]]
            good = (d0 < 0 < d1) if half == 'x1' else (d0 > 0 > d1)
            tot += 1; ok += good
            if not good: bad.append((d['corner'], h, d0, d1))
print(f'stored hits re-checked: {ok}/{tot} reproduce the first stored strict violation (float, block L={L})')
for b in bad: print('NOT reproduced:', b)
