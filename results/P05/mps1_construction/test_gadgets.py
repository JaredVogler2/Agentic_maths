from gadgets import *
def valid_class(c,n):
    d=c[1]-c[0]
    return all(c[i+1]-c[i]==d for i in range(len(c)-1)) and c[0]>=1 and c[-1]<=n and c[0]-d<1 and c[-1]+d>n and len(c)>=2
bad=0
for t in [5,7,11,13,17,19,23,25,29,31,35,37,41,43,47,49]:
    h=h_of(t)
    for K in range(5,30):
        n=K*t
        for X in range(K):
            for Y in range(X+1,K):
                okz = Y>=2*X+1 and 2*Y-X>=K+1
                okw = 2*Y-X>=K and Y>=2*X+2
                for f,ok in ((po_z,okz),(po_w,okw)):
                    if not ok: continue
                    cl=f(X,Y,t,K)
                    pts=sorted(p for c in cl for p in c)
                    assert pts==list(range(X*t+1,X*t+t+1))+list(range(Y*t+1,Y*t+t+1)),(f,X,Y)
                    ms=sorted(c[1]-c[0] for c in cl)
                    assert ms==list(range((Y-X)*t-h,(Y-X)*t+h+1)),(f,X,Y,t)
                    for c in cl:
                        if not valid_class(c,n): bad+=1; print('bad',f.__name__,X,Y,t,K,c); break
        for S in range(K):
            for D in range(1,K):
                if 2*D>=S+1 and S+2*D>=K+1 and S+D<=K-2 and S>=D:
                    cl=tq(S,D,t,K)
                    ms=sorted(c[1]-c[0] for c in cl)
                    assert ms==list(range(D*t-h,D*t+h+1))
                    assert sorted(c[1] for c in cl)==list(range(S*t+1,S*t+t+1))
                    assert sorted(c[0] for c in cl)==list(range((S-D)*t+1,(S-D)*t+t+1))
                    th=sorted(c[2] for c in cl); assert th[0]>=(S+D-1)*t+1 and th[-1]<=(S+D+2)*t
                    assert len(set(x%t for x in th))==t
                    for c in cl:
                        if not valid_class(c,n): bad+=1; print('badT',S,D,t,K,c); break
print('bad',bad)
for t in [7,11,13,25]: print(t,[sorted(x) for x in chain_pieces(t)])
