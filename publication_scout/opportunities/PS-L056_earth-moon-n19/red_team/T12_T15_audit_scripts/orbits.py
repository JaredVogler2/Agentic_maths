import networkx as nx, itertools
from networkx.algorithms.isomorphism import GraphMatcher
from dg import DG
allg=[]
for m in (1,2,3):
    G=nx.Graph([tuple(e) for e in DG(m)[1]])
    auts=list(GraphMatcher(G,G).isomorphisms_iter())
    non=[frozenset(p) for p in itertools.combinations(G.nodes,2) if not G.has_edge(*p)]
    orbs=set()
    for e in non: orbs.add(frozenset(frozenset(a[x] for x in e) for a in auts))
    reps=[]
    for o in orbs:
        e=tuple(next(iter(o))); H=G.copy(); H.add_edge(*e)
        k7=max(len(c) for c in nx.find_cliques(H))>=7
        reps.append((sorted(e),len(o),k7)); 
        if not k7: allg.append(H)
    print(f"m={m}: #nonedge orbits={len(orbs)}; K7-free={sum(not r[2] for r in reps)}", reps)
cls=[]
for H in allg:
    if not any(nx.is_isomorphic(H,K) for K in cls): cls.append(H)
print("K7-free DG_m+e up to isomorphism:",len(cls))
