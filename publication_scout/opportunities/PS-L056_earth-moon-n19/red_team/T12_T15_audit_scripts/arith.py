from fractions import Fraction as Fr
import math, itertools
C2=lambda n:n*(n-1)//2
def f(k,n): return C2(n)-(n-k)**2-1
def gallai_alt(k,n): return Fr((k-1)*n+(n-k)*(2*k-n)-2,2)
def KYfr(k,n): return Fr((k+1)*(k-2)*n-k*(k-3),2*(k-1))
def KY(k,n): return math.ceil(KYfr(k,n))
# identity check of the two Gallai forms
assert all(f(k,n)==gallai_alt(k,n) for k in range(4,30) for n in range(k+2,2*k))
print("f9(11..16)",[f(9,t) for t in range(11,17)], "f7(13)",f(7,13))
print("KY(10,19) exact =",KYfr(10,19),"ceil",KY(10,19)," mindeg bound",math.ceil(9*19/2), " 6n-12=",6*19-12)
for t in range(11,17): print("KY(9,%d)=%s"%(t,KYfr(9,t)), end="; ")
print()
print("KY(7,13)=",KYfr(7,13),"KY(6,12)=",KYfr(6,12),"KY(5,11)=",KYfr(5,11),"KY(4,10)=",KYfr(4,10))
# leaf lower bound table
for t in range(11,17):
    s=16-t; lb=27+f(9,t)+6*s-C2(s); print("t",t,"lb",lb,"slack",102-lb)
# t=12 identity: e(G)=sum d(i)+e(H)+sum_w dGI(w)-e(G[W])
# brute force check of t=12 consequences over all (a,b,c,d) and degree patterns is trivial; check t=15 options
print("t15 options",[(a,b,c) for a in range(3) for b in range(3) for c in range(3) if 101+a+b+c<=102])
# Gallai decomposition table, independent: bounds = max(mindeg, KY (k>=4), Gallai in range); k=3 odd cycles
def emin(k,n):
    if k==3: return n if (n%2==1 and n>=5) else None
    b=math.ceil((k-1)*n/2); b=max(b,KY(k,n))
    if k+2<=n<=2*k-1: b=max(b,f(k,n))
    return b
def parts(ks,ns,kmin=3):
    if ks==0:
        if ns==0: yield []
        return
    for k in range(kmin,ks+1):
        for n in range(2*k-1,ns+1):
            for r in parts(ks-k,ns-n,k): yield [(k,n)]+r
for t,bud in ((12,57),(15,69)):
    rows=[]
    for a in range(0,10):
        for fs in parts(9-a,t-a):
            ems=[emin(k,n) for k,n in fs]
            if None in ems: continue
            e=C2(a)+a*(t-a)+sum(ems)+sum(x[1]*y[1] for x,y in itertools.combinations(fs,2))
            rows.append((e,a,tuple(fs)))
    rows=sorted(set(rows)); print("t",t,"within budget:",[r for r in rows if r[0]<=bud],"next:",[r for r in rows if r[0]>bud][:3])
