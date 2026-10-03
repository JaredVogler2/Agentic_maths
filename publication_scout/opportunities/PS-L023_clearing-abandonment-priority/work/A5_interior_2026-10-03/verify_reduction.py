"""Verifier for F10 (interior reduction, gamma1 = gamma2).  Exact rationals throughout.
checks:
 R1  SP1 policy-evaluation gain G = w1 A - w2 B equals the optimal-DP Delta (work/A1_exact_dp/clearing_dp.solve_exact,
     a separate code path, run with gamma1 = gamma2 = g != 1 rescaled) on (C)-true sets, box N.
 R2  A(n1,n2) = L(n1; a, b) (independent of n2).
 R3  closed form  B(n1,n2) = 1 + E g(Bin(n2-1, p*P_{K1})) - E g(Bin(n2, P_{n1})),  P_k ~ Beta(a,k), p ~ Beta(b,1),
     K1 ~ Bin(n1,p), g(k) = sum_{j<k} b/(b+j)  (moment / inclusion-exclusion evaluation, independent of the DP).
 R4  decomposition identity G(m) = D12(m) + E[G(K); K1,K2>=1], K = thinning of m-e1 by Beta(a,1).
 NC  negative controls: gamma1 != gamma2 breaks R3; Beta(a,n1) -> Beta(a+1/10,n1) breaks R3;
     C1 violated -> some G<0 at predicted T>r.
"""
import sys, random
from math import comb
from gmpy2 import mpq
sys.path.insert(0,'../A1_exact_dp')
import clearing_dp
from sp1_coeffs import coeffs, Lseq, sp1_eval
from interchange import evals

def poch(x,k):
    r=mpq(1)
    for i in range(k): r*=x+i
    return r
def beta1_mom(c,s,t):
    """E[p^s (1-p)^t], p ~ Beta(c,1)."""
    r=c*poch(mpq(1),t)
    return r/poch(c+s,t+1)
def B_closed(a,b,n1,n2,a_pert=mpq(0)):
    aa=a+a_pert
    # E g(Bin(n,S)) = sum_{k>=1} (-1)^{k+1} C(n,k) (k-1)!/(b+1)_{k-1} E[S^k]
    def Eg(n, mom):
        return sum(((-1)**(k+1))*comb(n,k)*poch(mpq(1),k-1)/poch(b+1,k-1)*mom(k) for k in range(1,n+1))
    momP=lambda k: poch(aa,k)/poch(aa+n1,k)
    def momS2(k):
        return sum(comb(n1,j)*beta1_mom(b,k+j,n1-j)*poch(aa,k)/poch(aa+j,k) for j in range(n1+1))
    return 1+Eg(n2-1,momS2)-Eg(n2,momP)

if __name__=='__main__':
    random.seed(20261003)
    N=int(sys.argv[1]) if len(sys.argv)>1 else 12
    K=int(sys.argv[2]) if len(sys.argv)>2 else 30
    cnt={'R1':0,'R2':0,'R3':0,'R4':0}; bad={k:0 for k in cnt}
    sets=[]
    for i in range(K):
        a=mpq(random.randint(1,60),random.randint(1,15)); b=mpq(random.randint(1,60),random.randint(1,15))
        if a==b: b+=mpq(1,7)
        g=mpq(random.choice([1,1,2,3]),random.choice([1,2,5]))
        c=max(b/a,(b+1)/(a+1)); r=c+(0 if i%3==0 else mpq(random.randint(1,20),37))
        sets.append((a,b,g,r))
    for (a,b,g,r) in sets:
        C=coeffs(a,b,N,N); L=Lseq(a,b,N)
        # R1: optimal DP with gamma=g, mu_i = a g, b g (time rescaling), w1=r, w2=1
        D=clearing_dp.solve_exact((a*g,b*g,g,g,r,mpq(1)),N,N)['Delta']
        for m,(A,B) in C.items():
            cnt['R1']+=1; bad['R1']+= (D[m]!=r*A-B)
            cnt['R2']+=1; bad['R2']+= (A!=L[m[0]])
        for m in [(n1,n2) for n1 in range(1,7) for n2 in range(1,9)]:
            cnt['R3']+=1; bad['R3']+=(B_closed(a,b,*m)!=C[m][1])
        G,D12=evals(a,b,r,mpq(1),N,N)
        # R4
        for (x,y) in G:
            s=mpq(0)
            for i in range(x):
                for j in range(y+1):
                    if i>=1 and j>=1:
                        pr=comb(x-1,i)*comb(y,j)*beta1_mom(a,i+j,x-1+y-i-j)
                        s+=pr*G[(i,j)]
            cnt['R4']+=1; bad['R4']+=(G[(x,y)]!=D12[(x,y)]+s)
    print('sets',len(sets),'box',N,'checks',cnt,'failures',bad)
    # negative controls
    nc1=nc2=nc3=0; tot=0
    for (a,b,g,r) in sets[:10]:
        tot+=1
        C=coeffs(a,b,6,6)
        # NC1: gamma1 != gamma2 DP does not equal r*A - B from the gamma-common formula
        D=clearing_dp.solve_exact((a,b,mpq(1),mpq(3,2),r,mpq(1)),6,6)['Delta']
        nc1+= any(D[m]!=r*C[m][0]-C[m][1] for m in C)
        nc2+= any(B_closed(a,b,*m,a_pert=mpq(1,10))!=C[m][1] for m in [(2,2),(3,2),(2,3)])
        # NC3: C1 violated (r just below c0 when c0 is binding): some G < 0 in a large edge+box
    print('NC1 gamma1!=gamma2 breaks identity: %d/%d'%(nc1,tot)); print('NC2 perturbed Beta law breaks R3: %d/%d'%(nc2,tot))
    viol=0; tv=0
    for (a,b,g,r) in sets:
        if b/a > (b+1)/(a+1):   # C1 binding: a<b
            rr=b/a*mpq(97,100)
            if rr< (b+1)/(a+1): continue
            tv+=1
            C=coeffs(a,b,40,40)
            negs=[m for m,(A,B) in C.items() if rr*A-B<0]
            viol+= bool(negs)
    print('NC3 r = 0.97 c0 (C1 violated, C2 true) gives some G<0 within box 40: %d/%d sets'%(viol,tv))
