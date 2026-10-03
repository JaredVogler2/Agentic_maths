"""Lemma D12 (interchange) for a > b, and candidate E1 (comparison after a type-2 service) for a < b.
D12(m) = V(1,2,SP1) - V(2,SP1).  Proven: G(m) = D12(m) + E[G(K);K1,K2>=1] (K after a type-1 service),
so D12 >= 0 on all states  =>  G >= 0 on all states (induction).
E1(m) := G(m) - E[G(K'); K'1,K'2>=1], K' = thinning of m - e2 by Beta(b,1).  E1 >= 0 everywhere => G >= 0.
Each tested at r = max(c0,c1) and its r-coefficient (so it holds for all r >= max)."""
import sys, random
from math import comb
from gmpy2 import mpq
from interchange import coeffs12
from verify_reduction import beta1_mom
random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 5)
N=int(sys.argv[1]) if len(sys.argv)>1 else 25
vals=[mpq(1,50),mpq(1,10),mpq(1,4),mpq(1,2),mpq(9,10),mpq(1),mpq(11,10),mpq(3,2),mpq(2),mpq(3),mpq(5),mpq(10),mpq(40)]
pairs=[(x,y) for x in vals for y in vals if x!=y]
pairs+=[(mpq(random.randint(1,300),random.randint(1,40)),mpq(random.randint(1,300),random.randint(1,40))) for _ in range(60)]
pairs+=[(b+d,b) for b in (mpq(1,3),mpq(2),mpq(7)) for d in (mpq(1,1000),mpq(1,10),mpq(1),mpq(2))]  # a slightly above b, a=b+1, a=b+2
pairs=[(x,y) for x,y in pairs if x!=y]
st={'D12 a>b':[0,0],'D12 a<b':[0,0],'E1 a>b':[0,0],'E1 a<b':[0,0],'T12 between a>b':[0,0]}
ex={k:None for k in st}
for a,b in pairs:
    C=coeffs12(a,b,N); c=max(b/a,(b+1)/(a+1)); c0=b/a; c1=(b+1)/(a+1)
    side='a>b' if a>b else 'a<b'
    for m,(A,B,A2,B2) in C.items():
        k='D12 '+side; st[k][0]+=1
        if not (A2>=0 and c*A2-B2>=0):
            st[k][1]+=1; ex[k]=ex[k] or (float(a),float(b),m)
        if a>b and m!=(1,1):
            st['T12 between a>b'][0]+=1
            if not (A2>0 and c0*A2<B2<c1*A2): st['T12 between a>b'][1]+=1; ex['T12 between a>b']=ex['T12 between a>b'] or (float(a),float(b),m)
    if N<=25:
      for (x,y) in C:
        sA=mpq(0); sB=mpq(0)
        for i in range(x+1):
            for j in range(y):
                if i>=1 and j>=1:
                    pr=comb(x,i)*comb(y-1,j)*beta1_mom(b,i+j,x+y-1-i-j)
                    sA+=pr*C[(i,j)][0]; sB+=pr*C[(i,j)][1]
        EA=C[(x,y)][0]-sA; EB=C[(x,y)][1]-sB
        k='E1 '+side; st[k][0]+=1
        if not (EA>=0 and c*EA-EB>=0): st[k][1]+=1; ex[k]=ex[k] or (float(a),float(b),(x,y))
print('pairs',len(pairs),'box',N)
for k,v in st.items(): print('%-18s states %7d  failures %7d  first %s'%(k,v[0],v[1],ex[k]))
