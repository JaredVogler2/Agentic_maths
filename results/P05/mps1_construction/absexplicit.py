import itertools
from gadgets import tq_third_offsets
def parts(k):
    t=6*k+1
    Fa=list(range(-6*k-1,-3*k))            # 3k+1
    Fd=list(range(-3*k+2,0,3))             # k
    Fb=list(range(-3*k+1,9*k-1,3))         # 4k
    Fc=list(range(6*k+3,9*k-2,3))          # k-1
    Fe=list(range(9*k,12*k+2))             # 3k+2
    occ=set(tq_third_offsets(t)); F=sorted(o for o in range(-t,2*t) if o not in occ)
    assert sorted(Fa+Fd+Fb+Fc+Fe)==F,(k)
    return dict(Fa=Fa,Fd=Fd,Fb1=Fb[:2*k],Fb2=Fb[2*k:],Fc=Fc,Fe=Fe)
def matching(k, order, rev):
    P=parts(k); x=0; pairs=[]
    for name in order:
        ys=P[name]
        if name in rev: ys=ys[::-1]
        for y in ys: pairs.append((x,y)); x+=1
    return pairs
def ok(k, order, rev):
    pairs=matching(k,order,rev)
    E=sorted(y-x for x,y in pairs)
    return E==list(range(-9*k-1,3*k+1))
names=['Fa','Fd','Fb1','Fb2','Fc','Fe']
sols=[]
for order in itertools.permutations(names):
    for r in range(64):
        rev={n for i,n in enumerate(names) if r>>i&1}
        if all(ok(k,order,rev) for k in (2,3,4,5,6,7)):
            sols.append((order,sorted(rev)))
print(len(sols)); print(sols[:10])
