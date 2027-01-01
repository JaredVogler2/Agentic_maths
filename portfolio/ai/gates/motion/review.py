"""Independent checks on the posted caps and the retained-credit frontiers."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from bisect import bisect_right
from operator import itemgetter
import csv,json
ROOT=Path(__file__).resolve().parent


def all_counts(data):
    """Independent bitset of every possible score pair.

    Sweep the second cost in increasing order. Permissible first-cost
    cutoffs are nonincreasing. Digit a+(n+1)*b denotes credit (a,b).
    """
    p=sorted({x for x,y,u in data})
    t=sorted({y for x,y,u in data})
    base=sum(1-u for x,y,u in data)+1
    loc={x:i for i,x in enumerate(p)}
    current=[1]*(1+len(p))
    for y in t:
        delta=[0]*(1+len(p))
        for x,v,u in data:
            if v==y:
                delta[loc[x]+1]+=base if u else 1
        for i in range(1,len(delta)):
            delta[i]+=delta[i-1]
        prev=0
        for j in reversed(range(len(current))):
            prev|=(current[j]<<delta[j])
            current[j]=prev
    out={}
    bits=current[0]
    mask=(1<<base)-1
    for m in range(sum(u for x,y,u in data)+1):
        a=(bits&mask).bit_length()-1
        if a>=0:
            out[m]=a
        bits>>=base
    assert not bits
    return out


def check_point(condition,points,policy):
    def admit(x,y):
        if condition=='box':
            return x<=policy[0] and y<=policy[1]
        return any(v is not None and x<=u and y<=v for u,v in policy)
    return [sum(1 for x,y,k in points if k==i and admit(x,y)) for i in [0,1]]


def recheck():
    rows=defaultdict(dict)
    with (ROOT/'panel.csv').open() as f:
        for r in csv.DictReader(f):
            a=r.pop('system')
            key=tuple(int(r[k]) for k in ('config','init'))
            assert a not in rows[key]
            rows[key][a]={k:int(v) for k,v in r.items()}
    assert len(rows)==1700 and all(set(p)==set('ABC') for p in rows.values())
    assert all(r['steps']<=r['limit'] and 0<=r['success']<=1 and r['calls']>0 and
               r['wall_ms']>0 for v in rows.values() for r in v.values())
    assert [sum(r[a]['success'] for r in rows.values()) for a in 'ABC']==[977,1201,573]
    rdata=json.loads((ROOT/'observed.json').read_text())
    tables=defaultdict(dict)
    with (ROOT/'curves.csv').open() as f:
        for z in csv.DictReader(f):
            tables[z['pair']][int(z['calls'])]=(int(z['left']),int(z['right']))
    retained=defaultdict(dict)
    with (ROOT/'retained.csv').open() as f:
        for z in csv.DictReader(f):
            retained[z['pair'],z['type']][int(z['right'])]=int(z['max_left'])
    rules=json.loads((ROOT/'rules.json').read_text())

    def trial(p,sys,cost):
        l,r=tuple(sorted(row[a][cost] for row in p if row[a]['success']) for a in sys)
        def scores(c):
            return bisect_right(l,c),bisect_right(r,c)
        choices={0,*l,*r}
        cap=max(choices,key=lambda c:(bisect_right(l,c)-bisect_right(r,c),-c))
        return cap,scores

    def check(p,pair,cost,cap,z):
        combo=Counter()
        for d in p:
            i,j=(d[a]['success'] and d[a][cost]<=cap(d) for a in pair)
            combo[int(i),int(j)]+=1
        assert z['a']==combo[1,0]+combo[1,1] and z['b']==combo[0,1]+combo[1,1]
        assert z['wins']==combo[1,0] and z['losses']==combo[0,1]
        assert z['ties']==combo[0,0]+combo[1,1] and z['lead']==z['a']-z['b']
        assert [z['raw_a'],z['raw_b']]==[sum(d[a]['success'] for d in p) for a in pair]
        assert z['n']==len(p)

    unit=list(rows.values())
    for pair in ['AB','CA','CB']:
        result=rdata[pair]
        full=result['full']
        x,scores=trial(unit,pair,'calls')
        assert all(scores(c)==s for c,s in tables[pair].items())
        assert full['cap']==x
        check(unit,pair,'calls',lambda r:x,full)
        good=[c for c,(j,k) in tables[pair].items() if j>k]
        assert good==[c for lo,hi in full['positive'] for c in range(lo,hi+1)]
        for k in ('calls','steps','wall_ms') if pair=='AB' else ['calls']:
            for start,z in zip((10,15),result[k],strict=True):
                included=lambda v:start<=v['A']['init']<start+5
                c,fit=trial([r for r in unit if included(r)],pair,k)
                assert (c,*fit(c))==(z['cap'],z['fit_a'],z['fit_b'])
                check([r for r in unit if not included(r)],pair,k,lambda r:c,z)
        for mode in ('withheld','within'):
            z=result[mode]
            for i,c in enumerate(z['caps'],1):
                pool=[r for r in unit if (r['A']['config']==i)==(mode=='within')]
                assert c==trial(pool,pair,'calls')[0]
            check(unit,pair,'calls',lambda r:z['caps'][r['A']['config']-1],z)
        points=[(v[a]['calls'],v[a]['steps'],k) for k,a in enumerate(pair)
                for v in unit if v[a]['success']]
        for k,z in rules[pair].items():
            vals=retained[pair,k]
            if k=='monotone':
                assert vals==all_counts(points)
            elif k=='box':
                brute={0:0}
                for c in {x for x,y,u in points}:
                    left,right=(sorted(y for x,y,u in points if u==i and x<=c) for i in (0,1))
                    for t in left:
                        r=bisect_right(right,t)
                        brute[r]=max(brute.get(r,-1),bisect_right(left,t))
                    # The check must include the B totals at limits that
                    # admit no new A observation.
                    for t in right:
                        r=bisect_right(right,t)
                        brute[r]=max(brute.get(r,-1),bisect_right(left,t))
                assert vals==brute
            else:
                _,measure=trial(unit,pair,k)
                brute={}
                for t in {0,*[d[a][k] for d in unit for a in pair]}:
                    l,r=measure(t)
                    brute[r]=max(brute.get(r,-1),l)
                assert brute==vals
            if not z:
                assert max(a-b for b,a in vals.items())<1
                continue
            for component,rule in z['rules'].items():
                observed=(check_point(k,points,rule) if k in ('box','monotone') else list(measure(rule)))
                assert observed==z[component]
            a,b=z['high']
            x,y=z['low']
            t=F(z['p_low'])
            v=F(z['expected_B'])
            assert 0<=t<1 and v==(1-t)*b+t*y and v+1==(1-t)*a+t*x
            assert z['single'][1]==max(j for j,q in vals.items() if q>j)
            assert y>b and a-b>=1>x-y
            assert all((q-a)*(y-b)<=(x-a)*(j-b) for j,q in vals.items())
    base=rdata['without_second_attempts']
    for k,l in base.items():
        eligible=[q for q in unit if q['A']['attempt']==q['B']['attempt']==1]
        assert len(eligible)==1659
        for start,row in zip([10,15],l,strict=True):
            cap,fit=trial([q for q in eligible if start<=q['A']['init']<start+5],'AB',k)
            assert cap==row['cap'] and fit(cap)==(row['fit_a'],row['fit_b'])
            check([q for q in eligible if not start<=q['A']['init']<start+5],
                  'AB',k,lambda r:cap,row)
    return len(rows),sum(map(len,retained.values()))


def replay():
    if __package__:
        from . import caps,retain,hardness,limits,figure
    else:
        import caps,retain,hardness,limits,figure
    for k,data in {**caps.run(),**retain.run()}.items():
        assert (ROOT/k).read_text()==data
    size,checked=recheck()
    for module in (hardness,limits):
        name=module.__name__.split('.')[-1]
        assert module.check()==json.loads((ROOT/(name+'.json')).read_text())
    assert figure.make()==figure.SVG.read_text()
    print("PASS sharp retention examples, rounding losses and four-cost constructions.")
    print(f'PASS VLA-Arena, {size} slots times three, posted splits, 1,020 fit checks, {checked} frontier entries.')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions.')
    replay()
