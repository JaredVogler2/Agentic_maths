"""Blind replicator: build a 4x6 game from P = C4(10)^Delta, Q = C6(10)^Delta with the
swap labeling pi(i)=i+1 (i odd), i-1 (i even) of Q, convert to bimatrix (A,B) in exact
rationals, and count Nash equilibria with two independent exact enumerators
(support enumeration; vertex enumeration of best-response polytopes).
Usage: python3 game.py [swap|id]"""
import sys, itertools as it
from fractions import Fraction as Fr

def solve(M, rhs):
    """exact Gaussian elimination; returns None if singular"""
    n=len(M); A=[list(map(Fr,r))+[Fr(b)] for r,b in zip(M,rhs)]
    for c in range(n):
        p=next((r for r in range(c,n) if A[r][c]!=0),None)
        if p is None: return None
        A[c],A[p]=A[p],A[c]
        for r in range(n):
            if r!=c and A[r][c]!=0:
                f=A[r][c]/A[c][c]; A[r]=[a-f*b for a,b in zip(A[r],A[c])]
    return [A[i][n]/A[i][i] for i in range(n)]

def inv(M):
    n=len(M); cols=[solve(M,[1 if i==j else 0 for i in range(n)]) for j in range(n)]
    return [[cols[j][i] for j in range(n)] for i in range(n)]

def dual_cyclic(d,N):
    pts=[[Fr(t)**e for e in range(1,d+1)] for t in range(1,N+1)]
    c=[sum(p[e] for p in pts)/N for e in range(d)]
    a=[[p[e]-c[e] for e in range(d)] for p in pts]   # facet i: a_i . z <= 1
    verts={}
    for S in it.combinations(range(N),d):
        z=solve([a[i] for i in S],[1]*d)
        if z is None: continue
        sl=[1-sum(x*y for x,y in zip(a[j],z)) for j in range(N)]
        if all(s>=0 for s in sl):
            assert sum(1 for s in sl if s==0)==d, "non-simple"
            verts[S]=z
    return a,verts

def gale(S,N):
    b=[1 if i in S else 0 for i in range(N)]
    s=''.join(map(str,b)); import re
    return all(len(m)%2==0 for m in re.findall(r'(?<=0)1+(?=0)',s))

def build(mode):
    d,n=4,6; N=d+n
    aP,VP=dual_cyclic(d,N); aQ,VQ=dual_cyclic(n,N)
    assert all(gale(S,N) for S in VP) and all(gale(S,N) for S in VQ)
    pi=(lambda i: i+1 if i%2==0 else i-1) if mode=='swap' else (lambda i:i)  # 0-based positions
    labP={S:frozenset(S) for S in VP}; labQ={R:frozenset(pi(i) for i in R) for R in VQ}
    pairs=[(S,R) for S in VP for R in VQ if labP[S]|labQ[R]==frozenset(range(N))]
    print(f"[{mode}] |V(P)|={len(VP)} |V(Q)|={len(VQ)} completely labeled pairs={len(pairs)}")
    S0,R0=min(pairs)
    rows=sorted(S0); cols=sorted(labQ[R0])  # labels
    assert set(rows)|set(cols)==set(range(N)) and not set(rows)&set(cols)
    # P: x_r = slack of facet rows[r];   z = z0 - Minv x ; Minv = a_{rows}^{-1}
    z0=VP[S0]; Mi=inv([aP[i] for i in rows])
    B=[[None]*n for _ in range(d)]
    for c,j in enumerate(cols):
        al=1-sum(x*y for x,y in zip(aP[j],z0)); g=[sum(aP[j][k]*Mi[k][r] for k in range(d)) for r in range(d)]
        for r in range(d): B[r][c]=-g[r]/al
    # Q: facet position i has label pi(i); y_c = slack of Q-facet with label cols[c]
    pinv={pi(i):i for i in range(N)}
    w0=VQ[R0]; Ni=inv([aQ[pinv[l]] for l in cols])
    A=[[None]*n for _ in range(d)]
    for r,l in enumerate(rows):
        j=pinv[l]; al=1-sum(x*y for x,y in zip(aQ[j],w0)); g=[sum(aQ[j][k]*Ni[k][c] for k in range(n)) for c in range(n)]
        for c in range(n): A[r][c]=-g[c]/al
    return A,B,len(pairs)

