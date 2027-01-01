"""Verify label-only routing certificates with exact arithmetic, Python 3.11+."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import csv
import json

HERE = Path(__file__).resolve().parent
BASE = HERE.parent/'evidence'
EVIDENCE=BASE/"signature.json"
SHARED = ('DeepSeek-V3.2','Gemma4-26B-A4B','Gemma4-E4B','GPT-OSS-120B',
          'GPT-OSS-20B','Llama-3.3-70B','Qwen3.5-27B')


def panel(size, recode='ties'):
    with (BASE/f'arena_{size}_ties.csv').open(encoding='utf8') as f:
        rows = csv.reader(f)
        names = tuple(next(rows)[6:])
        fields = list(rows)
    models = sorted({s for row in fields for s in row[:2]})
    h = [0]*len(models)
    pairs = {}
    for a,b,n,y,*_ in fields:
        assert int(y)%2==0
        u,v = models.index(a),models.index(b)
        d = int(y)//2-int(n)
        h[u]+=d
        h[v]-=d
        pairs[u,v]=int(n)
    scale = 2 if recode=='raw' else 1
    h = [x*scale for x in h]
    totals = defaultdict(int)
    patterns = defaultdict(lambda: [0]*len(models))
    with (BASE/f'arena_{size}_patterns.csv').open(encoding='utf8') as f:
        rows=csv.reader(f)
        next(rows)
        for a,b,word,c in rows:
            u,v,n=int(a),int(b),int(c)
            assert u<v and n>0 and len(word)==len(names)
            totals[u,v]+=n
            if recode in ('raw','prescreen'):
                w=tuple(int(x)-2 for x in word)
            elif recode=='direction':
                w=tuple(int(x>'2')-int(x<'2') for x in word)
            else:
                assert recode=='ties'
                w=tuple(int(x=='4')-int(x=='0') for x in word)
            patterns[w][u]+=n
            patterns[w][v]-=n
    assert totals==pairs and sum(h)==0
    return names,h,patterns


def reduced(data, members, anonymous=False):
    names,h,patterns=data
    keep=tuple(names.index(s) for s in members)
    cols=defaultdict(lambda:[0]*len(h))
    for word,row in patterns.items():
        y=tuple(word[i] for i in keep)
        other=tuple(-v for v in y)
        if anonymous:
            y, other=tuple(sorted(y)),tuple(sorted(other))
        if y==other:
            continue
        sign = 1 if y<other else -1
        col = cols[min(y,other)]
        for i,x in enumerate(row):
            col[i]+=sign*x
    return h,dict(cols)


def joint(parts):
    h=[]
    all_keys=sorted(set().union(*(cols.keys() for _,cols in parts)))
    cols={v:[] for v in all_keys}
    for y,t in parts:
        h.extend(y)
        for v in all_keys:
            cols[v].extend(t.get(v,[0]*len(y)))
    return h,cols


def dot(p,h):
    return sum(a*b for a,b in zip(p,h,strict=True) if b)


def allowed(pattern,mode):
    if mode=='prescreen':
        return sorted({int(x==2)-int(x==-2) for x in pattern})
    return sorted(set(pattern))


def lower(p,h,cols,mode='ties'):
    val=-dot(p,h)
    for y,vec in cols.items():
        slope=dot(p,vec)
        choices=allowed(y,mode)
        val+=slope*(choices[0] if slope>0 else choices[-1])
    return val/(8 if mode=='raw' else 4)


def verify(record, model, fixed=0, mode='ties'):
    h,cols=model
    prices=list(map(Q,record['price']))
    z=list(map(Q,record['rule']))
    assert len(prices)==len(h) and all(abs(v)<=1 for v in prices[fixed:])
    assert len(cols)==len(z)
    d=[-Q(x) for x in h]
    for k,output in zip(sorted(cols),z,strict=True):
        choices=allowed(k,mode)
        assert choices[0]<=output<=choices[-1]
        for j,c in enumerate(cols[k]):
            if c:
                d[j]+=c*output
    assert not any(d[:fixed])
    feasible=sum(map(abs,d))/(8 if mode=='raw' else 4)
    bound=lower(prices,h,cols,mode)
    assert feasible == bound == Q(record['distance'])
    return dict(orbits=len(cols), optimal=float(feasible), exact=str(feasible))


def finite(model):
    h,cols=model
    count=0
    lo=hi=None
    for z in product(*(allowed(v,'ties') for v in cols)):
        d=[-x for x in h]
        for c,w in zip(cols.values(),z,strict=True):
            if w:
                for i,x in enumerate(c):
                    d[i]+=w*x
        loss=sum(map(abs,d))
        lo=loss if lo is None else min(lo,loss)
        hi=loss if hi is None else max(hi,loss)
        count+=1
    return count,lo/4,hi/4


def common_check(record,x,y):
    """Sharp minimum of the larger of the two relative discrepancies."""
    h,cols=joint([x,y])
    price=list(map(Q,record['price']))
    z=list(map(Q,record['rule']))
    assert len(h)==len(price) and len(z)==len(cols)
    d=[-Q(v) for v in h]
    for pattern,w in zip(sorted(cols),z,strict=True):
        assert min(pattern)<=w<=max(pattern)
        for i,u in enumerate(cols[pattern]):
            d[i]+=u*w
    split=len(x[0])
    sizes=(18158,18927)
    variables=[]
    denom=0
    for group,n in zip((slice(None,split),slice(split,None)),sizes,strict=True):
        assert sum(d[group])==0
        variables.append(sum(map(abs,d[group]))/4)
        denom+=n*max(map(abs,price[group]))
    feasible=max(v/n for v,n in zip(variables,sizes,strict=True))
    certified=lower(price,h,cols)/denom
    assert feasible==certified and all(v==n*feasible for v,n in zip(variables,sizes))
    return dict(fraction=str(certified),percent=float(100*certified),
                distances=list(map(float,variables)))


def check():
    proofs=json.loads(EVIDENCE.read_text())
    a,b=panel('100k'),panel('140k')
    assert set(a[0])==set(SHARED)|{'Qwen3-32B'} and b[0]==SHARED
    six=[]
    for members,wit in zip(combinations(a[0],6),proofs['six'],strict=True):
        price=list(map(Q,wit))
        assert max(map(abs,price))<=1
        six.append(lower(price,*reduced(a,members)))
    assert len(six)==28 and min(six)>0
    x,y=reduced(a,SHARED),reduced(b,SHARED)
    results={'six_judge_exclusions':len(six),'weakest_exclusion':float(min(six))}
    results['common']=common_check(json.loads((BASE/'common.json').read_text()),x,y)
    results['unconstrained']=verify(proofs['unconstrained'],joint([y]))
    results['calibrated']=verify(proofs['calibrated'],joint([x,y]),len(a[1]))
    p=list(map(Q,proofs['calibrated']['price']))[:len(a[1])]
    assert (max(p)-min(p))/2 <= Q(9,5)
    assert Q(proofs['calibrated']['distance'])-3*Q(9,5)>Q(18927,100)
    results['training_price_half_range']=float((max(p)-min(p))/2)
    results['combined']=verify(proofs['combined'],joint([x,y]))
    for tag,data in (('100k',a),('140k',b)):
        m=joint([reduced(data,SHARED,True)])
        results['anonymous_'+tag]=verify(proofs['anonymous_'+tag],m)
    results['pair']=finite(reduced(a,SHARED[-2:]))
    results['trio']=finite(reduced(b,(SHARED[0],*SHARED[-2:])))
    for mode in ('raw','direction','prescreen'):
        model=joint([reduced(panel('140k',mode),SHARED)])
        results[mode]=verify(proofs[mode],model,mode=mode)
    return results


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Run without -O")
    print(json.dumps(check(),indent=2))
