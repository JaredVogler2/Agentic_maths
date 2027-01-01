"""SUBSET SUM reduction checks for HARDNESS.md. Uses Python integers only.

Bit sizes are material, so all thresholds are computed after exact scaling.
The exhaustive subset and permutation optimizations are for tiny examples.
"""
from collections import Counter
from fractions import Fraction as Fq
from math import ceil, lcm
from itertools import product
import json
from random import Random

from cache_check import tree,edges,order_score
from cache_retest import token


def build(w,T,switch,binary,dummy,b=Fq(11,100)):
    m=len(w)
    assert b>0 and (not dummy or b==Fq(11,100))
    base_b=b if b<=Fq(1,4) else Fq(11,100)
    g=ceil(4*(b-base_b))
    price=(b-base_b)/g if g else Fq()
    z=base_b*100/11
    n=6*m+4+int(dummy)+3*g
    Q=16*(m+1)
    N=Q**m
    Z=8*(m+1)*sum(w)+1
    bases=[Z*(N+Q**j) for j in range(m)]
    values=[v for x,t in zip(bases,w) for v in (x,x+t)]
    L=sum(values)
    threshold=sum(bases)+T
    E=1000*n*L
    sign=1 if switch else -1
    F=E*(L-threshold)-sign
    scale=n*n*lcm(z.denominator,price.denominator)
    H=10000*F*L*scale
    alpha=E*int(z*scale)
    beta=100*alpha*L
    budget=int((1+b)*H)
    stem=int(z*H/10)
    assert budget==(1+b)*H
    assert beta*L*100<7*H and z*H/100==beta*(L-threshold)-beta*sign//E
    assert 3*n*n*100*n < alpha
    groups=[]
    child=[[0,1]]
    before=99*H//100
    groups.append((before,[0,1]))
    for i,z in enumerate(values):
        j=2+3*i
        child.append([j,j+1,j+2])
        groups.append((stem+beta*z,child[-1]))
        groups.append((4*H//5-stem+2*alpha*z,[j,j+1]))
    j=2+6*m
    groups.append((stem,range(j)))
    groups.append((4*H//5,[j,j+1]))
    h=[H]*(j+2)+([budget] if dummy else [])
    root=[list(range(j)),[j,j+1]]
    for extra in range(g):
        k=len(h)
        h.extend([H]*3)
        root.append([k,k+1,k+2])
        groups += [(int(price*H),root[-1]),(999*H//1000,[k,k+1])]
    assert len(h)==n
    base=tree(h,groups)

    # Refine high degree while retaining the original depths of the children.
    def split(children,depth,old):
        if len(children)<=1:
            return
        if depth>old:
            groups.append((depth,sum(children,[])))
        k=len(children)//2
        split(children[:k],depth+1,old)
        split(children[k:],depth+1,old)
    if binary:
        split(child,stem,stem)
        split(root,0,0)
    refined=tree(h,groups)
    return dict(m=m,n=n,W=w,T=T,b=b,g=g,threshold=threshold,values=values,base=base,
                tree=refined,alpha=alpha,beta=beta,H=H,budget=budget,
                switch=switch,dummy=dummy,binary=binary)


def decision(data,stats):
    m=data['m']
    H=data['H']
    beta=data['beta']
    alpha=data['alpha']
    values=data['values']
    f=data['n']
    base_tree=data['base']
    plain=edges(*base_tree)
    refined=edges(*data['tree'])
    universal=range(2*m)
    def cost(set_s):
        return sum(values[i] for i in set_s)+sum(values[i]-values[j]
                 for i in set_s for j in range(i) if j not in set_s)
    def order(set_s):
        first=(0,1)+tuple(j for i in reversed(universal) if i not in set_s for j in (3*i+2,3*i+3))
        second=tuple(j for i in reversed(universal) if i in set_s for j in (3*i+2,3*i+3))
        last=tuple(3*i+4 for i in reversed(universal))
        start=6*m+4
        early=tuple(start+3*i+p for i in range(data['g']) for p in [0,1])
        heavy=tuple(start+3*i+2 for i in range(data['g']))
        seq=early+first+(6*m+2,6*m+3)+second+heavy+last
        return seq+((f-1,) if data['dummy'] else ())
    base=order_score(base_tree[0],plain,order(set()),[])[0]
    L0=cost(set(range(0,2*m,2)))
    target=L0+(m+1)*data['T']
    yes=any(sum(x*y for x,y in zip(pattern,data['W']))==data['T']
            for pattern in product([0,1],repeat=m))
    B=data['budget']
    D=O=huge=f*f*max(data['tree'][0])+1
    for mask in range(4**m):
        S=set(i for i in universal if mask>>i&1)
        raw=sum(values[i] for i in S)
        value=cost(S)
        assert (raw>data['threshold'])-(raw<data['threshold'])==(value>target)-(value<target)
        seq=order(S)
        predicted=base+4*alpha*value
        original,_,peak,_=order_score(base_tree[0],plain,seq,[])
        assert original==predicted
        actual,_,need,(other,)=order_score(data['tree'][0],refined,seq,[B])
        if data['dummy'] and peak<=B:
            assert need==B
        if need<=B:
            D=min(D,actual)
        O=min(O,other)
        assert abs(original-actual)*100<=alpha
        assert abs(peak-need)*100*f<=alpha
        assert (need<=B)==(raw>data['threshold'] or (raw==data['threshold'] and not data['switch']))
        stats['tested_subsets']+=1
    K=base+4*alpha*target+2*alpha
    assert D<huge
    if data['switch']:
        assert (D>O)==yes
    else:
        assert D==O and (D<=K)==yes
    stats['instances']+=1
    return dict(weights=data['W'],target=data['T'],answer=yes,mode='price' if data['switch'] else 'cost',
                binary_refinement=data['binary'],tall_leaf=data['dummy'],threshold=K,
                extra_cap='0' if data['dummy'] else str(data['b']),n=data['n'],
                height=H,D=D,O=O)


def optimize(data,answer,stats):
    """Exact costs over all permutations, via direct subset and interval relaxations."""
    h,L=data['tree']
    n=len(h)
    allbits=(1<<n)-1
    B=data['budget']
    rows=[(v,sum(1<<i for i in g)) for v,g in edges(h,L)]
    mass=[sum(v for v,g in rows if g&s) for s in range(allbits+1)]
    unreachable=1+n*n*max(h)
    f=[0]+[unreachable]*allbits
    g=[0]+[unreachable]*allbits
    for s in range(allbits):
        left=allbits^s
        complement_mass=mass[left]-mass[allbits]
        t=n-s.bit_count()
        while left:
            i=left&-left
            v=s|i
            z=(mass[v]-mass[s])*t
            f[v]=min(f[v],f[s]+z)
            if mass[v]+complement_mass<=B:
                g[v]=min(g[v],g[s]+z)
            left-=i
    assert g[-1]==answer['D'],(answer,g[-1])
    other=token(h,L,[B],[g[-1]],f[-1],stats)
    assert other==[answer['O']],(answer,other)
    stats['permutation_optima']+=1


def run():
    stats=Counter()
    examples=[]
    for w,T in [([3],2),([3],3),([2,5],4),([2,5],5)]:
        for switch in [False,True]:
            for binary,dummy in [(False,False),(True,False),(False,True)]:
                data=build(w,T,switch,binary,dummy)
                answer=decision(data,stats)
                if len(w)==1 or (binary and switch):
                    optimize(data,answer,stats)
                    examples.append(answer)
    for b in [Fq(1,10000), Fq(1,4), Fq(13,50), Fq(1,2), Fq(2)]:
        for switch in [False,True]:
            for T in [2,3]:
                data=build([3],T,switch,True,False,b)
                answer=decision(data,stats)
                if data['n']<=13 or (data['n']==16 and switch and T==3):
                    optimize(data,answer,stats)
                    examples.append(answer)
    seed=18345
    rng=Random(seed)
    for m in range(1,6):
        for j in range(2):
            w=[rng.randint(1,15) for _ in range(m)]
            T=rng.randint(1,sum(w))
            for switch in [False,True]:
                decision(build(w,T,switch,bool(j),False),stats)
    return dict(seed=seed,checks=dict(stats),examples=examples)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(json.dumps(run(),indent=2))
