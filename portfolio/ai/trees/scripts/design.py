"""Exact certificates for static selectable-rank tries.

Coordinates 0,...,k-1 are selectable. The remaining symbol k is a pooled
unselectable tail, which may have zero mass. Trees omit the empty root.
"""
from fractions import Fraction as F
from functools import lru_cache
from heapq import heappop, heappush
from math import lcm, prod

import numpy as np
from scipy.optimize import linprog


def key(path):
    return (len(path), path)


def ordered(tree):
    return tuple(sorted(tree, key=key))


def feasible(tree, k, depth):
    t = set(tree)
    return len(t)==len(tree) and all(
        0<len(v)<=depth and all(0<=x<k for x in v)
        and (len(v)==1 or v[:-1] in t) for v in t
    )


def reward(tree, path):
    for n in range(len(path)):
        if path[:n+1] not in tree:
            return n
    return len(path)


def support(tree, k, depth):
    """All first exits and complete hits, including zero-probability ones."""
    keep = set(tree)
    leaves = []
    for parent in ((),) + tree:
        if len(parent)==depth:
            leaves.append((parent,depth))
        else:
            for label in range(k+1):
                v = parent + (label,)
                if v not in keep:
                    leaves.append((v,len(parent)))
    return leaves


def threshold(M, c, budget=None):
    """Strict additive threshold. Verify feasibility for missing tail edges."""
    k = len(c[0])-1
    output = []
    stack = [((),0)]
    while stack:
        parent, cost = stack.pop()
        t = len(parent)
        if t==len(c):
            continue
        for j in range(k+1):
            w = cost+c[t][j]
            if t+w<M:
                if j==k:
                    raise ValueError("The certificate would require a pooled tail")
                v = parent+(j,)
                output.append(v)
                if budget is not None and len(output)>budget:
                    raise ValueError("Budget insufficient")
                stack.append((v,w))
    return ordered(output)


def sorted_marginals(q):
    """Sort selectable labels only. Keep the last symbol pooled."""
    k = len(q[0])-1
    labels = tuple(tuple(sorted(range(k),key=lambda j:(-row[j],j)))+(k,)
                   for row in q)
    relabeled = tuple(tuple(row[j] for j in perm) for row,perm in zip(q,labels))
    return relabeled, labels


def restore(tree, labels):
    return ordered(tuple(labels[t][j] for t,j in enumerate(v)) for v in tree)


def ideals(k, depth, budget):
    """Rank down-sets. Enumerate once up to the requested size."""
    T = {frozenset()}
    for b in range(budget):
        next_t = set()
        for s in T:
            for parent in ((),*s):
                if len(parent)==depth:
                    continue
                for j in range(k):
                    child = parent+(j,)
                    if child in s:
                        continue
                    if all(x==0 or child[:i]+(x-1,)+child[i+1:] in s
                           for i,x in enumerate(child)):
                        next_t.add(s|{child})
        if not next_t:
            break
        T = next_t
    return sorted(map(ordered,T))


@lru_cache(maxsize=12000)
def matrix(tree,k,depth):
    assert feasible(tree,k,depth)
    exits = support(tree,k,depth)
    A = np.zeros(((k+1)*depth,len(exits)),dtype=np.int64)
    cost = np.zeros(len(exits),dtype=np.int64)
    for i,(v,r) in enumerate(exits):
        for d,x in enumerate(v):
            A[(k+1)*d+x,i] = 1
        cost[i] = r
    return A,cost


def rational(x):
    return F(float(x)).limit_denominator(1_000_000)


