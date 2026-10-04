#!/usr/bin/env python3
"""Exact small-instance evaluator for single-source DNR with unit demands/resistances.

For root 0 with demand -(n-1) and every other vertex demand +1, the loss of a
rooted spanning tree is sum over non-root vertices of subtree_size(v)^2.
Uses exact integers only. Intended for small graph witness mining.
"""
from itertools import combinations

def connected(n, edges):
    adj=[[] for _ in range(n)]
    for u,v in edges: adj[u].append(v); adj[v].append(u)
    seen={0}; st=[0]
    while st:
        u=st.pop()
        for v in adj[u]:
            if v not in seen: seen.add(v); st.append(v)
    return len(seen)==n

def tree_loss(n, edges, root=0):
    if len(edges)!=n-1 or not connected(n,edges): return None
    adj=[[] for _ in range(n)]
    for u,v in edges: adj[u].append(v); adj[v].append(u)
    par=[-2]*n; par[root]=-1; order=[root]
    for u in order:
        for v in adj[u]:
            if par[v]==-2: par[v]=u; order.append(v)
    sub=[1]*n
    loss=0
    for v in reversed(order[1:]):
        loss += sub[v]*sub[v]
        sub[par[v]] += sub[v]
    return loss

def exact_opt(n, graph_edges, root=0):
    best=None; bestT=None
    for T in combinations(graph_edges,n-1):
        z=tree_loss(n,T,root)
        if z is not None and (best is None or z<best):
            best,bestT=z,T
    return best,bestT

def cycle(n):
    return [(i,(i+1)%n) for i in range(n)]

if __name__=="__main__":
    for n in range(3,11):
        opt,T=exact_opt(n,cycle(n))
        # closed form: split n-1 consumers into arms a,b as evenly as possible
        a=(n-1)//2; b=n-1-a
        f=lambda k:k*(k+1)*(2*k+1)//6
        formula=f(a)+f(b)
        assert opt==formula,(n,opt,formula)
        print(n,opt,formula,T)
