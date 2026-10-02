from gadgets import chain_pieces, h_of
def family(t):
    h=h_of(t); fams={}
    base={'2x':lambda x:(2*x)%t,'2x+1':lambda x:(2*x+1)%t}
    for nm,f in base.items():
        perm=[f(x) for x in range(t)]
        inv=[0]*t
        for x,y in enumerate(perm): inv[y]=x
        R=lambda u:t-1-u
        cands={nm:perm,'inv'+nm:inv,'R'+nm:[R(perm[R(x)]) for x in range(t)],'Rinv'+nm:[R(inv[R(x)]) for x in range(t)]}
        for k,p in cands.items():
            if sorted(p)==list(range(t)) and sorted(p[x]-x for x in range(t))==list(range(-h,h+1)): fams[k]=p
    return fams
def check(t):
    lo,mid,hi=chain_pieces(t); fam=family(t); out=[]
    for n0,p0 in fam.items():
        inv0={y:x for x,y in enumerate(p0)}
        D0=sorted(y-inv0[y] for y in lo)
        for n1,p1 in fam.items():
            inv1={y:x for x,y in enumerate(p1)}
            D1=sorted(y-inv1[y] for y in hi)
            if D0==D1: out.append((n0,n1))
    return sorted(fam),out
for t in (7,13,19,25,31,37,43,49,55,61):
    print(t,check(t))
