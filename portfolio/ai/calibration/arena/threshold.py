"""Optional search for the largest retained human fraction at specified tolerance."""
from fractions import Fraction as F
import json
from scipy.optimize import linprog
from discover import solve
from flow import Graph,BASE


def discover(g,tau):
    rows=[]
    H=[]
    sets=[]
    r=None
    for _ in range(300):
        if rows:
            r=linprog([0]*g.J+[-1],A_ub=[list(map(float,d))+[float(c)] for d,c in zip(rows,H)],
                      b_ub=[float(c+tau) for c in H],A_eq=[[1]*g.J+[0]], b_eq=[1],
                      bounds=[(0,1)]*(g.J+1),method='highs-ds')
            assert r.success
            q=F(float(r.x[-1])).limit_denominator(10**8)
            mix={j:F(float(v)).limit_denominator(10**8) for j,v in enumerate(r.x[:-1]) if v>1e-9}
            mix[min(mix)]+=1-sum(mix.values())
        else:
            q=F(1)
            mix={0:F(1)}
        v,S = g.fixed(mix,q)
        if S in sets or float(v-tau)<1e-7:
            assert r is not None and q<1
            binding=[i for i,x in enumerate(r.ineqlin.marginals) if x< -1e-10]
            idx=sorted(mix)
            assert len(idx)==len(binding), (idx,binding, q)
            matrix=[[rows[i][j] for j in idx]+[H[i]] for i in binding]+[[1]*len(idx)+[0]]
            x=solve(matrix,[tau+H[i] for i in binding]+[1])
            mix=dict(zip(idx,x[:-1]))
            q=x[-1]
            dual=[[rows[i][j] for i in binding]+[-1] for j in idx]+[[1]*len(idx)+[0]]
            y=solve(dual,[0]*len(idx)+[1])[:-1]
            cuts=list(zip(y,[sets[i] for i in binding]))
            assert g.test_mix(q,mix,cuts)==tau and sum(w*gaps for w,gaps in zip(y,[H[i] for i in binding]))>0
            return q,mix,cuts
        rows.append(g.row(S,F(1)))
        H.append(F(sum(w for u,v,w in g.human if u in S and v not in S),4))
        sets.append(S)
    raise AssertionError('separation did not converge')


def run():
    result={}
    for size in ['100k','140k']:
        for policy,core in [('ties',0),('raw',0),('direction',0),('ties',100)]:
            g=Graph(size,policy,core)
            for eps in (0,1):
                q,mix,cuts=discover(g,F(eps*g.N,100))
                key=f'{size}-{policy}-{core}-{eps}'
                print(key,q,float(q),mix,flush=True)
                result[key]={'q':str(q),'weights':{g.names[j]:str(t) for j,t in mix.items()},
                             'cuts':[[str(t),sorted(S)] for t,S in cuts]}
    return json.dumps(result,indent=1,sort_keys=True)+'\n'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    import argparse
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',type=Path)
    arg=p.parse_args()
    t=run()
    if arg.save:
        with arg.save.open('x',encoding='ascii') as f:
            f.write(t)
