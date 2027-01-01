"""Step functions for the posted VLA-Arena comparisons. Pure Python."""
from collections import Counter,defaultdict
import csv,io,json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PAIRS=('AB','CB','CA')


def load():
    panel=defaultdict(dict)
    with (ROOT/'panel.csv').open() as f:
        for r in csv.DictReader(f):
            a=r.pop('system')
            key=(int(r['config']),int(r['init']))
            assert a not in panel[key]
            panel[key][a]={k:int(v) for k,v in r.items()}
    assert len(panel)==1700 and all(set(r)==set('ABC') for r in panel.values())
    return list(panel.values())


def curve(p,pair,resource):
    a,b=pair
    left=Counter(r[a][resource] for r in p if r[a]['success'])
    right=Counter(r[b][resource] for r in p if r[b]['success'])
    x=y=0
    for v in sorted({0,*left,*right}):
        x+=left[v]
        y+=right[v]
        yield v,x,y


def pick(p,pair,resource='calls'):
    return max(curve(p,pair,resource),key=lambda z:(z[1]-z[2],-z[0]))


def band(steps):
    ans=[]
    start=None
    for c,x,y in steps:
        if x>y and start is None:
            start=c
        if x<=y and start is not None:
            ans.append([start,c-1])
            start=None
    if start is not None:ans.append([start,None])
    return ans


def assess(p,pair,res,cap):
    a,b=pair
    n=Counter()
    for r in p:
        limit=cap(r) if callable(cap) else cap
        x,y=[r[t]['success']*int(r[t][res]<=limit) for t in pair]
        n['a']+=x
        n['b']+=y
        n['wins' if x>y else 'losses' if y>x else 'ties']+=1
        n['baseline_a']+=r[a]['success']
        n['baseline_b']+=r[b]['success']
    return dict(a=n['a'],b=n['b'],lead=n['a']-n['b'],wins=n['wins'],losses=n['losses'],
                ties=n['ties'],raw_a=n['baseline_a'],raw_b=n['baseline_b'],n=len(p))


def splits(p,pair,res='calls'):
    out=[]
    for half in (0,1):
        test=[r for r in p if int(r['A']['init']<15)==half]
        train=[r for r in p if int(r['A']['init']<15)!=half]
        cap,x,y=pick(train,pair,res)
        result=assess(test,pair,res,cap)
        out.append(dict(train='10-14' if half==0 else '15-19',cap=cap,fit_a=x,fit_b=y,**result))
    return out


def deletion(p,pair):
    # One training curve for all slots, then subtract all ten observations
    # of the current configuration. The smallest maximizer is zero or a
    # threshold at which the remaining successes change.
    base=list(curve(p,pair,'calls'))
    sub=defaultdict(list)
    for r in p:
        sub[r['A']['config']].append(r)
    omit={}
    personal={}
    for t,P in sub.items():
        u=iter(curve(P,pair,'calls'))
        next_item=next(u,None)
        xs=ys=0
        best=None
        for c,x,y in base:
            if next_item and next_item[0]==c:
                _,xs,ys=next_item
                next_item=next(u,None)
            if best is None or x-y-xs+ys>best[0]:
                best=x-y-xs+ys,c
        omit[t]=best[1]
        personal[t]=pick(P,pair)[0]
    return {k:{**assess(p,pair,'calls',lambda r:v[r['A']['config']]),'caps':[v[j] for j in sorted(sub)]}
            for k,v in [('withheld',omit),('within',personal)]}


def run():
    data=load()
    out={}
    s=io.StringIO()
    write=csv.writer(s,lineterminator='\n').writerow
    write(['pair','calls','left','right','difference'])
    for pair in PAIRS:
        w=out[pair]={}
        for k in (['calls','steps','wall_ms'] if pair=='AB' else ['calls']):
            w[k]=splits(data,pair,k)
        total=list(curve(data,pair,'calls'))
        for i,(c,x,y) in enumerate(total):
            until=total[i+1][0] if i+1<len(total) else max(r[t]['calls'] for r in data for t in pair)+1
            for j in range(c,until):write([pair,j,x,y,x-y])
        best=pick(data,pair)[0]
        w['full']=dict(cap=best,positive=band(total),**assess(data,pair,'calls',best))
        w.update(deletion(data,pair))
    diag={}
    for a in 'ABC':
        cases=[r[a] for r in data]
        diag[a]=dict(success=sum(r['success'] for r in cases),
                     repeat=sum(r['attempt']==2 for r in cases),
                     errors_gt_calls=sum(r['errors']>r['calls'] for r in cases),
                     calls=[min(r['calls'] for r in cases),max(r['calls'] for r in cases)],
                     steps=[min(r['steps'] for r in cases),max(r['steps'] for r in cases)],
                     wall_ms=[min(r['wall_ms'] for r in cases),max(r['wall_ms'] for r in cases)])
    out['source']=diag
    first=[r for r in data if r['A']['attempt']==r['B']['attempt']==1]
    out['without_second_attempts']={k:splits(first,'AB',k) for k in ('calls','steps')}
    return {'observed.json':json.dumps(out,sort_keys=True,indent=1)+'\n','curves.csv':s.getvalue()}


if __name__=='__main__':
    print(run()['observed.json'],end='')
