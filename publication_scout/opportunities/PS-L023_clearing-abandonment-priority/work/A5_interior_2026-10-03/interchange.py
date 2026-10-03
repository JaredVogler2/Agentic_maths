"""Interchange decomposition G = E[G(K)] + D12, with D12 = V(pi12) - V(pi21), gamma1=gamma2=1.
pi12: serve 1, then 2 (if any type-2 waits), then SP1.  pi21 = deviation: serve 2 then SP1."""
from gmpy2 import mpq

def evals(a, b, w1, w2, N1, N2):
    Z=lambda: [[mpq(0)]*(N2+1) for _ in range(N1+1)]
    V,W1,W2,Y2,WY=Z(),Z(),Z(),Z(),Z()   # WY = expectation of Y2 after a type-1 service
    G={};D={}
    for s in range(0, N1+N2+1):
        lo,hi=max(0,s-N2),min(N1,s)
        if s>0:
            for m1 in range(lo,hi+1):
                m2=s-m1
                o1 = w1+W1[m1-1][m2] if m1>0 else None
                o2 = w2+W2[m1][m2-1] if m2>0 else None
                V[m1][m2] = o1 if o1 is not None else o2
                Y2[m1][m2] = o2 if o2 is not None else V[m1][m2]
                if o1 is not None and o2 is not None:
                    G[(m1,m2)] = o1-o2
                    D[(m1,m2)] = (w1+WY[m1-1][m2]) - o2
        for m1 in range(lo,hi+1):
            m2=s-m1
            for (W,mu,F) in ((W1,a,V),(W2,b,V),(WY,a,Y2)):
                num=mu*F[m1][m2]
                if m1>0: num+=m1*W[m1-1][m2]
                if m2>0: num+=m2*W[m1][m2-1]
                W[m1][m2]=num/(mu+m1+m2)
    return G,D

def coeffs12(a,b,N):
    G1,D1=evals(a,b,mpq(1),mpq(0),N,N); G2,D2=evals(a,b,mpq(0),mpq(1),N,N)
    return {m:(G1[m],-G2[m],D1[m],-D2[m]) for m in G1}

if __name__=='__main__':
    import sys
    N=int(sys.argv[1]) if len(sys.argv)>1 else 15
    vals=[mpq(1,50),mpq(1,4),mpq(1,2),mpq(9,10),mpq(1),mpq(3,2),mpq(2),mpq(5),mpq(40)]
    cnt=0; bad=0; ex=[]
    for a in vals:
        for b in vals:
            if a==b: continue
            C=coeffs12(a,b,N); c=max(b/a,(b+1)/(a+1))
            for m,(A,B,A2,B2) in C.items():
                cnt+=1
                # D12 >= 0 for all r>=c  <=>  A2>=0 and c*A2 - B2 >= 0
                if not (A2>=0 and c*A2-B2>=0):
                    bad+=1
                    if len(ex)<8: ex.append((float(a),float(b),m,float(A2),float(c*A2-B2)))
    print('states',cnt,'D12 fails at r=c:',bad); print(ex)