@lru_cache(maxsize=120000)
def checked_flow(tree,q,certificate=False):
    """Solve a small LP, then check both optima in exact rational arithmetic.

    q contains integer counts with the same denominator n at all depths.
    Reconstructed primal and dual values are checked by integer products.
    The data scale in the supplied experiments fits the guards below.
    """
    depth,k = len(q),len(q[0])-1
    n = sum(q[0])
    assert n>0 and all(len(row)==k+1 and min(row)>=0 and sum(row)==n for row in q)
    A,cost = matrix(tree,k,depth)
    rhs = np.array(q,dtype=np.int64).reshape(-1)
    lp = linprog(cost,A_ub=A,b_ub=rhs,A_eq=np.ones((1,len(cost))),b_eq=[n],
                 method="highs-ds")
    if not lp.success:
        raise ArithmeticError(lp.message)
    # Zero and integer coordinates dominate these sparse solutions.
    def rat(x):
        return F(round(x)) if abs(x-round(x))<1e-9 else rational(x)
    x = tuple(map(rat,lp.x))
    c = tuple(map(rat,-lp.ineqlin.marginals))
    M = rat(lp.eqlin.marginals[0])
    L = lcm(*(u.denominator for u in x+c+(M,)))
    # No signed 64 bit products are allowed without an elementary size bound.
    if L*max(1,depth)*max(1,n)*max(len(x),len(c))*max(1,max(map(abs,c)),abs(M)) >= 2**60:
        raise ArithmeticError("Certificate requires larger integer arithmetic")
    assert min(x)>=0 and min(c)>=0 and sum(x)==n
    w = np.array([int(u*L) for u in x],dtype=np.int64)
    v = np.array([int(u*L) for u in c],dtype=np.int64)
    assert np.all(A@w <= L*rhs)
    assert np.all(int(M*L)-A.T@v <= L*cost)
    assert int(cost@w) == n*int(M*L)-int(rhs@v)
    value = F(int(cost@w),L*n)
    if not certificate:
        return value
    rows = []
    for d in range(depth):
        row = c[d*(k+1):(d+1)*(k+1)]
        shift = min(row)
        M -= shift
        rows.append(tuple(x-shift for x in row))
    assert 0<=M<=depth
    necessary = threshold(M,rows,len(tree))
    assert set(necessary)<=set(tree)
    assert M - sum(F(i*j,n) for row,counts in zip(rows,q) for i,j in zip(row,counts)) == value
    return value,M,tuple(rows),x


def product_value(tree,q):
    n = sum(q[0])
    return sum((F(prod(q[d][j] for d,j in enumerate(v)),n**len(v)) for v in tree),F(0))


def best_first(k,depth,budget,mass):
    """Top prefix masses, with shorter prefixes first at ties."""
    queue = []
    def extend(p):
        if len(p)<depth:
            for j in range(k):
                v = p+(j,)
                heappush(queue,(-mass(v),len(v),v))
    extend(())
    out = []
    while queue and len(out)<budget:
        v = heappop(queue)[2]
        out.append(v)
        extend(v)
    return ordered(out)


def product_tree(q,budget):
    return best_first(len(q[0])-1,len(q),budget,lambda v:product_value((v,),q))


def empirical_tree(samples,k,budget):
    return best_first(k,len(samples[0]),budget,
                      lambda v:sum(p[:len(v)]==v for p in samples))


def empirical_value(tree,samples):
    return F(sum(reward(tree,p) for p in samples),len(samples))


def solve(q,budget,candidates=None):
    """Choose a pure robust optimum, then prefer higher independent mass."""
    sorted_q,labels = sorted_marginals(q)
    k,depth = len(q[0])-1,len(q)
    all_trees = ideals(k,depth,budget) if candidates is None else candidates
    best_key = None
    for tree in all_trees:
        value = checked_flow(tree,sorted_q)
        if best_key and value<best_key[0]:
            continue
        priority = (value,product_value(tree,sorted_q))
        if best_key is None or priority>best_key:
            best_key, best = priority,tree
    actual = restore(best,labels)
    value,M,c,_ = checked_flow(actual,q,certificate=True)
    assert value == best_key[0]
    # Sorting penalties by mass yields an explicit ordered threshold optimum.
    costs = tuple(tuple(sorted(row[:-1]))+(row[-1],) for row in c)
    canonical = threshold(M,costs,len(actual))
    assert checked_flow(canonical,sorted_q)==value
    return actual, value, len(all_trees)


def shifted(q, radius_count):
    """Stochastically worsen each row in its CURRENT order within TV radius.

    The row total is n. The total variation radius is radius_count/n.
    Remove mass starting with the first coordinate and send it to the tail.
    """
    if radius_count < 0:
        raise ValueError("Negative total variation radius")
    out = []
    for row in q:
        z = list(row)
        r = radius_count
        for i in range(len(row)-1):
            take = min(r,z[i])
            r -= take
            z[i] -= take
            z[-1] += take
        out.append(tuple(z))
    return tuple(out)


def solve_tv(center,budget,radius_count,candidates=None):
    """Keep the center's label order, even if the shifted row is unsorted."""
    q,labels = sorted_marginals(center)
    risk = shifted(q,radius_count)
    pool = candidates if candidates is not None else ideals(len(q[0])-1,len(q),budget)
    priority = None
    for tree in pool:
        v = checked_flow(tree,risk)
        if priority and v<priority[0]:
            continue
        k = (v,product_value(tree,q))
        if priority is None or k>priority:
            priority,best = k,tree
    return restore(best,labels),priority[0],len(pool)

