#!/usr/bin/env python3
"""Which ASM symmetries (via monotone triangles) preserve the max / min completions of Gog(n,k)?
Result (n<=6, k=2,3): only the transpose T does (besides trivial n=k+1 cases). Pre-composing a
restriction map with a bijection of its source does not change its fibre multiset, so T gives
no new restriction pair; recorded for completeness.  python3 asm_symmetry_check.py"""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gm import *
def tri_to_asm(a,n):
    sets=[set(a[n-r]) for r in range(1,n+1)]  # set_r = a_{n+1-r}
    A=[]; prev=set()
    for r in range(n):
        A.append([ (1 if j+1 in sets[r] else 0) - (1 if j+1 in prev else 0) for j in range(n)])
        prev=sets[r]
    return A
def asm_to_tri(A,n):
    rows=[]; s=[0]*n
    for r in range(n):
        s=[s[j]+A[r][j] for j in range(n)]
        rows.append(tuple(j+1 for j in range(n) if s[j]==1))
    return tuple(rows[n-i] for i in range(1,n+1))
def syms(A):
    n=len(A)
    T=lambda B:[list(r) for r in zip(*B)]
    V=lambda B:[list(reversed(r)) for r in B]
    H=lambda B:[list(r) for r in reversed(B)]
    out={'id':A,'V':V(A),'H':H(A),'T':T(A),'VH':V(H(A)),'TV':T(V(A)),'TH':T(H(A)),'TVH':T(V(H(A)))}
    return out
def maxcomp(d,n,k):
    return tuple(tuple(list(d[i-1])+[i+j-1 for j in range(k+1,n+2-i)]) for i in range(1,n+1))
def mincomp(d,n,k):
    # BC Prop 3.4(2) in our coords: a_{r,j} = max_{t=0..j-k} (a_{r+t,k} + j-k-t)
    rows=[]
    for r in range(1,n+1):
        L=n+1-r; row=list(d[r-1])
        for j in range(k+1,L+1):
            row.append(max(d[r+t-1][k-1]+j-k-t for t in range(0,j-k+1)))
        rows.append(tuple(row))
    return tuple(rows)
for n in range(4,7):
  T=set(gen_gog_triangles(n))
  for k in (2,3):
    G=list(gen_gog(n,k))
    for name,comp in (('max',maxcomp),('min',mincomp)):
        C=[comp(d,n,k) for d in G]; assert all(c in T for c in C)
        Cs=set(C)
        for s in ('V','H','T','VH','TV','TH','TVH'):
            img=[asm_to_tri(syms(tri_to_asm(c,n))[s],n) for c in C]
            print(n,k,name,s,'preserved' if set(img)==Cs else 'no', sum(1 for x in img if x in Cs))
