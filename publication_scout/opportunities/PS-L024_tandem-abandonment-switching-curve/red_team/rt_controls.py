"""Red-team negative/positive controls for the replicator (rt_replicate.py)."""
import json
from rt_replicate import *
cases = json.load(open('../work/A2_exact_certification/cases.json'))
P = par_of(cases['C1']['par'])
res = []
def optimal(m, pol, f):
    return all(qval(m, s, pol[k], f) <= min(qval(m, s, 1, f), qval(m, s, 2, f)) for k, s in enumerate(m.S))
r = run('C1', P, 'block', 14, None); m, f, pol = r['m'], r['f'], list(r['pol'])
res.append(('positive: C1 avg optimal policy passes optimality check', optimal(m, pol, f)))
# N1: flip action at (1,1) -> re-evaluate exactly -> must fail optimality (unique optimum)
for st in ((1, 1), (2, 1)):
    p2 = list(pol); k = m.idx[st]; p2[k] = 3 - p2[k]
    g2, f2 = evaluate(m, p2, None)
    res.append((f'N: policy flipped at {st} must be non-optimal (g2>g)', (not optimal(m, p2, f2)) and g2 > r['g']))
# N2: perturb value at (1,1) by 1e-9 -> evaluation equation must fail
f3 = list(f); f3[m.idx[(1, 1)]] += F(1, 10**9)
s = (1, 1); k = m.idx[s]
resid = m.cost(s) + qval(m, s, pol[k], f3) - evaluate(m, pol, None)[0]
res.append(('N: perturbed w(1,1) breaks evaluation equation', resid != 0))
# N3: violation detector on a policy-monotone baseline (Thm 4.5/4.6 instances) reports none -> checked in rt_block_L14.out
# N4: wrong-sign mutation: claim for C1 is 'x1'@(1,1); the x2-half must NOT be violated at (1,1)
d11, d21, d12 = delta(m, (1, 1), f), delta(m, (2, 1), f), delta(m, (1, 2), f)
res.append(('N: C1 x2-half claim at (1,1) is rejected', not (d11 > 0 > d12)))
# (A model-reading probe is unnecessary: the T operator printed on p. 836 fixes the reading verbatim.)
res.append(('positive: Delta values', (round(float(d11), 4), round(float(d21), 4))))
for name, ok in res: print(('PASS' if ok is True else ok), '-', name)
