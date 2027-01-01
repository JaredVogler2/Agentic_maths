"""Audit every modern result, including the fractional and discrete sensitivity tests."""
from flow import Graph, BASE, cut
from ballots import check, data, reachable
from loss import frontier, verify, test_frontier
from fractions import Fraction as F
from itertools import combinations, product
import csv, io, json, random


def parse(g,cert):
    mix = {g.names.index(j):F(x) for j,x in cert['weights'].items()}
    cuts = [(F(x), frozenset(S)) for x,S in cert['cuts']]
    return mix,cuts


def strong(g):
    # Every arc with positive human points points from the winner to the opponent.
    # g.human stores the reverse orientation with capacities.
    for rev in (False,True):
        arcs = [(u,v) if rev else (v,u) for u,v,w in g.human if w]
        found={0}
        for _ in range(g.m):
            found |= {v for u,v in arcs if u in found}
        if len(found)!=g.m:
            return False
    return True


def agreement(size):
    from weak import verify as weak_verify
    weak_verify(size)
    g,h,patterns=data(size)
    ans=check(size)
    assert strong(g)
    assert ans=={'100k':[18158,2,8,1288,6462,3083],'140k':[18927,3,21,208,6173,4535]}[size]
    cert=json.loads((BASE/f'arena_{size}_selection.json').read_bytes())
    for group in ('all','small'):
        pairs=json.loads((BASE/f'arena_{size}_{group}_frontier.json').read_bytes())
        subset=[g.names.index(x) for x in cert['judges']] if group=='small' else list(range(g.J))
        assert [(u,v) for u,v,*_ in pairs]==sorted(h)
        for u,v,t,n,values in pairs:
            hist=patterns[u,v]
            assert t==h[u,v] and n==sum(freq for _,freq in hist)
            assert sum(1<<r for r,low,high in values)==reachable(hist,subset)
        ran=[verify(size,group,sign)[0] for sign in (1,-1)]
        assert ran=={('100k','all'):[3694,15859],('100k','small'):[7732,12131],
                     ('140k','all'):[5905,15832],('140k','small'):[8300,13736]}[size,group]
        print(size,group,'exact disagreement endpoints',ran)


def report():
    summary=io.StringIO()
    w=csv.writer(summary,lineterminator='\n')
    w.writerow(['panel','weak_rule','minimum_degree','models','comparisons','q','policy','distance_points'])
    opt=json.loads((BASE/'committee.json').read_bytes())
    thresholds=json.loads((BASE/'thresholds.json').read_bytes())
    for size in ('100k','140k'):
        for rule,k in [('ties',0),('raw',0),('direction',0),('ties',100)]:
            g=Graph(size,rule,k)
            assert strong(g)
            for q in (F(1),F(9,10),F(3,4),F(1,2)):
                mix,cuts=parse(g,opt[f'{size}-{rule}-{k}-{q}'])
                best=g.test_mix(q,mix,cuts)
                pure=[g.fixed({j:F(1)},q,True)[0] for j in range(g.J)]
                pair=g.adaptive('pair',q,True)[0]
                ballot=g.adaptive('battle',q,True)[0]
                assert 0<=ballot<=pair<=best<=min(pure)
                for name,v in zip(g.names+['fixed','pair','battle'],pure+[best,pair,ballot]):
                    w.writerow([size,rule,k,g.m,g.N,q,name,v])
            for eps in (0,1):
                cert=thresholds[f'{size}-{rule}-{k}-{eps}']
                q=F(cert['q'])
                mix,cuts=parse(g,cert)
                assert 0<=q<1 and g.test_mix(q,mix,cuts)==F(g.N*eps,100)
                # Every pure judge's expected cut gap has the same positive slope in q.
                assert sum(t*sum(d for u,v,d in g.human if u in S and v not in S)
                           for t,S in cuts)>0
                w.writerow([size,rule,k,g.m,g.N,q,'max_q_'+str(eps)+'pct',F(g.N*eps,100)])
    return summary.getvalue()


def flow_check():
    rng=random.Random(26808)
    for n in range(2,9):
        for _ in range(128):
            arcs=[(i,j,rng.randrange(9)) for i in range(n) for j in range(n)
                  if i!=j and rng.random()<.5]
            d=[rng.randrange(-12,13) for _ in range(n-1)]
            d.append(-sum(d))
            best,S=cut(d,arcs,True)
            assert best==max(sum(x*y for x,y in zip(d,T))-sum(t for u,v,t in arcs if T[u] and not T[v])
                             for T in product((0,1),repeat=n))
    return 896


def main():
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    for size in ('100k','140k'):
        agreement(size)
    out=report()
    assert (BASE/'arena_summary.csv').read_text(encoding='utf-8')==out
    print('PASS 32 committee optimizations, 16 thresholds,',flow_check(),'exhaustive cut checks,',
          test_frontier(),'small ballot tables.')


if __name__=='__main__':
    main()
