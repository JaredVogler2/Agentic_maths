"""All periodic orbits (isolated, I-A invertible) of period <= K for given speeds, by exact
enumeration of pattern sequences (BBE99's method, done in exact arithmetic).  A pattern word is
accepted when the exact periodic point reproduces the same patterns *allowing ties* (so points
on piece boundaries are found).  Neutral (singular) words are counted separately."""
import itertools, sys, json
from fractions import Fraction as Fr
from cyc import affine_of_pattern, compose, solve_exact
from bb import reset, fixed_point
def patterns(n):
    out=set()
    for recs in itertools.product([0,1],repeat=n-1):
        p=[None]*(n-1); cur=n-1
        for i in range(n-2,-1,-1):
            if recs[i]: cur=i
            p[i]=cur
        out.add(tuple(p))
    return sorted(out)
def admissible(state,r,p):
    x=(Fr(0),)+tuple(state); n=len(x); s=1-x[-1]
    vals=[x[j]+r[j]*s for j in range(n)]
    return all(vals[p[i]]==min(vals[i:]) for i in range(n-1))
def in_simplex(st): 
    x=(Fr(0),)+tuple(st)+(Fr(1),); return all(x[i]<=x[i+1] for i in range(len(x)-1))
def run(v,K):
    v=[Fr(c) for c in v]; r=tuple(c/v[-1] for c in v); n=len(r)
    P=patterns(n); m=n-1
    orbits={}; singular=0
    for k in range(1,K+1):
        for w in itertools.product(P,repeat=k):
            if k>1 and min(w[i:]+w[:i] for i in range(k))!=w: continue  # rotation canonical
            A=[[Fr(int(i==j)) for j in range(m)] for i in range(m)]; b=[Fr(0)]*m
            for p in w:
                Ap,bp=affine_of_pattern(p,r); A,b=compose(Ap,bp,A,b)
            IA=[[Fr(int(i==j))-A[i][j] for j in range(m)] for i in range(m)]
            x=solve_exact(IA,b)
            if x is None: singular+=1; continue
            s=tuple(x); ok=True; orb=[]
            for p in w:
                if not in_simplex(s) or not admissible(s,r,p): ok=False; break
                orb.append(s); s=reset(s,r)
            if not ok or s!=orb[0]: continue
            per=next(q for q in range(1,k+1) if q==k or orb[q]==orb[0])
            key=frozenset(orb[:per])
            orbits[key]=per
    return r,orbits,singular
if __name__=='__main__':
    K=int(sys.argv[1]); v=[Fr(c) for c in sys.argv[2:]]
    r,orbits,sing=run(v,K)
    print('speeds',[str(c) for c in v],'K',K,'singular words',sing,'distinct periodic orbits',len(orbits))
    for o,per in sorted(orbits.items(),key=lambda t:t[1]):
        print(' period',per,sorted(tuple(str(c) for c in s) for s in o))
