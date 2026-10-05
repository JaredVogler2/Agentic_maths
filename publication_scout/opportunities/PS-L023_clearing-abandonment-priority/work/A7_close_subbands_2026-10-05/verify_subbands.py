#!/usr/bin/env python3
"""PS-L023 F13: close two subregions of the two F12 open bands.

Uses F12's exact n1=2 recurrence, but derives the sign certificates independently
from derive.py.  Also evaluates B(2,n) directly from the signed Beta-mixture
formula in exact Fraction arithmetic (not from the affine recurrence).

Run:
  python3 verify_subbands.py
"""
from fractions import Fraction as Fr
import random
import sympy as sp
import os, sys

HERE=os.path.dirname(os.path.abspath(__file__))
A6=os.path.join(HERE,"..","A6_strip_n1_2_2026-10-03")
sys.path.insert(0,A6)
from derive import B_affine,Lseq,a,b,n,X  # noqa

R2,S2,_,_=B_affine(2)
L2=Lseq(2)
KT=sp.expand(sp.numer(sp.together(S2)))
Lm2,c=sp.symbols("Lm2 c")
LamN1=(n-1)/(n-1+a)*(Lm2+b/(b+n-2))
Zn=R2+S2*LamN1-c*L2
Zn1=R2.subs(n,n-1)+S2.subs(n,n-1)*Lm2-c*L2
lhs=sp.together((n+a+1)*(n+b+1)*KT.subs(n,n-1)*Zn
                -(n-1)*(n+b+1)*KT*Zn1)
sig=sp.factor(lhs.subs(Lm2,0))
c1=(b+1)/(a+1)
sig1=sp.factor(sig.subs(c,c1))
N1=sp.factor(-sig1*(a+1)**2*(b+1)*(b+2)/(2*(a-b)))

A2=sp.expand(KT).coeff(n,2)
A1=sp.expand(KT).coeff(n,1)
A0=sp.expand(KT).coeff(n,0)
K1=sp.expand(KT.subs(n,1))

def poly_cert(expr,subs,vars_):
    q=sp.together(expr.subs(subs))
    p=sp.Poly(sp.expand(sp.numer(q)),*vars_)
    neg=[(m,cf) for m,cf in p.terms() if cf<0]
    return len(p.terms()),len(neg),sp.factor(sp.denom(q)),p

s,u,k,q=sp.symbols("s u k q", nonnegative=True)

# Region A*: 0 < b < a <= 1/2.
subA={a:1/(2+s), b:1/((2+s)*(1+u))}
ka=poly_cert(K1,subA,(s,u))
na=poly_cert(N1,{**subA,n:k+2},(s,u,k))
print("A*: kappa(1) certificate terms=%d negative=%d denominator=%s" % ka[:3])
print("A*: N1(k+2) certificate terms=%d negative=%d denominator=%s" % na[:3])
assert ka[1]==0 and na[1]==0
assert sp.factor(A0)==a*b*(a+1)*(b+1)*(a-b-1)
assert sp.factor(A2)==(a-1)*(a*(a-b-1)-2)

# Region B*: d=a-b-1 in (0,1), a*d >= 2.
# Put d=1/(1+s), q=a*d-2 >= 0.
d=1/(1+s)
bb=(2+q)/d-1-d
aa=bb+1+d
kb1=poly_cert(A1,{a:aa,b:bb},(s,q))
nb=poly_cert(N1,{a:aa,b:bb,n:k+2},(s,q,k))
A2B=sp.factor(A2.subs({a:aa,b:bb}))
print("B*: A1 certificate terms=%d negative=%d denominator=%s" % kb1[:3])
print("B*: N1(k+2) certificate terms=%d negative=%d denominator=%s" % nb[:3])
print("B*: A2 =",A2B)
assert kb1[1]==0 and nb[1]==0
assert sp.simplify(A2B-q*(q*s+q+2*s+1))==0

def lam_seq(bv,cv,N):
    L=[Fr(0)]
    for m in range(1,N+1):
        L.append(Fr(m,1)/(cv+m)*(L[-1]+bv/(bv+m-1)))
    return L

def direct_B(av,bv,N):
    d1=av-bv-1; d2=av-bv-2
    sd=[(bv,Fr(1)),(bv+1,2*bv/d1),
        (bv+2,bv*(bv+1)/(d1*d2)),
        (av,-bv*(av*av-av*bv-bv-3)/(d1*d2)),
        (av+1,av*bv/d1)]
    p2=[(av,av+1),(av+1,-av)]
    cs=set(cc for cc,_ in sd+p2)
    ls={cc:lam_seq(bv,cc,N) for cc in cs}
    out=[None]*(N+1)
    for nn in range(1,N+1):
        v=Fr(nn-1,1)/(bv+nn-1)
        for cc,w in sd: v-=w*ls[cc][nn-1]
        for cc,w in p2: v+=w*ls[cc][nn]
        out[nn]=v
    return out

def L2v(av,bv):
    L=Fr(0)
    for j in (1,2):
        L=Fr(j,1)/(bv+j)*(L+av/(av+j-1))
    return L

def check(pairs,N):
    checked=0
    for av,bv in pairs:
        B=direct_B(av,bv,N)
        l=L2v(av,bv); cc=(bv+1)/(av+1)
        for nn in range(1,N+1):
            assert B[nn]-cc*l < 0
            checked+=1
    return checked

rng=random.Random(20261005)
A=[]
while len(A)<40:
    den=rng.randint(10,200)
    av=Fr(rng.randint(1,max(1,den//2)),den)
    if not (0<av<=Fr(1,2)): continue
    bv=av*Fr(rng.randint(1,999),1000)
    if 0<bv<av: A.append((av,bv))

B=[]
while len(B)<40:
    ss=Fr(rng.randint(1,30),rng.randint(1,20))
    dd=Fr(1,1)/(1+ss)
    qq=Fr(rng.randint(0,30),rng.randint(1,10))
    bv=(2+qq)/dd-1-dd; av=bv+1+dd
    if bv>0 and dd<1 and av*dd>=2: B.append((av,bv))

structuredA=[
 (Fr(1,2),Fr(499,1000)),(Fr(1,2),Fr(1,1000)),
 (Fr(1,3),Fr(1,3)-Fr(1,10000)),(Fr(1,10),Fr(1,20)),
 (Fr(1,100),Fr(1,10000))]
def from_dq(dd,qq):
    bv=(2+qq)/dd-1-dd
    return bv+1+dd,bv
structuredB=[
 from_dq(Fr(1,2),Fr(0)),from_dq(Fr(9,10),Fr(0)),
 from_dq(Fr(1,10),Fr(0)),from_dq(Fr(1,2),Fr(1,1000)),
 from_dq(Fr(99,100),Fr(1,10))]

print("A*: exact direct-mixture threshold checks:",check(A,400))
print("B*: exact direct-mixture threshold checks:",check(B,400))
print("A*: structured boundary-adjacent checks:",check(structuredA,1200))
print("B*: structured boundary-adjacent checks:",check(structuredB,1200))
print("PASS")
