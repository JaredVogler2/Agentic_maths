import itertools
def DG(m):
    X=[f"x{i}" for i in range(5)]; Y=[f"y{i}" for i in range(1,7)]; Y1=Y[:m]; Y2=Y[m:]
    V=X+Y+["p","q"]; E=set()
    for A in (X,Y):
        for u,v in itertools.combinations(A,2): E.add(frozenset((u,v)))
    for v in X+Y1: E.add(frozenset(("p",v)))
    for v in X+Y2: E.add(frozenset(("q",v)))
    return V,E,X,Y,Y1,Y2
def partitions(V,E,k):
    """all partitions of V into <=k independent sets (unlabelled)"""
    V=list(V); out=[]
    def rec(i,classes):
        if i==len(V): out.append([frozenset(c) for c in classes]); return
        v=V[i]
        for c in classes:
            if all(frozenset((v,u)) not in E for u in c):
                c.append(v); rec(i+1,classes); c.pop()
        if len(classes)<k:
            classes.append([v]); rec(i+1,classes); classes.pop()
    rec(0,[]); return out
def cliques(V,E,size):
    return [set(c) for c in itertools.combinations(V,size) if all(frozenset(p) in E for p in itertools.combinations(c,2))]
def rainbow(C,P):
    cls={v:j for j,c in enumerate(P) for v in c}
    return len({cls[v] for v in C})==len(C)
if __name__=="__main__":
    ok=True
    for m in (1,2,3):
        V,E,X,Y,Y1,Y2=DG(m)
        assert len(E)==41
        # 7-critical: not 6-colourable, every edge-deleted is 6-colourable
        assert partitions(V,E,6)==[]
        for e in E:
            assert partitions(V,E-{e},6), e
        alpha=max(len(S) for r in range(1,4) for S in itertools.combinations(V,r) if all(frozenset(p) not in E for p in itertools.combinations(S,2)))
        om=max(r for r in range(1,8) if cliques(V,E,r))
        K6=cliques(V,E,6); K5=cliques(V,E,5)
        print(f"m={m}: e=41, 7-critical OK, alpha={alpha}, omega={om}, #K6={len(K6)} {[sorted(c) for c in K6]}")
        AR6={}; 
        for s in V:
            Vs=[v for v in V if v!=s]; Es={e for e in E if s not in e}
            P=partitions(Vs,Es,6)
            forced=[tuple(sorted(pq)) for pq in itertools.combinations(Vs,2) if all(any(set(pq)<=c for c in Pi) for Pi in P)]
            ar6=[frozenset(C) for C in itertools.combinations(Vs,6) if all(rainbow(C,Pi) for Pi in P)]
            AR6[s]=ar6
            # (K)
            for C in ar6:
                if not any(K<=set(C)|{s} for K in K6): print("K FAIL",m,s,C); ok=False
            print(f"  s={s}: #6col partitions={len(P)} forced={forced} AR6={[sorted(C) for C in ar6]}")
            # (E): for every non-edge e: R+e-s 6-colourable unless R+e has K7
            for e in itertools.combinations(V,2):
                fe=frozenset(e)
                if fe in E: continue
                E2=E|{fe}
                hasK7=any(all(frozenset(p) in E2 for p in itertools.combinations(c,2)) for c in itertools.combinations(V,7) if set(e)<=set(c))
                col= any(not any(set(e)<=c for c in Pi) for Pi in P) if s not in e else True
                if not col and not hasK7: print("E FAIL",m,s,e); ok=False
                if not col: assert tuple(sorted(e)) in forced
        # (K'): 6-set always-rainbow for >=2 distinct s => 6-clique
        from collections import Counter
        cnt=Counter(C for s in V for C in AR6[s])
        for C,k in cnt.items():
            if k>=2 and set(C) not in K6: print("K' FAIL",m,sorted(C),k); ok=False
        print("  6-sets AR for >=2 s:",[(sorted(C),k) for C,k in cnt.items() if k>=2])
        # (D5): 5-set always rainbow in R-s for all s outside => 5-clique
        Ps={s:partitions([v for v in V if v!=s],{e for e in E if s not in e},6) for s in V}
        d5=[]
        for D in itertools.combinations(V,5):
            if all(all(rainbow(D,Pi) for Pi in Ps[s]) for s in V if s not in D): d5.append(set(D))
        bad=[sorted(D) for D in d5 if D not in K5]
        print("  D5: #sets",len(d5),"#K5",len(K5),"non-clique:",bad); ok = ok and not bad
    print("ALL OK" if ok else "FAILURES")
