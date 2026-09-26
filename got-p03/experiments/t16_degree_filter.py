#!/usr/bin/env python3
"""Exact checker for the t=16 independent-triple degree-sum obstruction.

Input: whitespace edge list, one 'u v' pair per line, vertices 0..17.
Reports independent triples violating sum(deg)<=29.
"""
import sys,itertools

def load(path):
    E=set()
    for line in open(path):
        s=line.strip()
        if not s or s.startswith("#"): continue
        u,v=map(int,s.split()[:2])
        if u==v or not (0<=u<18 and 0<=v<18): raise ValueError((u,v))
        E.add(tuple(sorted((u,v))))
    return E

def main(path):
    E=load(path)
    deg=[0]*18
    for u,v in E: deg[u]+=1; deg[v]+=1
    bad=[]
    for T in itertools.combinations(range(18),3):
        if all(tuple(sorted(e)) not in E for e in itertools.combinations(T,2)):
            s=sum(deg[v] for v in T)
            if s>=30: bad.append((T,s,tuple(deg[v] for v in T)))
    print("edges",len(E),"degrees",deg)
    print("violating independent triples",len(bad))
    for x in bad[:100]: print(x)
    return 1 if bad else 0

if __name__=="__main__":
    raise SystemExit(main(sys.argv[1]))
