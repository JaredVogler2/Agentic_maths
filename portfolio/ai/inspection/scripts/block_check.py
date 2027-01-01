"""Exact tests of coarse block expansion without materializing long words.

The inputs are run-length encodings of feasible labels. Work directly with
unions of integer intervals. Only Python's standard library is required.
"""
from collections import Counter
from fractions import Fraction as F
from math import ceil
from random import Random
import json


def run_word(ell,unused,seed):
    rng=Random(seed)
    # Insert each new, later date as one run into an earlier word. This
    # realizes the forbidden-triple condition with nontrivial nesting.
    word=[(0,rng.randrange(10,100))]
    for j in range(1,ell):
        i=rng.randrange(len(word))
        k,r=word.pop(i)
        x=rng.randint(1,r-1) if r>1 else 0
        mid=[(j,rng.randrange(10,100))]
        if x:
            mid.insert(0,(k,x))
        mid.append((k,r-x))
        word[i:i]=mid
    if unused:
        i=rng.randrange(1,len(word)) if len(word)>1 else 1
        word.insert(i,(ell,0))
    return word


def union(intervals):
    out=[]
    for a,b in sorted(intervals):
        assert a<b
        if out and a<=out[-1][1]:
            out[-1]=(out[-1][0],max(b,out[-1][1]))
        else:
            out.append((a,b))
    return out


def one(ell,L,power,style):
    r=F(13,12)
    K=144
    R=r**(ell-1)
    eta=F(1,48*R)
    arrays=[]
    gaps=(0,1,2**(power-4))
    for k in range(L):
        gap=gaps[(style+k)%3]
        word=run_word(ell,gap,22558+power*17+193*style+13*k)
        # Alternate very large groups with a group of only a few hundred.
        factor=(1<<power) if not k%3==2 else 1
        word=[(v,t*factor if v<ell else gap) for v,t in word]
        starts=[0]
        for v,z in word:
            starts.append(starts[-1]+z)
        g=next((i for i,(v,z) in enumerate(word) if v==ell),len(word))
        left=starts[g]
        right=starts[-1]-starts[min(g+1,len(word))]
        assert left+right+gap==starts[-1]
        positions={}
        for i,(v,t) in enumerate(word):
            if v in positions:
                assert min(vv for vv,_ in word[positions[v]:i+1])>=v
            positions[v]=i
        assert len(word)<=2*ell+1
        arrays.append((word,starts,left,right))
    # Include one cheap test (price 1) and one excluded test (price > b).
    n=sum(x[1][-1] for x in arrays)+2
    a=F(1)
    while a<=12*n:
        a*=r
    low=a/(12*n)
    b=R*a
    rates=[low*r**(2*i) for i in range(L)]
    U=sum((l+s)*v for (_,t,l,s),v in zip(arrays,rates))
    assert 1<U<=a and max(rates)<=b
    B=1
    while B<U:
        B*=2
    assert B<2*U<=2*r*b
    Q=ceil(2*L+8*K*L/eta)
    count=Counter(modules=1,groups=L)
    paid=[0]*ell
    inflation=[0]*ell
    blocks=0
    for (word,starts,left,right),v in zip(arrays,rates):
        size=starts[-1]
        m=max(1,int(eta*B/(4*K*L*v)))
        count['coarse_groups' if m>1 else 'singletons']+=1
        fl,fr=ceil(F(left,m)),ceil(F(right,m))
        blocks+=fl+fr
        if left and right and m*(fl+fr)>size:
            count['overlapping_ends']+=1
        for date in range(ell):
            before=[]
            after=[]
            for i,(z,t) in enumerate(word):
                if z>date:
                    continue
                lo,hi=starts[i],starts[i+1]
                before.append((lo,hi))
                if hi<=left:
                    after.append((m*(lo//m),min(size,m*((hi+m-1)//m))))
                else:
                    assert lo>=size-right
                    after.append((max(0,size-m*((size-lo+m-1)//m)),size-m*((size-hi)//m)))
            envelope=union(after)
            assert union(before+after)==envelope
            active=sum(t-s for s,t in before)
            delta=sum(t-s for s,t in envelope)-active
            assert 0<=delta<=4*ell*m
            if m==1:
                assert delta==0
            assert delta*v<=eta*B/L
            count['group_dates']+=1
            count['strict_expansions']+=int(delta>0)
            inflation[date]+=delta*v
            paid[date]+=active*v
    assert blocks<=Q and paid[-1]==U
    for j in range(ell):
        assert inflation[j]<=eta*B
        assert paid[j]+inflation[j]+1<=F(15,12)*a*r**j
    return count,n


def run():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result=Counter()
    sizes=[]
    for ell in (1,4,13,144):
        for L in (1,3,9):
            for power in (8,25,43):
                for style in range(2):
                    stats,n=one(ell,L,power,style)
                    result.update(stats)
                    sizes.append(n)
    assert result['overlapping_ends'] and result['strict_expansions']
    result['largest_implicit_test_count']=max(sizes)
    return dict(result)


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
