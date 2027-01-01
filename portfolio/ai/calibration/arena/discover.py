"""Optional certificate search by cut generation. Only the search uses SciPy."""
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linprog
from flow import Graph, BASE


def solve(M, rhs):
    """Small rational square system via row elimination."""
    a = [list(map(F,row))+[F(y)] for row,y in zip(M,rhs)]
    n = len(a)
    assert n and all(len(r)==n+1 for r in a)
    for i in range(n):
        k = next(j for j in range(i,n) if a[j][i])
        a[i],a[k] = a[k],a[i]
        a[i] = [v/a[i][i] for v in a[i]]
        for j in range(n):
            if j!=i and a[j][i]:
                a[j] = [w-a[j][i]*v for v,w in zip(a[i],a[j])]
    return [r[-1] for r in a]


def master(g, q):
    # Choose a fixed mixture. Separate by an exact max-flow oracle.
    ss = [frozenset()]
    while True:
        cuts = [g.row(s,q) for s in ss]
        r = linprog([0]*g.J+[1], A_ub=np.array([list(d)+[-1] for d in cuts], float),
                    b_ub=np.zeros(len(ss)), A_eq=[[1]*g.J+[0]], b_eq=[1],
                    bounds=[(0,None)]*g.J+[(None,None)], method='highs-ds')
        assert r.success
        judges = [i for i,w in enumerate(r.x[:-1]) if w>1e-9]
        active = [i for i,w in enumerate(r.ineqlin.marginals) if w < -1e-9]
        k = len(judges)
        # An exposed nondegenerate equilibrium yields two small linear systems.
        if len(active)==k:
            A = [[cuts[i][j] for j in judges]+[-1] for i in active]+[[1]*k+[0]]
            weights = solve(A,[0]*k+[1])[:-1]
            mix = dict(zip(judges, weights))
        else:
            mix = {j:F(float(r.x[j])).limit_denominator(10**6) for j in judges}
            mix[judges[0]] += 1-sum(mix.values())
        value, new = g.fixed(mix,q)
        if new in ss or value <= r.fun+1e-8:
            if not value:
                return mix, [(F(1),frozenset())]
            assert len(active)==k, (value, mix, active)
            B = [[cuts[i][j] for i in active]+[-1] for j in judges]+[[1]*k+[0]]
            dual = solve(B,[0]*k+[1])[:-1]
            cert = list(zip(dual,[ss[i] for i in active]))
            assert value == g.test_mix(q, mix, cert)
            return mix, cert
        ss.append(new)


def run():
    import json
    result = {}
    for size in ('100k','140k'):
        for rule, minimum in [('ties',0), ('raw',0), ('direction',0), ('ties',100)]:
            g = Graph(size,rule,minimum)
            for q in (F(1), F(9,10), F(3,4), F(1,2)):
                mix, cert = master(g,q)
                v = g.test_mix(q,mix,cert)
                print(size,rule,minimum,q,v, [round(float(mix.get(j,0)),3) for j in range(g.J)],flush=True)
                result[f'{size}-{rule}-{minimum}-{q}'] = {
                    'weights':{g.names[k]:str(w) for k,w in mix.items()},
                    'cuts':[[str(y),sorted(S)] for y,S in cert]}
    return json.dumps(result,indent=1,sort_keys=True)+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', type=Path, help='optional new JSON file to store valid certificates')
    args = parser.parse_args()
    text = run()
    if args.save:
        with args.save.open('x',encoding='utf-8') as f:
            f.write(text)
