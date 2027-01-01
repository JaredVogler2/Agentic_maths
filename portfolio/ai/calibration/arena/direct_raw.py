"""Alternative retest from the Soft-Elo release's original battle orientation."""
from collections import defaultdict, Counter
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json
import pyarrow.parquet as pq
import sys

HOME=Path(__file__).resolve().parent
if len(sys.argv)!=2 or not __debug__:
    raise SystemExit('Run python -B arena/direct_raw.py /path/to/SoftElo')
ARCHIVE=Path(sys.argv[1])
proofs=json.loads((HOME.parent/'evidence/signature.json').read_text())
proofs['common']=json.loads((HOME.parent/'evidence/common.json').read_text())
hashes=json.loads((HOME/'files.json').read_text())


def read(name,fields):
    assert sha256((ARCHIVE/name).read_bytes()).hexdigest()==hashes[name]
    return pq.ParquetFile(ARCHIVE/name).read(columns=fields).to_pylist()


def corpus(size):
    ids={row['battle_id'] for row in read('subsets/lmarena'+size+'_shared_valid.parquet',['battle_id'])}
    names=sorted(path for path in hashes if path.startswith('data/lmarena'+size+'/'))
    votes=defaultdict(dict)
    models=set()
    fields=['battle_id','model_a','model_b','human_pref','judge_pref','judge','shared_eligible']
    all_judges=set()
    for name in names:
        for b in read(name,fields):
            if b['battle_id'] not in ids:
                continue
            assert b['shared_eligible']
            a=b['model_a']
            c=b['model_b']
            h=int(1-2*b['human_pref'])
            models.update((a,c))
            j=b['judge']
            all_judges.add(j)
            ballot=votes[b['battle_id']]
            assert j not in ballot
            ballot[j]=(a,c,h,1 if b['judge_pref']==0 else -1 if b['judge_pref']==1 else 0)
    assert set(votes)==ids
    names=sorted(all_judges-{'Qwen3-32B'},key=str.lower)
    assert len(names)==7
    cases=[]
    for row in votes.values():
        assert set(row)==all_judges
        a,b,h=row[names[0]][:3]
        profile=[]
        for name in names:
            u,v,truth,pref=row[name]
            if u==b:
                u,v,truth,pref=v,u,-truth,-pref
            assert (u,v,truth)==(a,b,h)
            profile.append(pref)
        if next((x for x in profile if x),-1)>0:
            profile=[-x for x in profile]
            a,b,h=b,a,-h
        cases.append((a,b,h,tuple(profile)))
    return sorted(models),cases


def check(method,panels,train):
    proof=proofs[method]
    choices=sorted({p for _,cases in panels for a,b,h,p in cases if any(p)})
    z={k:F(x) for k,x in zip(choices,proof['rule'],strict=True)}
    z[(0,)*7]=F(0)
    t=iter(map(F,proof['price']))
    discrepancy=[]
    normalizer=0
    price_by_pattern=Counter()
    human_base=F(0)
    for i,(models,cases) in enumerate(panels):
        prices={name:next(t) for name in models}
        if method=='common':
            normalizer+=len(cases)*max(map(abs,prices.values()))
        elif not (train and i==0):
            assert max(map(abs,prices.values()))<=1
        error=Counter()
        for a,b,h,p in cases:
            assert min(p)<=z[p]<=max(p)
            x=z[p]-h
            error[a]+=x
            error[b]-=x
            price_by_pattern[p]+=prices[a]-prices[b]
            human_base+=h*(prices[a]-prices[b])
        assert sum(error.values())==0
        discrepancy.append(sum(map(abs,error.values()))/4)
    assert next(t,None) is None
    if train:
        assert discrepancy[0]==0
    dual=sum(min(v*min(k),v*max(k)) for k,v in price_by_pattern.items())-human_base
    if method=='common':
        assert normalizer>0
        worst=max(v/len(data[1]) for v,data in zip(discrepancy,panels,strict=True))
        assert dual/(4*normalizer)==worst
        assert F(58991728,10**10)<worst<F(58991729,10**10)
    else:
        assert dual/4 == sum(discrepancy) == F(proof['distance'])
    return [float(x) for x in discrepancy]


if __name__=='__main__':
    a,b=corpus('100k'),corpus('140k')
    print(json.dumps(dict(battles=[len(a[1]),len(b[1])],file_hashes=len(hashes),
                          alone=check('unconstrained',[b],False),
                          minimax=check('common',[a,b],False),
                          pooled=check('combined',[a,b],False),
                          transfer=check('calibrated',[a,b],True)),indent=2))
