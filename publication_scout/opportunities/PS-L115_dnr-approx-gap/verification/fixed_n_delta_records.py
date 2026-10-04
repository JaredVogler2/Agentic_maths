#!/usr/bin/env python3
"""Exact exhaustive fixed-(n,Delta) records for unit-demand/unit-resistance DNR/P2.
Enumerates all connected labeled graphs through n=6; computes exact tree optimum
and exact electrical-flow lower bound over Q. Records maximum ratio by (n,Delta).
"""
from fractions import Fraction
from itertools import combinations
from exact_small_dnr import exact_opt, connected
from exact_gap_miner import split_energy

def graphs(n):
    E=list(combinations(range(n),2))
    for mask in range(1,1<<len(E)):
        es=[E[i] for i in range(len(E)) if mask>>i&1]
        if len(es)>=n-1 and connected(n,es): yield es

def maxdeg(n,es):
    d=[0]*n
    for u,v in es:d[u]+=1;d[v]+=1
    return max(d)

for n in range(3,7):
    rec={}
    cnt=0
    for es in graphs(n):
        cnt+=1
        opt,_=exact_opt(n,es)
        rel=split_energy(n,es)
        g=Fraction(opt,1)/rel
        D=maxdeg(n,es)
        if D not in rec or g>rec[D][0]: rec[D]=(g,opt,rel,tuple(es))
    print("n",n,"graphs",cnt)
    for D,(g,o,r,e) in sorted(rec.items()):
        print(" Delta",D,"gap",g,float(g),"tree",o,"P2",r,"edges",e)
