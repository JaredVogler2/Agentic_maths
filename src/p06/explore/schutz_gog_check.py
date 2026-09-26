#!/usr/bin/env python3
"""Does S (Schuetzenberger) map canonical right completions of Gog(n,k) (X_ij = j for i-j >= k)
to triangles with a constant NW part?  (No whenever k <= n-2, n <= 6; prints the number of distinct NW
patterns.)  python3 schutz_gog_check.py"""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gm import *
# BC right Gog trapezoid completion: X_{ij} = j for i-j >= k. Build from our d via rho.
def gog_right_gt(d,n,k):
    # our max completion a_{i,j}=i+j-1 (j>k); rho: reverse and complement each row -> right trapezoid with min completion
    a=[list(d[i-1])+[i+j-1 for j in range(k+1,n+2-i)] for i in range(1,n+1)]
    arho=[[n+1-v for v in reversed(r)] for r in a]
    X=[list(arho[n-i]) for i in range(1,n+1)]  # X_{i,j} = a_{n+1-i,j}
    return X
for n in range(3,7):
  for k in (1,2,3):
    if k>n: continue
    G=list(gen_gog(n,k)); ok=True; okS=True; pat=Counter()
    for d in G:
        X=gog_right_gt(d,n,k)
        ok &= all(X[i-1][j-1]==j for i in range(1,n+1) for j in range(1,i+1) if i-j>=k)
        Y=schutz(X)
        okS &= all(Y[i-1][j-1]==j for i in range(1,n+1) for j in range(1,i+1) if i-j>=k)
        # record NW part of Y
        pat[tuple(Y[i-1][j-1]-j for i in range(1,n+1) for j in range(1,i+1) if i-j>=k)]+=1
    print(n,k,'right completion ok',ok,'S preserves NW=j',okS,'distinct NW patterns of S(X):',len(pat))
