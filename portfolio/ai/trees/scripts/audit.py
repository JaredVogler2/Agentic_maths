"""Oracles and boundary cases independent of the optimization shortcuts."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import prod
import numpy as np
from scipy.optimize import linprog

from .design import (checked_flow, feasible, ideals, product_tree, product_value,
                     restore, shifted, solve, sorted_marginals, support, threshold)


def all_masks(depth):
    """Generate every binary prefix tree by testing every raw node mask."""
    nodes = [p for t in range(1,depth+1) for p in product(range(2),repeat=t)]
    out = []
    for mask in range(1<<len(nodes)):
        chosen = tuple(node for i,node in enumerate(nodes) if mask & (1<<i))
        if all(len(v)==1 or v[:-1] in chosen for v in chosen):
            out.append(chosen)
    return out


def path_score(tree, word):
    return sum(word[:t] in tree for t in range(1,len(word)+1))


def compositions(n):
    return [(i,j,n-i-j) for i in range(n+1) for j in range(n-i+1)]


def direct_two():
    """Enumerate integer 3x3 tables, with the last symbol at each depth pooled."""
    trees = all_masks(2)
    assert len(trees)==25
    n = 5
    count = optima = tables = 0
    cands = {b:ideals(2,2,b) for b in range(7)}
    losses, ground_table = {}, {}
    for tree in trees:
        losses[tree] = np.array([[path_score(tree,(i,j)) for j in range(3)]
                                 for i in range(3)],dtype=np.int64)
    for r in compositions(n):
        groups = defaultdict(list)
        for m in product(*(compositions(x) for x in r)):
            col = tuple(map(sum,zip(*m)))
            groups[col].append(m)
            tables += 1
        assert len(groups)==len(compositions(n))
        for col,couplings in groups.items():
            q = (r,col)
            cc = np.array(couplings,dtype=np.int64)
            counts = {}
            for tree in trees:
                z = int((cc*losses[tree]).sum(axis=(1,2)).min())
                assert checked_flow(tree,q)==F(z,n)
                counts[tree] = z
                count += 1
            ground_table[q] = counts
            _,labels = sorted_marginals(q)
            for b,ideally in cands.items():
                ground = max(z for t,z in counts.items() if len(t)<=b)
                restricted = max(counts[restore(t,labels)] for t in ideally)
                assert ground==restricted
                optima += 1
    # With three symbols, TV is exactly the largest coordinate difference.
    # Integer row/column bands define a network flow polytope at two depths.
    tested_tv = 0
    for center, counts in ground_table.items():
        q,labels = sorted_marginals(center)
        nearby = [z for other,z in ground_table.items()
                  if all(abs(x-y)<=1 for a,b in zip(center,other) for x,y in zip(a,b))]
        worst_all = {t:min(cost[t] for cost in nearby) for t in trees}
        risk = shifted(q,1)
        for b,ideally in cands.items():
            for t in ideally:
                assert worst_all[restore(t,labels)]==ground_table[risk][t]
            optimum = max(v for t,v in worst_all.items() if len(t)<=b)
            assert optimum==max(ground_table[risk][t] for t in ideally)
            tested_tv += 1
    return (f"Two depths: {tables} integer tables, {count} tree-law values, "
            f"{optima} unrestricted versus ordered optima, {tested_tv} TV-stress optima.")


def full_lp(tree,q):
    """Direct joint LP over every word, no first-exit pruning or inequality caps."""
    n = sum(q[0])
    d = len(q)
    r = [tuple(i for i,a in enumerate(row) if a) for row in q]
    words = list(product(*r))
    values = [path_score(tree,w) for w in words]
    rows = [(i,j) for i in range(d) for j in r[i]]
    A = [[int(w[i]==j) for w in words] for i,j in rows]
    b = [q[i][j] for i,j in rows]
    sol = linprog(values,A_eq=A,b_eq=b,method="highs-ds")
    assert sol.success
    x = [F(float(v)).limit_denominator(1_000_000) for v in sol.x]
    y = [F(float(v)).limit_denominator(1_000_000) for v in sol.eqlin.marginals]
    assert min(x)>=0 and sum(x)==n
    for row,rhs in zip(A,b):
        assert sum(u for u,g in zip(x,row) if g)==rhs
    for col,cost in zip(zip(*A),values):
        assert sum(u for u,g in zip(y,col) if g)<=cost
    lower = sum(u*g for u,g in zip(y,b))
    assert lower==sum(u*g for u,g in zip(x,values))
    return lower/n


def complete(tree,q):
    """Extend an exit flow by successively filling unused marginal capacities."""
    d,k,n = len(q),len(q[0])-1,sum(q[0])
    z,M,c,x = checked_flow(tree,q,certificate=True)
    pieces = [(v,a) for (v,_),a in zip(support(tree,k,d),x) if a]
    for t in range(d):
        needs = list(q[t])
        new = []
        for v,a in pieces:
            if len(v)>t:
                needs[v[t]] -= a
                new.append((v,a))
        assert min(needs)>=0
        for v,a in pieces:
            if len(v)>t:
                continue
            for j in range(k+1):
                f = min(needs[j],a)
                if f:
                    new.append((v+(j,),f))
                    needs[j] -= f
                    a -= f
            assert a==0
        assert sum(needs)==0
        pieces = new
    assert sum(a for v,a in pieces)==n
    for t,row in enumerate(q):
        assert tuple(sum(a for v,a in pieces if v[t]==j) for j in range(k+1))==row
    assert sum(a*path_score(tree,v) for v,a in pieces)==n*z
    return z, pieces


def depth_three():
    trees = all_masks(3)
    profiles = [
        ((1,1,0),)*3, ((9,1,0),)*3, ((1,3,1),(2,1,2),(2,2,1)),
        ((0,0,4),(0,4,0),(2,2,0)), ((2,3,0),(4,0,1),(0,1,4)),
        ((2,2,1),(0,5,0),(3,1,1)), ((0,5,0),(0,5,0),(3,1,1)),
    ]
    assert len(trees)==676
    count = opt = 0
    for q in profiles:
        values = {}
        for tree in trees:
            v = full_lp(tree,q)
            assert checked_flow(tree,q)==v
            values[tree] = v
            count += 1
        for b in range(15):
            best = max(z for tree,z in values.items() if len(tree)<=b)
            chosen,value,_ = solve(q,b)
            assert value==best==values[chosen]
            assert complete(chosen,q)[0]==best
            opt += 1
    return f"Three depths: {count} direct full path LPs, {opt} unrestricted optima and flow completions."


def fractional():
    q = ((9,1,0),)*6
    c = tuple((F(0),F(int(i<5),2),F(6-i)) for i in range(6))
    tree = threshold(6,c)
    assert len(tree)==68 and complete(tree,q)[0]==full_lp(tree,q)==F(23,4)
    assert [sum(len(v)==j for v in tree) for j in range(1,7)]==[2,4,8,16,26,12]
    best = 0
    scanned = 0
    for M in range(7):
        caps = [max(0,M-i) for i in range(6)]
        for x in product(*(range(v+1) for v in caps)):
            scanned += 1
            penalties = [(0,y,z) for y,z in zip(x,caps)]
            if len(threshold(M,penalties))<=68:
                best=max(best,F(10*M-sum(x),10))
    assert scanned==5913 and best==F(57,10)
    return f"Fractional certificate: value 23/4, {scanned} canonical integer profiles bounded by {best}."


def randomization():
    q = ((51,49,0),)*2
    trees = [t for t in all_masks(2) if len(t)<=3]
    assert max(checked_flow(t,q) for t in trees)==F(51,50)
    # The following single coupling puts an upper bound on every lottery.
    P = ((51,51),(51,47))
    assert tuple(map(sum,P))==tuple(map(sum,zip(*P)))==(102,98)
    assert max(sum(P[i][j]*path_score(t,(i,j)) for i in range(2)
                   for j in range(2)) for t in trees)==251
    mixed = [((0,),(1,),(0,j)) for j in range(2)]
    # Every feasible table has entries a, 102-a, 102-a, a-4.
    for a in range(4,103):
        law = ((a,102-a),(102-a,a-4))
        assert sum(law[i][j]*path_score(t,(i,j)) for i in range(2)
                   for j in range(2) for t in mixed)==502
    # A shift followed by a re-sort can overpromise when the label order flips.
    center = ((51,49,0),)
    stressed = shifted(center,20)
    assert stressed==((31,49,20),)
    assert solve(stressed,1)[1]==F(49,100)
    assert min(F(m-20,100) for m in (51,49))==F(29,100)
    return "Randomization boundary: pure 51/50, hidden mixture 251/200."


def separation():
    checks = 0
    for h in (1,2,5,16):
        for s in (3,4,9,20,50,100,1000):
            k = h*(s+2)
            depth = (s+2)**2
            B = h*depth
            first = F(1,h*s)
            other = F(s-1,s*h*(s+1))
            risk = F(1,s)
            assert h*first+(k-h)*other==1
            assert first*(1-risk)>max(other,first*risk)
            width = B//k
            ratio = (1+(width-1)*(1-risk))/risk
            assert ratio==s*s+s-1 and ratio<=min(B,depth)
            if h<=2 and s<=4:
                n = s*h*(s+1)
                q = (tuple([s+1]*h+[s-1]*(k-h)) ,
                     tuple([n-n//s,n//s]+[0]*(k-2))) + ((n,)+(0,)*(k-1),)*(depth-2)
                q = tuple(row+(0,) for row in q)
                T = product_tree(q,B)
                assert len(T)==B and all(v[0]<h and not any(v[1:]) for v in T)
                A = tuple((i,)+(0,)*(t-1) for t in range(1,width+1) for i in range(k))
                assert feasible(A,k,depth) and len(A)==B
                assert checked_flow(A,q)/checked_flow(T,q)==ratio
            checks += 1
    k=2
    for d in (20,36,60):
        q = ((3,1,0),)*4 + ((4,0,0),)*(d-4)
        T = product_tree(q,d)
        assert all(not any(v) for v in T)
        L = d//5
        A = tuple(v for t in range(1,L+1) for x in product(range(2),repeat=min(t,4))
                  for v in [x+(0,)*max(0,t-4)] if sum(v)<=1)
        assert feasible(A,k,d) and len(A)<=d
        assert checked_flow(T,q)==F(3,2) and checked_flow(A,q)>=F(L,2)
    return f"Product separation: {checks} symbolic-family inputs, 4 direct large-alphabet and 3 binary cases."


def run():
    return "\n".join([direct_two(), depth_three(), fractional(),
                      randomization(), separation()]) + "\n"


def tv_full(tree, q, radius_count, certificate=False):
    """Direct LP on all paths with three-symbol TV bands, verified exactly."""
    depth,n = len(q),sum(q[0])
    assert all(len(row)==3 and sum(row)==n for row in q)
    paths = list(product(range(3),repeat=depth))
    cost = [path_score(tree,w) for w in paths]
    use = [[int(w[d]==i) for w in paths] for d in range(depth) for i in range(3)]
    a = np.asarray(use,dtype=np.int64)
    b = np.asarray(q,dtype=np.int64).reshape(-1)
    rhs = np.r_[b+radius_count,-b+radius_count]
    sol = linprog(cost,A_ub=np.r_[a,-a],b_ub=rhs,A_eq=[np.ones(len(cost))],
                  b_eq=[n],method="highs-ds")
    assert sol.success
    cast = lambda t:F(float(t)).limit_denominator(1_000_000)
    x = [(i,cast(v)) for i,v in enumerate(sol.x) if v]
    y = [cast(v) for v in sol.ineqlin.marginals]
    M = cast(sol.eqlin.marginals[0])
    assert all(v>=0 for _,v in x) and sum(v for _,v in x)==n and max(y)<=0
    for row,limit in zip(use,b):
        assert abs(sum(v*row[i] for i,v in x)-int(limit))<=radius_count
    coeff = [a-b for a,b in zip(y,y[3*depth:])]
    for w,c in zip(paths,cost):
        assert M+sum(coeff[3*d+i] for d,i in enumerate(w))<=c
    value = sum(v*cost[i] for i,v in x)
    assert value==n*M+sum(v*int(lim) for v,lim in zip(y,rhs))
    if certificate:
        c=[]
        for t in range(depth):
            row=coeff[3*t:3*t+3]
            mx=max(row)
            c.append(tuple(mx-i for i in row))
            M+=mx
        assert 0<=M<=depth
        assert set(threshold(M,c))<=set(tree)
        return value/n,M,c,[(paths[i],v) for i,v in x]
    return value/n

