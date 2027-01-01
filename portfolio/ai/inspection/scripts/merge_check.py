"""Independent exhaustive check of window trimming with heterogeneous modules.

Enumerate every feasible chain before pruning. Trace its representative at each
gate, including collisions between positive but unequal state probabilities.
The same test covers union-of-colors states. Integer arithmetic only.
"""
from bisect import bisect_left
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import product
from functools import lru_cache
from math import prod
import json


@lru_cache(None)
def breaks(D,q):
    # Bin positive integers, largest first. Lower edges are rounded up to the
    # next attainable probability. The within-bin ratio never exceeds (q+1)/q.
    h=D
    upper=[]
    while h:
        upper.append(h)
        h=(q*h-1)//(q+1)
    return [0]+upper[::-1]


def join(code,u,v,d):
    if d:
        return ((u|v)&((1<<d)-1)) | (u&v&(1<<d))
    # A Boolean state is a nonempty subset of {0,1}, encoded as a bit set.
    out=0
    for a,b in product((0,1),repeat=2):
        if u>>a&1 and v>>b&1:
            out|=1<<((code>>(2*a+b))&1)
    return out


def solve(probs,tree,d,price,dates,force,keep_last):
    # Leaves are (test ids, value as a function of a full outcome).
    # Internal nodes are (first child, second child, binary gate code).
    count=lambda t:1 if len(t)==2 else count(t[0])+count(t[1])
    m=count(tree)
    q=48*m
    h=len(dates)
    n=len(price)
    cap=15*m
    full=(1<<n)-1
    records=Counter(windows=1)
    ratio=Fraction(1)
    smallest=Fraction(1)
    @lru_cache(None)
    def cost(mask):
        return sum(v for i,v in enumerate(price) if mask>>i&1)
    def trace(t):
        nonlocal ratio,smallest
        leaf=len(t)==2
        if leaf:
            ids,truth=t
            sub=1
        else:
            left,right,op=t
            a,na,ma,ca,wa,fa=trace(left)
            b,nb,mb,cb,wb,fb=trace(right)
            ids=a+b
            sub=na+nb+1
            truth=lambda x:(op>>(2*fa(x)+fb(x)))&1
        D=prod(sum(probs[j]) for j in ids)
        columns=sum(1<<j for j in ids)
        cuts=breaks(D,q)
        width=(2<<d) if d else 4
        # Direct completion over all full outcomes for every observed subset.
        samples=[]
        for digits in product(*(range(len(probs[j])) for j in ids)):
            x=dict(zip(ids,digits))
            w=prod(probs[j][u] for j,u in x.items())
            samples.append((x,w,None if d else truth(x)))
        laws={}
        for seen in product((0,1),repeat=len(ids)):
            mask=sum(1<<j for j,v in zip(ids,seen) if v)
            vals=[0]*width
            if d:
                for x,w,_ in samples:
                    v=(1<<d) if mask==columns else 0
                    for i in ids:
                        if mask>>i&1:
                            v|=1<<x[i]
                    vals[v]+=w
            else:
                observed=defaultdict(int)
                mass=Counter()
                for x,w,val in samples:
                    key=sum(1<<j for j in ids if x[j] and mask>>j&1)
                    observed[key]|=1<<val
                    mass[key]+=w
                for key,w in mass.items():
                    vals[observed[key]]+=w
            laws[mask]=tuple(vals)
            assert sum(vals)==D
            smallest=min(smallest,Fraction(min(v for v in vals if v),D))
            if not leaf:
                check=[0]*width
                for i,r in enumerate(wa[mask&sum(1<<z for z in a)]):
                    if r:
                        for j,s in enumerate(wb[mask&sum(1<<z for z in b)]):
                            if s:
                                check[join(op,i,j,d)]+=r*s
                assert check==vals
                records['gate_laws']+=1
        bins={k:tuple(bisect_left(cuts,v) for v in u) for k,u in laws.items()}
        def entries():
            if leaf:
                for pos in product(range(h+int(not force)),repeat=len(ids)):
                    sets=tuple(sum(1<<j for j,y in zip(ids,pos) if y<=i) for i in range(h))
                    charge=tuple(12*m*cost(z)//time for z,time in zip(sets,dates))
                    yield sets,charge,sets
            else:
                for u,v in product(ma,mb):
                    orig=tuple(x|y for x,y in zip(u,v))
                    vec=tuple(x+y for x,y in zip(ca[u],cb[v]))
                    candidate=tuple(x|y for x,y in zip(ma[u],mb[v]))
                    yield orig,vec,candidate
        raw={}
        prices={}
        representatives={}
        for sets,charge,candidate in entries():
            if max(charge)>cap:
                continue
            k=charge,tuple(bins[z] for z in candidate)
            raw[sets]=k
            prices[sets]=charge
            if k not in representatives or keep_last:
                representatives[k]=candidate
        assert raw
        mapped={chain:representatives[k] for chain,k in raw.items()}
        records['all_chains']+=len(raw)
        records['surviving_chains']+=len(representatives)
        for original,witness in mapped.items():
            assert prices[original]==prices[witness]
            assert all(12*cost(z)<=16*b for z,b in zip(witness,dates))
            assert all((x&y)==x for x,y in zip(witness,witness[1:]))
            if force:
                assert witness[-1]==columns
            any_change=False
            for x,y in zip(original,witness):
                for v,w in zip(laws[x][int(not d):],laws[y][int(not d):]):
                    assert max(v,w)*q**sub<=min(v,w)*(q+1)**sub
                    if max(v,w):
                        records['positive_checks']+=1
                    else:
                        records['zero_checks']+=1
                    if v!=w:
                        any_change=True
                        ratio=max(ratio,Fraction(max(v,w),min(v,w)))
            if any_change:
                records['probability_changes']+=1
        return ids,sub,mapped,prices,laws,truth
    ids,sub,mapped,prices,law,_=trace(tree)
    assert sorted(ids)==list(range(n)) and sub==2*m-1
    def score(chain):
        def unresolved(mask):
            values=law[mask]
            return sum(values[:(1<<d)-1]) if d else values[3]
        weights=[(0 if force else 13*v) if j==h-1 else v for j,v in enumerate(dates)]
        return sum(u*unresolved(v) for u,v in zip(weights,chain))
    complete_set=[u for u in mapped if all(cost(z)<=b for z,b in zip(u,dates))]
    assert complete_set
    original=min(map(score,complete_set))
    trimmed=min(map(score,set(mapped.values())))
    assert 12*trimmed<=13*original
    assert ratio<=Fraction(13,12)
    return records,ratio,smallest

def scenarios():
    # Three count-table leaves, including a module with two distinct types.
    a=((0,1),lambda x:x[0]&x[1])
    b=((2,3),lambda x:x[2]|x[3])
    c=((4,5,6),lambda x:int(x[4]+x[5]==x[6]))
    for i in range(8):
        D=100000
        vector=([1,2,D-1,D-2,1,D-1,D//2] if i==7 else
                [D//2 + j+i for j in (0,1,-2,2,2,1,3)])
        ps=[(D-z,z) for z in vector]
        prices=[12000+z for z in (0,2,3,-1,1,2,3)]
        force=i in (5,6)
        start=12000*(7 if force else 3)
        dates=[start,13*start//12]
        if i%3==1:
            dates.append(13*dates[-1]//12)
        tree=((a,b,(6,8,14,1)[i%4]),c,(6,8,14,11,9,1,13,8)[i])
        yield ps,tree,0,prices,dates,force,bool(i%2)
    # Pairs of nearly exchangeable, independent three-color dice.
    d=3
    for i in range(4):
        base=30000
        probs=[(base+j,base-2*j,base+j) for j in range(6)]
        leaves=[((j,),None) for j in range(6)]
        tree=(((leaves[0],leaves[1],0),leaves[2],0),((leaves[3],leaves[4],0),leaves[5],0),0)
        force=i>1
        start=12000*(6 if force else 4)
        dates=[start,13*start//12]
        if i==0:
            dates.append(13*dates[-1]//12)
        yield probs,tree,d,[12000+5*j for j in range(6)],dates,force,bool(i%2)


def run():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    results={}
    for name,d in (("binary",0),("coupon",3)):
        counts=Counter()
        high,low=Fraction(1),Fraction(1)
        for data in scenarios():
            if data[2]!=d:
                continue
            stats,r,s=solve(*data)
            counts.update(stats)
            high=max(high,r)
            low=min(low,s)
        assert counts['probability_changes'] and high>1
        counts["largest_ratio_ppm_up"]=-(-high.numerator*10**6//high.denominator)
        counts["least_positive_mass"]=str(low)
        results[name]=dict(counts)
    return results


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
