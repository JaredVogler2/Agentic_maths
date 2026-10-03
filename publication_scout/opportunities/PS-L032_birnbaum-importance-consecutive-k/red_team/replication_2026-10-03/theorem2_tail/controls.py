"""Boundary tests / negative controls for the Theorem-2 tail bound (independent code).
(1) k=2 (out of scope, Yao Lemma 1(ii)): exact scan must show NO failure for n<=1500 (both readings).
(2) Bound validity: for k in KLIST, every n in [2j+3, N'+300], the exact normalized gap
    Delta(n) = (P_n(i)-P_n(j))/(C1^2 phi^(n-1)), i=floor(n/2), j=t*k+1, must satisfy Delta <= -e(j-1) + B(n),
    and Delta < 0 for n >= N'.
(3) Mutation: drop the |e(i-1)|,|e(n-i)| terms from B -> the 'bound' must be violated somewhere (shows (2) has teeth).
(4) Mutation: use t=2 (e(2k)<0 for these k) -> the tail search must never certify.
High precision mpmath (non-rigorous; rigorous constants are in tail_mp.py)."""
import json, mpmath
from mpmath import mp, mpf
def Nseq(k, M):
    N=[2**m for m in range(min(k,M+1))]
    for m in range(k,M+1): N.append(sum(N[m-k:m]))
    return N
# (1)
viol=0; cnt=0
for conv in 'FC':
    N=Nseq(2,1600)
    for n in range(5,1501):
        h=n//2 if conv=='F' else (n+1)//2
        P=[None]+[N[i-1]*N[n-i] for i in range(1,h+1)]
        for t in range(2,h):
            j=2*t+1
            if j>=h: break
            cnt+=1
            if min(P[j+1:h+1])<=P[j]: viol+=1; break
print(f"(1) k=2: (n,t) cases checked {cnt}, failures {viol}  [expected 0]")
tail={json.loads(l)['k']:json.loads(l) for l in open('tail_mp_3-40.log') if l.startswith('{')}
tot=0; bad=0; neg_bad=0; mut_viol={}; mut4=[]
for k in [3,4,5,6,7,8,9,10,11,12,20,40]:
    T=tail[k]; t=T['t_star']; j=T['j']; Np=T['N_prime_A']
    mp.dps = 80 + 14*k
    phi = mpmath.findroot(lambda y: y**(k+1)-2*y**k+1, mpf(2)-mpf(2)**-k)
    roots = mpmath.polyroots([1]+[-1]*k, maxsteps=400, extraprec=4*mp.prec)
    C = lambda y: y*(y-1)/((k+1)*y-2*k)
    C1 = C(phi); others=[y for y in roots if abs(y)<1]
    assert len(others)==k-1
    D = sum(abs(C(y))/C1 for y in others); r=max(abs(y) for y in others)/phi
    N=Nseq(k,Np+310)
    e=lambda m: N[m]/(C1*phi**m)-1
    ec=e(j-1)
    mut_viol[k]=0
    for n in range(2*j+3, Np+301):
        i=n//2
        Delta=(N[i-1]*N[n-i]-N[j-1]*N[n-j])/(C1**2*phi**(n-1))
        B=D*r**(i-1)+D*r**(n-i)+D**2*r**(n-1)+D*r**(n-j)*(1+D*r**(j-1))
        tot+=1
        if not Delta <= -ec+B: bad+=1
        if n>=Np and not Delta<0: neg_bad+=1
        Bm=D**2*r**(n-1)+D*r**(n-j)*(1+D*r**(j-1))
        if not Delta <= -ec+Bm: mut_viol[k]+=1
    # (4) t=2
    j2=2*k+1; e2=e(2*k); cert=False
    if e2<0:
        for n in range(2*j2+3, 60*k*k):
            i=n//2; B=D*r**(i-1)+D*r**(n-i)+D**2*r**(n-1)+D*r**(n-j2)*(1+D*r**(j2-1))
            if B < e2: cert=True; break
    mut4.append((k, float(e2), cert))
print(f"(2) (k,n) pairs checked {tot}; bound violations {bad} [expected 0]; Delta>=0 for n>=N' : {neg_bad} [expected 0]")
print(f"(3) mutation (drop |a|,|b|): violations per k {mut_viol}  [expected >0 somewhere]")
print(f"(4) mutation t=2: (k, e(2k), falsely certified?) {mut4}  [expected e<0 and False]")