def shift_pos(A,B):
    m=min(min(min(r) for r in A),min(min(r) for r in B))
    s=1-m if m<=0 else 0
    return [[x+s for x in r] for r in A],[[x+s for x in r] for r in B]

def support_enum(A,B):
    d,n=len(A),len(A[0]); eqs=[]
    for k in range(1,min(d,n)+1):
        for I in it.combinations(range(d),k):
            for J in it.combinations(range(n),k):
                # y on J: (A y)_i = v for i in I, sum y = 1
                Ms=[[A[i][j] for j in J]+[-1] for i in I]+[[1]*k+[0]]
                ysol=solve(Ms,[0]*k+[1]);
                Mx=[[B[i][j] for i in I]+[-1] for j in J]+[[1]*k+[0]]
                xsol=solve(Mx,[0]*k+[1])
                if ysol is None or xsol is None: continue
                y=ysol[:k]; v=ysol[k]; x=xsol[:k]; u=xsol[k]
                if any(t<=0 for t in y) or any(t<=0 for t in x): continue
                yf=[Fr(0)]*n; xf=[Fr(0)]*d
                for t,j in zip(y,J): yf[j]=t
                for t,i in zip(x,I): xf[i]=t
                if any(sum(A[i][j]*yf[j] for j in range(n))>v for i in range(d)): continue
                if any(sum(B[i][j]*xf[i] for i in range(d))>u for j in range(n)): continue
                eqs.append((tuple(xf),tuple(yf)))
    return eqs

def polytope_vertices(G, h):
    """vertices of {z: G z <= h}, plus nondegeneracy check (no point with > dim tight rows)"""
    dim=len(G[0]); V={}; degenerate=False
    for S in it.combinations(range(len(G)),dim):
        z=solve([G[i] for i in S],[h[i] for i in S])
        if z is None: continue
        sl=[h[i]-sum(a*b for a,b in zip(G[i],z)) for i in range(len(G))]
        if min(sl)<0: continue
        T=frozenset(i for i in range(len(G)) if sl[i]==0)
        if len(T)>dim: degenerate=True
        V[T]=z
    return V,degenerate

def vertex_enum(A,B):
    d,n=len(A),len(A[0])
    # P: labels 0..d-1: -x_i<=0 ; labels d+j: (B^T x)_j <= 1
    GP=[[-1 if k==i else 0 for k in range(d)] for i in range(d)]+[[B[i][j] for i in range(d)] for j in range(n)]
    hP=[0]*d+[1]*n
    GQ=[[A[i][j] for j in range(n)] for i in range(d)]+[[-1 if k==j else 0 for k in range(n)] for j in range(n)]
    hQ=[1]*d+[0]*n
    VP,dP=polytope_vertices(GP,hP); VQ,dQ=polytope_vertices(GQ,hQ)
    full=frozenset(range(d+n))
    pairs=[(s,t) for s in VP for t in VQ if s|t==full]
    return len(VP),len(VQ),dP or dQ,len(pairs)

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'swap'
    A,B,npairs=build(mode)
    A,B=shift_pos(A,B)
    import math
    den=math.lcm(*[x.denominator for r in A+B for x in r])
    Ai=[[int(x*den) for x in r] for r in A]; Bi=[[int(x*den) for x in r] for r in B]
    g=math.gcd(*[x for r in Ai+Bi for x in r]); Ai=[[x//g for x in r] for r in Ai]; Bi=[[x//g for x in r] for r in Bi]
    print("integer A =",Ai); print("integer B =",Bi)
    eqs=support_enum(Ai,Bi)
    print("support enumeration: Nash equilibria =",len(eqs))
    nvP,nvQ,deg,pc=vertex_enum(Ai,Bi)
    print(f"vertex enumeration: |V(P)|={nvP} |V(Q)|={nvQ} degenerate={deg} completely labeled pairs (incl. artificial)={pc}")
