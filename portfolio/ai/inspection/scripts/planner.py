"""Reference implementation of Theorem 1e with exact rational arithmetic.

The degree is large. Use small instances only. No external packages.
A Module contains groups of zero-based test indices and the output at
each tuple of success counts. Gate tables use (left, right) pairs.
Tests can differ in both cost and probability in the same group.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from math import prod, ceil
from bisect import bisect_right
from collections import defaultdict


@dataclass
class Module:
    groups: tuple
    table: dict


@dataclass
class Gate:
    left: object
    right: object
    table: dict


def parts(tree):
    if isinstance(tree, Module):
        return [tree]
    return parts(tree.left) + parts(tree.right)


def indices(module):
    return tuple(k for g in module.groups for k in g)


def mask(tests):
    return sum(1 << i for i in tests)


def selected(m, n):
    return tuple(i for i in range(n) if m & (1 << i))


def state(module, observed, p):
    """Exact probabilities of fixed-zero, fixed-one, unresolved."""
    distributions = []
    for group in module.groups:
        weights = [F(1)]
        for i in group:
            if observed & (1 << i):
                q = p[i]
                weights = [a*(1-q)+b*q for a, b in
                           zip(weights+[F(0)], [F(0)]+weights)]
        distributions.append(weights)
    masses = [F(0), F(0), F(0)]
    for counts in product(*(range(len(w)) for w in distributions)):
        choices = [range(c, c+len(group)-len(w)+2) for c, group, w in
                   zip(counts, module.groups, distributions)]
        image = {module.table[t] for t in product(*choices)}
        pos = next(iter(image)) if len(image)==1 else 2
        masses[pos] += prod(w[c] for w,c in zip(distributions,counts))
    assert sum(masses)==1
    return tuple(masses)


def merge(table, left, right):
    out = [F(0), F(0), F(0)]
    choices = ((0,), (1,), (0,1))
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            image = {table[z] for z in product(choices[i],choices[j])}
            out[next(iter(image)) if len(image)==1 else 2] += x*y
    assert sum(out)==1
    return tuple(out)


def oracle(root, p):
    """A probability query for one fixed set. No optimization."""
    if isinstance(root, Module):
        return lambda s: state(root,s,p)
    u, v = oracle(root.left,p), oracle(root.right,p)
    return lambda s: merge(root.table,u(s),v(s))


def exact_cost(order, costs, risk):
    tot, checked = F(0), 0
    for k in order:
        tot += costs[k]*risk(checked)[-1]
        checked |= 1 << k
    return tot


def describe_one(group, step, limit, ell, force):
    """Two end descriptions and their minimum number of blocks."""
    size = len(group)
    forward, backward = [], []
    for i in range(0,size,step):
        forward.append(mask(group[i:i+step]))
        backward.append(mask(group[max(0,size-i-step):size-i]))
    covered = mask(group)
    words = {}
    for l in range(min(limit,len(forward))+1):
        for r in range(min(limit-l,len(backward))+1):
            segs = forward[:l]+backward[:r]
            for labels in product(range(ell),repeat=l+r):
                arr = [0]*ell
                for t,g in zip(labels,segs):
                    arr[t] |= g
                for k in range(1,ell):
                    arr[k] |= arr[k-1]
                if not force or arr[-1]==covered:
                    key=tuple(arr)
                    words[key]=min(words.get(key,limit),l+r)
    yield from words.items()


def chain_menus(module, costs, p, dates, delta, K, force, direct=True):
    """Enumerate a polynomial list. A fixed-size shortcut is used for tiny modules."""
    n = len(p)
    ell, a, b = len(dates), dates[0], dates[-1]
    low = delta*a/n
    high = (1+delta)*b
    cheap = mask(i for i in indices(module) if costs[i]<low)
    bygroup = defaultdict(list)
    for g,group in enumerate(module.groups):
        for i in group:
            if low<=costs[i]<=b:
                u=low
                while u<costs[i]:
                    u *= 1+delta
                bygroup[g,u].append(i)
    L = len(bygroup)
    base = (cheap,)*ell
    if not L:
        yield base
        return
    possible = tuple(i for v in bygroup.values() for i in v)
    if direct and (ell+int(not force))**len(possible)<=200000:
        for labels in product(range(ell+int(not force)),repeat=len(possible)):
            yield tuple(cheap|mask(i for i,t in zip(possible,labels) if t<=j) for j in range(ell))
        return
    # The actual ratio b/a can replace its uniform upper bound.
    eta = delta*a/(4*b)
    Q = ceil(2*L+8*K*L/eta)
    B, seen = F(1), set()
    while True:
        plans = {base: 0}
        for (_,u), members in bygroup.items():
            step=max(1,int(eta*B/(4*K*L*u)))
            group=sorted(members,key=lambda i:(p[i],i))
            union={}
            for chain,t in describe_one(group,step,Q,ell,force):
                for prior,k in plans.items():
                    if t+k>Q:
                        continue
                    c=tuple(v|w for v,w in zip(chain,prior))
                    union[c]=min(union.get(c,Q),t+k)
            plans=union
        for c in plans:
            if c not in seen:
                yield c
                seen.add(c)
        if B>=high:
            break
        B *= 2


def solve_window(root, costs, p, dates, weights, delta, K, force=False, direct=True):
    n = len(costs)
    m = len(parts(root))
    ell = len(dates)
    lam = 1+delta/(4*m)
    D = prod(prob.denominator for prob in p)
    thresholds = [F(1)]
    while thresholds[-1]*D>1:
        thresholds.append(thresholds[-1]/lam)
    thresholds.reverse()

    @lru_cache(None)
    def bins(law):
        return tuple(bisect_right(thresholds,v) for v in law)

    @lru_cache(None)
    def price(s):
        return sum((costs[k] for k in selected(s,n)), F(0))

    cap = int((1+3*delta)*m/delta)

    def trim(node):
        pool = {}
        if isinstance(node,Module):
            @lru_cache(None)
            def evaluate(s):
                return state(node,s,p)
            charges = [{} for j in dates]
            def charge(j,s):
                if s not in charges[j]:
                    charges[j][s] = int(price(s)*m/(delta*dates[j]))
                return charges[j][s]
            for chain in chain_menus(node,costs,p,dates,delta,K,force,direct):
                c=tuple(charge(j,s) for j,s in enumerate(chain))
                if max(c)>cap:
                    continue
                v=tuple(evaluate(s) for s in chain)
                key=(c,tuple(map(bins,v)))
                pool.setdefault(key,(chain,c,v))
        else:
            left,right=trim(node.left),trim(node.right)
            @lru_cache(None)
            def join(x,y):
                return merge(node.table,x,y)
            for (a,b,u),(d,e,v) in product(left,right):
                c=tuple(x+y for x,y in zip(b,e))
                if max(c)>cap:
                    continue
                z=tuple(join(x,y) for x,y in zip(u,v))
                key=(c,tuple(map(bins,z)))
                if key not in pool:
                    pool[key]=(tuple(x|y for x,y in zip(a,d)),c,z)
        assert pool
        return tuple(pool.values())

    def evaluate_score(item):
        chain,_,v=item
        return sum(w*y[-1] for w,y in zip(weights,v)), chain

    score, sets = min(map(evaluate_score,trim(root)))
    assert len(sets)==ell
    assert all(price(s)<=(1+4*delta)*u for s,u in zip(sets,dates))
    assert all(x&y==x for x,y in zip(sets,sets[1:]))
    assert not force or sets[-1]==(1<<n)-1
    return score, sets


def grid(costs, delta):
    b=[F(1)]
    while b[-1]<sum(costs):
        b.append(b[-1]*(1+delta))
    return tuple(b)


def schedules(dates,K):
    T=len(dates)-1
    # If the complete grid fits in a window, zero restart cost suffices.
    for offset in (range(K) if T>=K else [T]):
        lb=0
        windows=[]
        for ub in list(range(offset,T,K))+[T]:
            weights=tuple(dates[i+1]-dates[i]+(dates[i] if i==ub else 0)
                          if i<T else F(0) for i in range(lb,ub+1))
            windows.append((dates[lb:ub+1],weights,ub==T))
            lb=ub+1
        yield windows


def plan(root, costs, probabilities, epsilon=F(1), direct=True):
    costs=tuple(map(F,costs))
    probs=tuple(map(F,probabilities))
    n=len(costs)
    assert 0<epsilon<=1 and len(probs)==n and min(costs)>=0
    assert all(0<x<1 for x in probs)
    assert sorted(i for leaf in parts(root) for i in indices(leaf))==list(range(n))
    free=mask(i for i,c in enumerate(costs) if c==0)
    risk=oracle(root,probs)
    if risk(free)[-1]==0:
        return selected(free,n)+selected(((1<<n)-1)^free,n), F(0), F(0)
    unit=min(c for c in costs if c>0)
    norm=tuple(c/unit for c in costs)
    delta=F(epsilon)/12
    K=ceil(1/delta**2)
    dates=grid(norm,delta)

    def candidate(windows):
        bound=risk(free)[-1]
        order=list(selected(free,n))
        seen=free
        for b,w,last in windows:
            added,chain=solve_window(root,norm,probs,b,w,delta,K,last,direct)
            bound+=added
            for s in chain:
                order.extend(selected(s&~seen,n))
                seen |= s
        assert sorted(order)==list(range(n))
        return unit*(1+4*delta)*bound, tuple(order)

    bound,order=min(candidate(windows) for windows in schedules(dates,K))
    actual=exact_cost(order,costs,risk)
    assert actual<=bound
    return order,actual,bound
