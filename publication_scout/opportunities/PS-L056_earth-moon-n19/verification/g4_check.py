#!/usr/bin/env python3
"""Independent finite check for the repaired W2-k3 step in the t=15 proof."""
import itertools
X=[f"x{i}" for i in range(5)]
Y=[f"y{i}" for i in range(1,7)]
Y1=Y[:1]; Y2=Y[1:]
V=X+Y+["p","q"]; E=set()
for A in (X,Y):
    for u,v in itertools.combinations(A,2): E.add(frozenset((u,v)))
for v in X+Y1: E.add(frozenset(("p",v)))
for v in X+Y2: E.add(frozenset(("q",v)))
assert len(E)==41
adj=lambda u,v: frozenset((u,v)) in E
def is_clique(S): return all(adj(u,v) for u,v in itertools.combinations(S,2))
K5q=[set(S) for S in itertools.combinations(V,5) if "q" in S and is_clique(S)]
exp=[set(X)-{x}|{"q"} for x in X]+[set(Y2)-{y}|{"q"} for y in Y2]
assert sorted(map(sorted,K5q))==sorted(map(sorted,exp))
def check_pm(pairs,s):
    verts=[v for pair in pairs for v in pair]
    assert len(pairs)==6 and len(verts)==12 and set(verts)==set(V)-{s}
    for a,b in pairs: assert not adj(a,b)
def bij(A,B,force=None):
    A=list(A); B=list(B); out=[]
    if force:
        a,b=force; assert a in A and b in B
        out.append((a,b)); A.remove(a); B.remove(b)
    return out+list(zip(A,B))
n=0
for x0 in X:
    D=set(X)-{x0}|{"q"}
    for Cv in itertools.combinations([x0]+Y2,3):
        assert sum(v in Y2 for v in Cv)>=2
        for s in Cv:
            for e in [v for v in Cv if v in Y2 and v!=s]:
                if s in Y2:
                    pm=[("p","q")]+bij(X,[y for y in Y if y!=s],force=(x0,e))
                else:
                    pm=[("p",e),("q","y1")]+bij([x for x in X if x!=x0],[y for y in Y if y not in ("y1",e)])
                check_pm(pm,s)
                partner=[b if a==e else a for a,b in pm if e in (a,b)][0]
                assert partner not in D
                n+=1
c1=n
for ys in Y2:
    D=set(Y2)-{ys}|{"q"}
    for Cv in itertools.combinations(X+[ys],3):
        assert sum(v in X for v in Cv)>=2
        for s in Cv:
            for e in [v for v in Cv if v in X and v!=s]:
                if s in X:
                    y2=[y for y in Y2 if y!=ys][0]
                    pm=[("p",y2),("q","y1")]+bij([x for x in X if x!=s],[y for y in Y if y not in ("y1",y2)],force=(e,ys))
                else:
                    pm=[("p","q")]+bij(X,[y for y in Y if y!=s],force=(e,"y1"))
                check_pm(pm,s)
                partner=[b if a==e else a for a,b in pm if e in (a,b)][0]
                assert partner not in D
                n+=1
assert c1==500 and n-c1==500
assert {tuple(sorted(t)) for t in itertools.product(range(5),repeat=3) if sum(t)==10}=={(2,4,4),(3,3,4)}
print("G4 CHECK ALL OK: 1000 explicit matching instances")
