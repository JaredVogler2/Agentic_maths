import json, sys
from fractions import Fraction as F
exec(open('rt_paper_hits.py').read().split('L = 30')[0])
d = json.loads(open('../work/A3_sweep/paper_design.jsonl').read().splitlines()[33]); assert d['corner'] == 33
h = d['hits'][[x['h1'] for x in d['hits']].index(1.502)]
P = dict(lam1=F(3), lam2=F(d['lam2']), mu1=F(d['mu1']), mu2=F(d['mu2']), b1=F(str(d['b1'])), b2=F(str(d['b2'])),
         h1=F(str(h['h1'])), h2=F(str(h['h2'])), K1=F(str(h['K1'])), K2=F(1), p=F(str(d['p'])))
for L in (30, 40, 50, 60):
    m = Model(P, 'block', L); g, w, D = avg_pi(m)
    print(L, 'g=%.8f' % g, ' '.join(f'D{s}={D[m.idx[s]]:+.5f}' for s in [(1,2),(2,2),(1,3),(1,4),(2,1),(3,1)]), flush=True)
