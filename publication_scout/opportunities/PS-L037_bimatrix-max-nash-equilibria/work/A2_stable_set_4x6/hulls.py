# Compute facets of each simplicial 4-polytope with 10 vertices (Firsching data), keep those with >= 32 facets
# (= simple dual P with >= 32 vertices). Float hull + exact check of each facet with Fractions.
import sys, numpy as np, itertools
from fractions import Fraction as F
from scipy.spatial import ConvexHull
from multiprocessing import Pool
def parse(line):
    if ':' in line: tag, rest = line.split(':',1)
    else: tag, rest = 'i?', line
    rows = rest.strip()[2:-2].split('], [')
    P = [[F(x.strip()) for x in r.split(',')] for r in rows]
    return tag.strip(), P
def det(M):
    M=[r[:] for r in M]; n=len(M); d=F(1)
    for c in range(n):
        p=next((r for r in range(c,n) if M[r][c]!=0),None)
        if p is None: return F(0)
        if p!=c: M[c],M[p]=M[p],M[c]; d=-d
        d*=M[c][c]
        for r in range(c+1,n):
            f=M[r][c]/M[c][c]
            if f: M[r]=[a-f*b for a,b in zip(M[r],M[c])]
    return d
def work(line):
    tag,P=parse(line)
    X=np.array([[float(v) for v in p] for p in P])
    h=ConvexHull(X)
    facets=sorted(set(tuple(sorted(s)) for s in h.simplices))
    nf=len(facets)
    if nf<32: return (tag,nf,None,True)
    # exact check: each facet's 4 points span a hyperplane with all other 6 points strictly on one side
    ok=True
    for f in facets:
        base=P[f[0]]
        rows=[[a-b for a,b in zip(P[i],base)] for i in f[1:]]
        signs=set()
        for j in range(10):
            if j in f: continue
            s=det(rows+[[a-b for a,b in zip(P[j],base)]])
            signs.add((s>0)-(s<0))
        if signs!={1} and signs!={-1}: ok=False
    return (tag,nf,facets,ok)
if __name__=='__main__':
    lines=open(sys.argv[1]).read().splitlines()
    out=open(sys.argv[2],'w'); cnt=0; hist={}; bad=0
    with Pool(2) as pool:
        for tag,nf,facets,ok in pool.imap(work,lines,chunksize=200):
            cnt+=1; hist[nf]=hist.get(nf,0)+1
            if not ok: bad+=1
            if facets is not None: out.write(f"{tag} {nf} {int(ok)} {facets}\n")
    print("polytopes processed:",cnt); print("facet-count histogram:",dict(sorted(hist.items()))); print("exact-check failures among >=32:",bad)
