"""Test candidate intermediate lemmas for the interior (gamma1=gamma2) on exact grids."""
import sys, random
from gmpy2 import mpq
from sp1_coeffs import coeffs, Lseq
random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 7)
N=int(sys.argv[1]) if len(sys.argv)>1 else 25
vals=[mpq(1,50),mpq(1,10),mpq(1,4),mpq(1,2),mpq(2,3),mpq(9,10),mpq(1),mpq(11,10),mpq(3,2),mpq(2),mpq(3),mpq(5),mpq(10),mpq(40)]
pairs=[(a,b) for a in vals for b in vals if a!=b]
for _ in range(40):
    pairs.append((mpq(random.randint(1,400),random.randint(1,60)),mpq(random.randint(1,400),random.randint(1,60))))
pairs=[(a,b) for a,b in pairs if a!=b]
fail={k:0 for k in ['A=L','between','strict_between','mono_n2','mono_n1','T11=c1']}
ex={}
nstates=0
for (a,b) in pairs:
    C=coeffs(a,b,N,N); L=Lseq(a,b,N)
    c0=b/a; c1=(b+1)/(a+1); lo,hi=min(c0,c1),max(c0,c1); s=1 if a>b else -1  # s=1: c1>c0, T should decrease toward c0
    T={m:C[m][1]/C[m][0] for m in C}
    for m in C:
        nstates+=1
        if C[m][0]!=L[m[0]]: fail['A=L']+=1
        if not (lo<=T[m]<=hi): fail['between']+=1; ex.setdefault('between',(a,b,m))
        if m!=(1,1) and not (lo<T[m]<hi): fail['strict_between']+=1; ex.setdefault('strict_between',(a,b,m))
        n1,n2=m
        if n2<N and s*(T[(n1,n2+1)]-T[m])>=0: fail['mono_n2']+=1; ex.setdefault('mono_n2',(a,b,m))
        if n1<N and s*(T[(n1+1,n2)]-T[m])>=0: fail['mono_n1']+=1; ex.setdefault('mono_n1',(a,b,m))
    if T[(1,1)]!=c1: fail['T11=c1']+=1
print('pairs',len(pairs),'N',N,'states',nstates)
print('failures',fail)
print('first examples',{k:(float(v[0]),float(v[1]),v[2]) for k,v in ex.items()})
