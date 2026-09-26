#!/usr/bin/env python3
"""Search low-complexity statistic partitions for the residual (n,3) problem.

This deliberately does NOT search arbitrary bijections.  It looks for simple cell,
difference, equality and threshold statistics whose distributions agree on Gog and
Magog residual strata across several n, so candidate recursive/local rules have
observable state that an inverse can recover.
"""
from collections import Counter
from p06 import gogmagog as gm

def residual(fam,n):
    xs=list(gm.iter_family(fam,n,3))
    return [x for x in xs if (x[1][0]==1 if fam=="gog" else x[2][1]==1)]

def cells(x):
    return {(i+1,j+1):v for i,r in enumerate(x) for j,v in enumerate(r)}

def features(x,n):
    d=cells(x); out={}
    for p,v in d.items():
        out[f"v{p}"]=v
        out[f"top{p}"]=n-v
        out[f"is1{p}"]=int(v==1)
        out[f"ismax{p}"]=int(v==n)
    ps=list(d)
    for p in ps:
        i,j=p
        for q in ((i,j+1),(i+1,j),(i+1,j-1)):
            if q in d:
                out[f"diff{p}{q}"]=d[q]-d[p]
                out[f"eq{p}{q}"]=int(d[q]==d[p])
    return out

def signatures(fam,n):
    xs=residual(fam,n); fs=[features(x,n) for x in xs]
    keys=sorted(set.intersection(*(set(z) for z in fs)))
    return {k:tuple(sorted(Counter(z[k] for z in fs).items())) for k in keys}

def main():
    # Cross-family exact distribution matches, stable for n=5..7.
    byn={}
    for n in (5,6,7):
        G=signatures("gog",n); M=signatures("magog",n)
        matches=[]
        for kg,sg in G.items():
            for km,sm in M.items():
                if sg==sm: matches.append((kg,km,sg))
        byn[n]={(a,b) for a,b,_ in matches}
        print(n,len(residual("gog",n)),len(matches))
    stable=set.intersection(*(byn[n] for n in byn))
    print("stable matches",len(stable))
    for z in sorted(stable):
        print(z)

if __name__=="__main__":
    main()
