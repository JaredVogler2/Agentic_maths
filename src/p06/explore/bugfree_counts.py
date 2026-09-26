#!/usr/bin/env python3
"""Bug-free counts: k=2 bugs are Bettinelli bugs b_{j+1} > a_j + 1 (rows a=c_1, b=c_2);
k=3 "doubly bug-free" also requires c_{j+1} <= b_j + 1.  python3 bugfree_counts.py"""
import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gm import *
# bug-free fractions: k=2: b_{j+1} <= a_j + 1 (j=1..n-2); k=3 also c_{j+1} <= b_j + 1 (j=1..n-3)
for n in range(3,10):
    M2=list(gen_magog(n,2))
    bf2=sum(1 for a,b in M2 if all(b[j+1]<=a[j]+1 for j in range(n-2)))
    s=f'n={n} k=2 bug-free {bf2}/{len(M2)}={bf2/len(M2):.3f}'
    if n<=8:
        M3=gen_magog(n,3); N=0; bf=0
        for a,b,c in M3:
            N+=1
            if all(b[j+1]<=a[j]+1 for j in range(n-2)) and all(c[j+1]<=b[j]+1 for j in range(n-3)): bf+=1
        s+=f'  k=3 doubly bug-free {bf}/{N}={bf/N:.3f}'
    print(s, flush=True)
