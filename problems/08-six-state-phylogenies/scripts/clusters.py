"""Local certificates for degree-three branching clusters with <=6 vertices.
The topology is checked against all subcubic unlabelled trees via leaf addition.
The encoded continuations are checked in both directions of every core edge."""
from collections import Counter

data = [
(4,'01 12 23','012355646',[2,4,3,0,8,1]),
(4,'01 02 03','024143556',[4,2,6,1,8,1]),
(5,'01 12 23 34','34035262141',[2,5,3,0,9,8,10,2]),
(5,'01 02 03 34','02341354265',[5,2,7,1,4,1,10,0]),
(6,'01 12 23 34 45','3403451612256',[2,6,3,0,10,9,5,2,12,3]),
(6,'01 02 03 34 45','1460120534325',[6,2,8,1,4,1,11,10,12,3]),
(6,'01 02 03 34 25','0523316264540',[6,2,5,1,9,1,10,0,12,8]),
(6,'01 02 03 34 35','0523512644063',[6,2,8,1,4,1,10,5,12,0])]


def adjacency(h,edges):
    adj=[[] for _ in range(h)]
    for a,b in edges:
        adj[a].append(b)
        adj[b].append(a)
    return adj


def canon(h,edges):
    adj=adjacency(h,edges)
    assert len(edges)==h-1 and max(map(len,adj))<=3
    seen={0}
    for _ in range(h):
        seen.update(v for u in list(seen) for v in adj[u])
    assert len(seen)==h
    def rooted(u,p):
        return '('+''.join(sorted(rooted(v,u) for v in adj[u] if v!=p))+')'
    return min(rooted(u,-1) for u in range(h))


def check(h,core,colors,cont):
    edges=[tuple(map(int,e)) for e in core.split()]
    key=canon(h,edges)
    nxt=dict(zip([e for a,b in edges for e in [(a,b),(b,a)]],cont,strict=True))
    stub=h
    for u,row in enumerate(adjacency(h,edges)):
        for _ in range(3-len(row)):
            edges.append((u,stub));stub+=1
    adj=adjacency(stub,edges)
    color={frozenset(e):int(c) for e,c in zip(edges,colors,strict=True)}
    assert set(colors)<=set('0123456') and max(Counter(colors).values())<=2
    for u in range(h):
        paths=[]
        for v in adj[u]:
            a,b=u,v
            path=set()
            while True:
                path.add(color[frozenset((a,b))])
                if b>=h:break
                z=nxt[a,b]
                assert z in adj[b] and z!=a
                a,b=b,z
            assert all(path.isdisjoint(prev) for prev in paths)
            paths.append(path)
        assert len(paths)==3
    return key


trees={canon(1,[]):[]}
for h in range(1,7):
    if h>=4:
        verified={check(*r) for r in data if r[0]==h}
        assert verified==set(trees)
    print(h,len(trees),"templates checked" if h>=4 else "all edges distinct")
    expanded={}
    for edges in trees.values():
        for v,row in enumerate(adjacency(h,edges)):
            if len(row)<3:
                new=edges+[(v,h)]
                expanded[canon(h+1,new)]=new
    trees=expanded
