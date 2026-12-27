"""Verify modified leapfrog examples with no optimizer. Python 3.10+."""
from itertools import combinations
from pathlib import Path
from collections import Counter, defaultdict
import json

if not __debug__:
    raise RuntimeError("Enable assertions")


def edge(a,b):
    return tuple(sorted((a,b)))


def boundary(f):
    return list(zip(f,f[1:]+f[:1]))


def connected(adj):
    seen={next(iter(adj))}
    todo=list(seen)
    while todo:
        for v in adj[todo.pop()]-seen:
            todo.append(v)
            seen.add(v)
    return seen==set(adj)


def parent(N,faces):
    # Consistently oriented, closed genus-zero map with simple dual.
    arcs={}
    adj=defaultdict(set)
    for i,f in enumerate(faces,N):
        assert len(f) in (5,6) and len(f)==len(set(f))
        for x,y in boundary(f):
            assert (x,y) not in arcs
            arcs[x,y]=i
            adj[x].add(y)
    assert set(adj)==set(range(N)) and connected(adj)
    assert all(len(a)==3 for a in adj.values())
    assert N-len(arcs)//2+len(faces)==2
    dual=set()
    for (x,y),i in arcs.items():
        j=arcs[y,x]
        assert j!=i
        dual.add(edge(i,j))
    assert len(dual)*2==len(arcs)
    return arcs,adj


def verify(N,faces,arcs,adj,picked):
    tags={edge(u,v) for u,v in arcs}
    triangles={tuple(sorted((u,v,c))) for (u,v),c in arcs.items()}
    used=set()
    for u,v in picked:
        x,y=arcs[u,v],arcs[v,u]
        assert len(faces[x-N])==len(faces[y-N])==5
        assert not {u,v,x,y}&used
        used.update((u,v,x,y))
        triangles.remove(tuple(sorted((u,v,x))))
        triangles.remove(tuple(sorted((u,v,y))))
        triangles.update((tuple(sorted((u,x,y))),tuple(sorted((v,x,y)))))
        tags.remove(edge(u,v))
        tags.add(edge(x,y))
    assert len(triangles)==3*N
    around=defaultdict(set)
    sides=defaultdict(list)
    for i,t in enumerate(sorted(triangles)):
        for v in t:
            around[v].add(i)
        for e in combinations(t,2):
            sides[e].append(i)
    dual=defaultdict(set)
    for x,y in sides.values():
        dual[x].add(y)
        dual[y].add(x)
    assert connected(dual) and all(len(s)==3 for s in dual.values())
    assert Counter(map(len,around.values()))=={5:12,6:3*N//2-10}
    for ring in around.values():
        neighbors={v:dual[v]&ring for v in ring}
        assert all(len(s)==2 for s in neighbors.values()) and connected(neighbors)
    pairs=[sides[e] for e in tags]
    assert sorted(x for pair in pairs for x in pair)==list(range(3*N))
    active=set(range(N))-used
    for v in active:
        assert len(around[v])==6 and sum({a,b}<=around[v] for a,b in pairs)==3
    # Delete vertices of degree at most two, then color in reverse order.
    left=set(active)
    order=[]
    while left:
        v=min(w for w in left if len(adj[w]&left)<=2)
        left.remove(v)
        order.append(v)
    color={}
    for v in reversed(order):
        color[v]=min({0,1,2}-{color[w] for w in adj[v] if w in color})
    best=max(({v for v in active if color[v]==c} for c in range(3)),key=len)
    covered=set().union(*(around[v] for v in best))
    assert 6*len(best)==len(covered)
    rest=[(x,y) for x,y in pairs if x not in covered and y not in covered]
    assert sorted(v for pair in rest for v in pair)==sorted(set(dual)-covered)
    bound=(N-2*len(picked)+2)//3
    assert len(best)>=bound
    print(N,3*N,len(picked),bound,len(best),(3*N-20+9)//10)


print("parent child flips guarantee constructed target")
for item in json.loads((Path(__file__).resolve().parent.parent/"results/flip_inputs.json").read_text()):
    N,faces=item["N"],item["faces"]
    arcs,adj=parent(N,faces)
    for k in range(1,7):
        verify(N,faces,arcs,adj,item["edges"][:k])
