#!/usr/bin/env python3
"""Independent finite check for PS-L065 F06.

Generates unlabelled unrooted binary tree shapes by edge insertion, independently of work/phylo.py.
For n=7..18 it verifies that the graph on cherries joined when their attachment vertices are at
interior-edge distance <3 has maximum degree <=1. This is a finite regression check of the analytic
cherry-packing lemma, not its proof.
"""
from collections import deque
from itertools import combinations
from math import ceil


def edges(a):
    return [(u,v) for u in range(len(a)) for v in a[u] if u < v]


def rooted_code(a, v, p=-1):
    kids=sorted(rooted_code(a,w,v) for w in a[v] if w != p)
    return "("+"".join(kids)+")"


def centers(a):
    deg=[len(x) for x in a]
    q=deque(i for i,d in enumerate(deg) if d <= 1)
    rem=len(a)
    while rem > 2:
        layer=list(q); q.clear(); rem-=len(layer)
        for v in layer:
            for w in a[v]:
                deg[w]-=1
                if deg[w] == 1: q.append(w)
    return list(q)


def canonical(a):
    c=centers(a)
    if len(c)==1: return rooted_code(a,c[0])
    u,v=c
    return "|".join(sorted((rooted_code(a,u,v), rooted_code(a,v,u))))


def attach(a,e):
    u,v=e
    b=[x[:] for x in a]+[[],[]]
    leaf=len(a); mid=len(a)+1
    b[u].remove(v); b[v].remove(u)
    for x,y in ((u,mid),(v,mid),(leaf,mid)):
        b[x].append(y); b[y].append(x)
    return b


def distance(a,s,t):
    q=deque([s]); d={s:0}
    while q:
        v=q.popleft()
        if v==t: return d[v]
        for w in a[v]:
            if w not in d:
                d[w]=d[v]+1; q.append(w)
    raise AssertionError("disconnected")


def cherry_parents(a):
    leaves={v for v,x in enumerate(a) if len(x)==1}
    return [v for v,x in enumerate(a)
            if len(x)==3 and sum(w in leaves for w in x)==2]


def main():
    star=[[3],[3],[3],[0,1,2]]
    shapes={3:[star]}
    for n in range(4,19):
        seen={}
        for t in shapes[n-1]:
            for e in edges(t):
                z=attach(t,e)
                seen.setdefault(canonical(z),z)
        shapes[n]=list(seen.values())

    print("n shapes max_cherries max_close_degree min_alpha_margin c>=9_shapes c>=9_fail")
    for n in range(7,19):
        max_c=max_deg=eligible=fail=0
        min_margin=10**9
        for t in shapes[n]:
            cp=cherry_parents(t)
            close=[]
            deg={v:0 for v in cp}
            for u,v in combinations(cp,2):
                if distance(t,u,v) < 3:
                    close.append((u,v)); deg[u]+=1; deg[v]+=1
            md=max(deg.values(),default=0)
            assert md <= 1, (n,canonical(t),cp,close)
            # Since the close graph is a matching, its maximum independent set is c-|E|.
            alpha=len(cp)-len(close)
            assert alpha >= ceil(len(cp)/2)
            max_c=max(max_c,len(cp)); max_deg=max(max_deg,md)
            min_margin=min(min_margin,alpha-ceil(len(cp)/2))
            if len(cp)>=9:
                eligible+=1
                if alpha<5: fail+=1
        print(n,len(shapes[n]),max_c,max_deg,min_margin,eligible,fail)
    print("PASS: every shape n=7..18 has close-cherry graph of maximum degree <=1")


if __name__=="__main__":
    main()
