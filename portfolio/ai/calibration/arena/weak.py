"""Alternative scoring. Certify lower bounds on every two-judge selection and three-judge witnesses."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
import json
import csv

from flow import Graph, BASE

# These are the *outside* vertices of a common blocking cut in each panel.
OUT = {'100k': {7,24,43,44,51}, '140k': {3,4,5,6,34,37,38,51}}
MINIMUM = {'100k': {'raw':58, 'direction':166}, '140k':{'raw':418,'direction':420}}


def verify(size):
    cert = json.loads((BASE/'weak_panels.json').read_bytes())[size]
    g = Graph(size)
    target = [g.names.index(j) for j in cert['judges']]
    assert len(set(target)) == len(target) == 3
    outside = OUT[size]
    entries = defaultdict(list)
    weak = Counter()
    with (BASE/f'arena_{size}_patterns.csv').open(encoding='utf-8') as f:
        r = csv.reader(f)
        assert next(r)[2]=='automated_quarter_points'
        for u,v,p,k in r:
            key = int(u),int(v)
            scores = tuple(map(int,p))
            assert key[0]<key[1] and len(scores)==g.J and int(k)>0 and max(scores)<=4
            entries[key].append((scores,int(k)))
            for j,b in enumerate(scores):
                if b in (1,3):
                    weak[g.names[j]] += int(k)
    if size=='100k':
        pair = json.loads((BASE/f'arena_{size}_selection.json').read_bytes())['judges']
        assert sorted(weak[name] for name in pair)==[25,3233]
    print(size, 'triple for alternate conventions:', ', '.join(cert['judges']))
    for rule, conv in [('raw',range(5)),('direction',(0,0,2,4,4))]:
        gaps = {e:0 for e in combinations(range(g.J),2)}
        d = Counter()
        with (BASE/f'arena_{size}_{rule}.csv').open(encoding='utf-8') as f:
            raw = csv.reader(f)
            assert next(raw)[6:] == g.names
            table = list(raw)
        assert len(entries)==len(cert[rule])==len(table)
        for (u,v),r,row in zip(sorted(entries),cert[rule],table):
            assert row[:2]==[g.models[u],g.models[v]]
            count,h,*expected=map(int,row[2:])
            assert count==sum(k for _,k in entries[u,v])
            side = int(v in outside)-int(u in outside)
            if side:
                for e in gaps:
                    gaps[e] -= side*h
            bits = 1
            computed = [0]*len(expected)
            for scores,k in entries[u,v]:
                js = tuple(conv[x] for x in scores)
                for b,x in enumerate((min(js),max(js),*js)):
                    computed[b] += k*x
                if side:
                    for i,j in gaps:
                        gaps[i,j] += k*min(side*js[i],side*js[j])
                for _ in range(k):
                    nxt = 0
                    for i in target:
                        nxt |= bits << js[i]
                    bits = nxt
            assert computed==expected
            assert type(r) is int and r>=0 and ((bits >> r) & 1)
            d[u] += r-h
            d[v] -= r-h
        assert not any(d.values())
        assert min(gaps.values())==MINIMUM[size][rule]>0
        print('PASS',size,rule,len(gaps),'pairs ruled out by at least',F(min(gaps.values()),4),
              'points on a shared cut. All scores balanced by a triple.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    for name in OUT:
        verify(name)
