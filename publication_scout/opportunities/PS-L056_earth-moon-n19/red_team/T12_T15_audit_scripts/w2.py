import itertools
from dg import DG, partitions, rainbow
for m in (1,2,3):
    V,E,*_=DG(m)
    Ps={s:partitions([v for v in V if v!=s],{e for e in E if s not in e},6) for s in V}
    Ds=[set(D) for D in itertools.combinations(V,5) if all(all(rainbow(D,P) for P in Ps[s]) for s in V if s not in D)]
    total=0
    for D in Ds:
        V1=[v for v in V if v not in D]
        def good(C,s):
            for P in Ps[s]:
                cls={v:j for j,c in enumerate(P) for v in c}
                if {cls[v] for v in C if v!=s}!={cls[v] for v in D}: return False  # C-s must have exactly D's colours (rainbow, 5 vertices)
            return True
        cands=[]
        for C in itertools.combinations(V,6):
            C=set(C)
            if D<=C: continue           # K9: Z+w+D+i
            out=[s for s in C if s not in D]
            if out and all(good(C,s) for s in out): cands.append(frozenset(C))
        # triples: C_i cap V1 partition V1, each d in D in exactly two C_i
        sols=[]
        for T in itertools.combinations_with_replacement(cands,3):
            if all(sum(v in C for C in T)==1 for v in V1) and all(sum(v in C for C in T)==2 for v in D): sols.append(T)
        total+=len(sols)
        # NB a C_i with C_i subset of D impossible (|C_i|=6>5)
    print(f"m={m}: #D(always-rainbow 5-sets)={len(Ds)}, feasible W2 triples={total}")
