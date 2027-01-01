"""Independently summarize the two archived trace experiments."""
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
from itertools import zip_longest
import gzip, json

HERE=Path(__file__).resolve().parent
EVIDENCE=HERE/'evidence'


def geometry(line):
    row=list(map(int,line.split()))
    n,overlap,distinct=row[:3]
    assert len(row)==3+n+n*(n-1)//2
    h=row[3:3+n]
    adj=[[0]*n for _ in range(n)]
    c=3+n
    for j in range(n):
        adj[j][j]=h[j]
        for i in range(j):
            adj[i][j]=adj[j][i]=row[c]
            c+=1
    return h,adj


def empty():
    return dict(batches=0,W=0,D=0,O=0,latency_at_1=0,latency_at_5=0,
                min_work_at_O=0,source_order=0,penalty=0,over_1pct=0,over_5pct=0,
                penalty_at_1=0,penalty_at_5=0,maximum=None,first_max_row=None)


def accumulate(a,i,t):
    W,D,O,H,l,r,o=t
    a['batches']+=1
    for field,x in zip(('W','D','O','min_work_at_O','latency_at_1','latency_at_5','source_order'),t):
        a[field]+=x
    a['penalty']+=int(D>O)
    a['over_1pct']+=int(100*D>101*O)
    a['over_5pct']+=int(100*D>105*O)
    a['penalty_at_1']+=int(l>O)
    a['penalty_at_5']+=int(r>O)
    if not a['maximum'] or D*a['maximum'][1]>O*a['maximum'][0]:
        a['maximum']=[D,O]
        a['first_max_row']=i


def summary(name,expected=None):
    groups=defaultdict(empty)
    raw_digest=sha256()
    answer_digest=sha256()
    with gzip.open(EVIDENCE/(name+'.txt.gz'),'rb') as source, \
         gzip.open(EVIDENCE/(name+'_costs.txt.gz'),'rb') as outcomes:
        for i,(line,totals) in enumerate(zip_longest(source,outcomes),1):
            assert line and totals
            raw_digest.update(line)
            answer_digest.update(totals)
            n,overlap,distinct=map(int,line.split(maxsplit=3)[:3])
            assert n in (8,12) and {overlap,distinct}<={0,1}
            t=W,D,O,H,l,r,o=list(map(int,totals.split()))
            assert O<=r<=l<=D and W<=H and O<=o and (D==O)==(W==H)
            assert (100*H<=101*W)==(l==O) and (100*H<=105*W)==(r==O)
            accumulate(groups[f'{n}_all'],i,t)
            if distinct:
                accumulate(groups[f'{n}_distinct'],i,t)
            if distinct and overlap:
                accumulate(groups[f'{n}_concurrent_distinct'],i,t)
    assert groups['8_all']['batches']=={'chutes':64477,'freeinference':40943}[name.removeprefix('start_')]
    assert groups['12_all']['batches']=={'chutes':2687,'freeinference':1706}[name.removeprefix('start_')]
    data=dict(geometry_hash=raw_digest.hexdigest(),results_hash=answer_digest.hexdigest(),groups=dict(groups))
    if expected is not None:
        assert expected==data
    return data


def read_rows(name,selection):
    with gzip.open(EVIDENCE/(name+'.txt.gz'),'rb') as f, \
         gzip.open(EVIDENCE/(name+'_costs.txt.gz'),'rb') as answers:
        for i,(x,y) in enumerate(zip(f,answers),1):
            if i in selection:
                yield i,geometry(x),tuple(map(int,y.split()))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    d=json.loads((EVIDENCE/'traces.json').read_bytes())
    for name in d:
        result=summary(name,d[name])
        for k,r in result['groups'].items():
            print(name,k,r['batches'],r['penalty'],r['penalty_at_1'],r['penalty_at_5'],
                  round(r['D']/r['O']-1,7),str(F(*r['maximum'])))
