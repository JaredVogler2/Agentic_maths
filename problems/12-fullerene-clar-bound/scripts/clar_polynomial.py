"""Count all Clar covers of each archived graph with a given number of
hexagons, distinguishing residual matchings. No published faces used."""
import json,sys
from functools import lru_cache
from collections import Counter


def polynomial(adj):
    n=len(adj)
    assert all(len(set(row))==len(row)==3 for row in adj)
    darts={(a,b) for a in range(n) for b in adj[a]}
    assert all((b,a) in darts for a,b in darts)
    faces=[]
    while darts:
        start=a,b=min(darts); ring=[]
        while True:
            darts.remove((a,b));ring.append(a)
            a,b=b,adj[b][(adj[b].index(a)+1)%3]
            if (a,b)==start: break
        assert len(ring) in (5,6) and len(set(ring))==len(ring)
        faces.append(ring)
    assert Counter(map(len,faces))=={5:12,6:n//2-10}
    choices=[[] for _ in adj]
    for item in [[i,j] for i,row in enumerate(adj) for j in row if i<j]+[f for f in faces if len(f)==6]:
        for i in item: choices[i].append((sum(1<<j for j in item),int(len(item)==6)))
    @lru_cache(maxsize=500000)
    def rec(left):
        if not left:return (1,)
        options=None; bits=left
        while bits:
            bit=bits&-bits; bits^=bit
            viable=[t for t in choices[bit.bit_length()-1] if left&t[0]==t[0]]
            if not viable:return ()
            if options is None or len(viable)<len(options):options=viable
            if len(options)==1:break
        coeff=[0]*(left.bit_count()//6+1)
        for block,hexagon in options:
            for k,v in enumerate(rec(left^block)):
                coeff[k+hexagon]+=v
        while coeff and not coeff[-1]:coeff.pop()
        return tuple(coeff)
    poly=rec((1<<n)-1)
    rec.cache_clear()
    return poly


for row in json.load(open(sys.argv[1])):
    poly=polynomial(row['rotation_system'])
    value=len(poly)-1
    print(row['label'],value,poly,flush=True)
    assert value==row['clar_number'] and 10*value<row['v']-20
