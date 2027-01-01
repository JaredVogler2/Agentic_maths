"""Small fair read-once systems. Enumerate gates up to a duality and relabeling.

No skips. Optimize both strategies by integer recursions with denominator 2**n.
Independently verify selected cases against labelled truth tables.
"""
from fractions import Fraction as F
from functools import cache
from itertools import permutations
from math import factorial
import json

LEAF=(2,())
ZERO=(0,())
ONE=(1,())
# 3 denotes a disjunction. 4 denotes a conjunction.


@cache
def size(f):
    return int(f==LEAF)+sum(size(g) for g in f[1])


def combine(gate,children):
    flat=[]
    win=ONE if gate==3 else ZERO
    for t in children:
        if t==win:return win
        if t[0]==gate:flat.extend(t[1])
        elif t[0]>=2:flat.append(t)
    if not flat:return ZERO if gate==3 else ONE
    if len(flat)==1:return flat[0]
    return gate,tuple(sorted(flat))


@cache
def dual(f):
    k,g=f
    if k<=1:return ONE if f==ZERO else ZERO
    if k==2:return f
    return (7-k,tuple(sorted(dual(v) for v in g)))


@cache
def shapes(n):
    """Take a disjunction over a multiset of opposite-rooted children."""
    if n==1:return (LEAF,)
    @cache
    def build(total,limit):
        if not total:return ((),)
        return tuple((x,)+tail
                     for j in range(1,min(n-1,total)+1)
                     for v in shapes(j) for x in (dual(v),) if x>=limit
                     for tail in build(total-j,x))
    out=tuple((3,row) for row in build(n,LEAF))
    build.cache_clear()
    assert len(set(out))==len(out)
    return out


@cache
def actions(f):
    """All distinct pairs of residual formulas realizable by one probe."""
    if f==LEAF:return ((ZERO,ONE),)
    kind,g=f
    assert kind>=3
    choices=set()
    for i,x in enumerate(g):
        if i and g[i-1]==x:continue
        rest=g[:i]+g[i+1:]
        for l,r in actions(x):
            choices.add((combine(kind,rest+(l,)),combine(kind,rest+(r,))))
    return tuple(sorted(choices))


@cache
def adaptive(f):
    if f[0]<2:return 0
    if f[0]==4:return adaptive(dual(f))
    n=size(f)
    return (1<<n)+min((adaptive(x)<<(n-1-size(x)))+(adaptive(y)<<(n-1-size(y)))
                      for x,y in actions(f))


def certificates(f):
    """At each disclosed subset count assignments forcing zero or one."""
    if f==LEAF:return (0,1),(0,1)
    k,sub=f
    assert k in (3,4)
    neg,pos=[1],[0]
    total=1
    for child in sub:
        z,o=certificates(child)
        if k==4:z,o=o,z
        neg=[i*j for j in z for i in neg]
        pos=[m*len(z)+j*(total-m) for j in o for m in pos]
        total*=len(z)
    return (neg,pos) if k==3 else (pos,neg)


def fixed(f):
    z,o=certificates(f)
    total=len(z)
    n=size(f)
    assert total==1<<n and z[-1]+o[-1]==total
    v=[0]*total
    ways=[0]*total
    ways[-1]=1
    for s in range(total-2,-1,-1):
        remaining=total-1-s
        best=(n+1)*total
        hits=0
        while remaining:
            bit=remaining&-remaining
            nxt=s+bit
            a=v[nxt]
            if a<best:
                best=a
                hits=ways[nxt]
            elif a==best:
                hits+=ways[nxt]
            remaining-=bit
        unresolved=total-z[s]-o[s]
        assert unresolved>0
        v[s]=unresolved+best
        ways[s]=hits
    order=[]
    state=0
    for step in range(n):
        j=min((v[state+(1<<i)],i) for i in range(n) if not state>>i&1)[1]
        state+=1<<j
        order.append(j)
    assert 1<=ways[0]<=factorial(n)
    return v[0],ways[0],order


def display(f):
    return "x" if f==LEAF else "("+("|" if f[0]==3 else "&").join(map(display,f[1]))+")"


def truth_check(f,ad,fx,count,order):
    """Independent state recursion. Use the truth table, including irrelevant tests."""
    n=size(f)
    total=2**n
    positions=range(n)
    def truth(g,x):
        if g==LEAF:return next(x)
        vals=[truth(h,x) for h in g[1]]
        return any(vals) if g[0]==3 else all(vals)
    values=[truth(f,iter([(row>>i)&1 for i in positions])) for row in range(total)]
    # bit i of a big mask represents row i
    ones=sum((1<<j) for j in range(total) if values[j])
    universe=(1<<total)-1
    bit=[sum((1<<j) for j in range(total) if (j>>i)&1) for i in positions]
    @cache
    def best(rows):
        if rows&ones in (0,rows):return 0
        ans=(n+1)*total
        for index in bit:
            above=rows&index
            if above and above!=rows:
                ans=min(ans,best(above)+best(rows^above))
        return rows.bit_count()+ans
    assert best(universe)==ad
    states=best.cache_info().currsize
    best.cache_clear()
    # Independent fixed-order recursion by tracking the unfinished subcubes.
    # Evaluate every possible next disclosure exactly once per prefix set.
    @cache
    def unresolved(mask):
        if not mask:return (universe,)
        prev=unresolved(mask&(mask-1))
        col=bit[(mask&-mask).bit_length()-1]
        return tuple(part for rows in prev for part in (rows&col,rows&~col)
                     if part&ones not in (0,part))
    u=[sum(block.bit_count() for block in unresolved(s)) for s in range(total)]
    unresolved.cache_clear()
    costs=[0]+[(n+1)*total]*(total-1)
    ways=[1]+[0]*(total-1)
    for s in range(total-1):
        for i in positions:
            if not s>>i&1:
                d=s+(1<<i)
                new=costs[s]+u[s]
                if new<costs[d]:costs[d],ways[d]=new,ways[s]
                elif new==costs[d]:ways[d]+=ways[s]
    assert (costs[-1],ways[-1])==(fx,count)
    if n<=6:
        exhaustive=[sum(u[sum(1<<i for i in p[:k])] for k in positions)
                    for p in permutations(positions)]
        assert min(exhaustive)==fx and exhaustive.count(fx)==count
    path=sum(u[sum(1<<i for i in order[:k])] for k in positions)
    assert path==fx
    return states


def run(top=11,verbose=False):
    report=[]
    for n in range(1,top+1):
        row=shapes(n)
        best=F(0)
        winners=[]
        checks=states=0
        for f in row:
            a=adaptive(f)
            b,num,order=fixed(f)
            assert a<=b
            r=F(b,a)
            if r>best:best,winners=r,[]
            if r==best:winners.append((f,a,b,num,order))
            if n<=7:
                states+=truth_check(f,a,b,num,order)
                checks+=1
        if n>7:
            for values in winners:
                states+=truth_check(*values)
                checks+=1
        f,a,b,num,order=winners[0]
        item={"n":n,"shapes":len(row),"max_ratio":str(best),
              "attaining_shapes":len(winners),"representative":display(f),
              "adaptive":str(F(a,2**n)),"fixed":str(F(b,2**n)),
              "best_fixed_orders":num,"first_example_order_zero_based":order,
              "truth_table_retests":checks,"truth_recursion_states":states}
        report.append(item)
        if verbose:
            import sys
            print(item,file=sys.stderr,flush=True)
    return report


if __name__=="__main__":
    if not __debug__:raise SystemExit("Run without -O")
    print(json.dumps(run(),indent=2))
