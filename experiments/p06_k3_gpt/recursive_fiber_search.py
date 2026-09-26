#!/usr/bin/env python3
"""Search for a second recursive fiber inside the k=3 residual strata.

The first proved fiber is d[2,1]=2 <-> c[3,2]=2, each isomorphic to (n-1,3).
This experiment looks for simple residual boundary conditions whose cardinality equals
known smaller P06 family counts, then emits candidates for structural reduction.
"""
from collections import Counter
from p06 import gogmagog as gm

def G(n): return [x for x in gm.iter_gog_trapezoids(n,3) if x[1][0]==1]
def M(n): return [x for x in gm.iter_magog_trapezoids(n,3) if x[2][1]==1]

def predicates_g(x,n):
    out={}
    for i,row in enumerate(x,1):
        for j,v in enumerate(row,1):
            out[f"d{i}{j}=1"]=v==1
            out[f"d{i}{j}=i"]=v==i
            out[f"d{i}{j}=j"]=v==j
            out[f"d{i}{j}=i+j-1"]=v==i+j-1
        for j in range(1,len(row)):
            out[f"d{i}{j+1}-d{i}{j}=1"]=row[j]-row[j-1]==1
    return out

def predicates_m(x,n):
    out={}
    for i,row in enumerate(x,1):
        for j,v in enumerate(row,1):
            out[f"c{i}{j}=1"]=v==1
            out[f"c{i}{j}=j"]=v==j
        for j in range(1,len(row)):
            out[f"c{i}{j+1}=c{i}{j}"]=row[j]==row[j-1]
    return out

def main():
    for n in (5,6,7):
        gs,ms=G(n),M(n)
        pg=[predicates_g(x,n) for x in gs]; pm=[predicates_m(x,n) for x in ms]
        cg=Counter(k for p in pg for k,v in p.items() if v)
        cm=Counter(k for p in pm for k,v in p.items() if v)
        targets={}
        for m in range(1,n):
            for k in range(1,min(3,m)+1):
                targets[gm.count_gog_dp(m,k)]=(m,k)
        print("n",n,"residual",len(gs))
        print("G recursive-count predicates")
        for k,v in sorted(cg.items()):
            if v in targets: print(k,v,"->",targets[v])
        print("M recursive-count predicates")
        for k,v in sorted(cm.items()):
            if v in targets: print(k,v,"->",targets[v])

if __name__=="__main__":
    main()
