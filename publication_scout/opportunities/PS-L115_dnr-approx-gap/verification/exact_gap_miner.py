#!/usr/bin/env python3
"""Exact tree optimum + convex splittable-flow relaxation for tiny 1-DNR graphs.
Unit demand at every nonroot vertex, root 0. Relaxation minimizes sum_e f_e^2
over undirected edge flows satisfying conservation. This is the electrical-flow
energy with unit resistances and is solved exactly over Q by reduced Laplacian.
"""
from fractions import Fraction
from itertools import combinations
from exact_small_dnr import exact_opt, connected

def split_energy(n, edges, root=0):
    # L_red v = 1, root potential 0; energy = b^T v
    nodes=[i for i in range(n) if i!=root]; idx={v:i for i,v in enumerate(nodes)}
    A=[[Fraction(0) for _ in nodes] for __ in nodes]; b=[Fraction(1) for _ in nodes]
    for u,v in edges:
        if u!=root: A[idx[u]][idx[u]]+=1
        if v!=root: A[idx[v]][idx[v]]+=1
        if u!=root and v!=root:
            A[idx[u]][idx[v]]-=1; A[idx[v]][idx[u]]-=1
    # Gauss-Jordan
    m=len(nodes)
    for c in range(m):
        p=next(r for r in range(c,m) if A[r][c])
        A[c],A[p]=A[p],A[c]; b[c],b[p]=b[p],b[c]
        q=A[c][c]; A[c]=[x/q for x in A[c]]; b[c]/=q
        for r in range(m):
            if r==c: continue
            q=A[r][c]
            if q:
                A[r]=[A[r][j]-q*A[c][j] for j in range(m)]; b[r]-=q*b[c]
    return sum(b)  # b_original is all ones

def graphs(n):
    E=list(combinations(range(n),2))
    for mask in range(1,1<<len(E)):
        es=[E[i] for i in range(len(E)) if mask>>i&1]
        if len(es)>=n-1 and connected(n,es): yield es

if __name__=="__main__":
    for n in range(3,7):
        best=(Fraction(0),None,None,None)
        count=0
        for es in graphs(n):
            count+=1
            opt,_=exact_opt(n,es)
            rel=split_energy(n,es)
            gap=Fraction(opt,1)/rel
            if gap>best[0]: best=(gap,opt,rel,es)
        print("n",n,"connected_labeled",count,"gap",float(best[0]),"exact",best[0],"tree",best[1],"split",best[2],"edges",best[3])
