"""Numerical test of Lemma E_n (every rotating-face return map is expanding) for n=4..7 and random
strictly decreasing speeds.  Float only (EXPERIMENTAL)."""
import numpy as np, itertools, random
random.seed(5)
def run(n,trials):
    m=n-1; worst=np.inf; cnt=0
    G=np.zeros((n,m))
    for k in range(1,n+1):
        if k<=m: G[k-1,k-1]+=1
        if k>=2: G[k-1,k-2]-=1
    for _ in range(trials):
        r=sorted([1+random.random()*random.choice([0.05,0.5,3]) for _ in range(n-1)],reverse=True)+[1.0]
        if len(set(r))<n: continue
        for size in range(0,n-1):
            for Z in itertools.combinations(range(1,n+1),size):
                Zk=set(Z); M=np.eye(m)
                for _s in range(n):
                    p=[None]*(n+1); p[n]=n
                    for i in range(n-1,0,-1): p[i]= i if i not in Zk else p[i+1]
                    L=np.zeros((m,m))
                    for i in range(1,n):
                        j=p[i]
                        if j>=2: L[i-1,j-2]+=1
                        L[i-1,m-1]-=r[j-1]
                    M=L@M; Zk={k+1 if k<n else 1 for k in Zk}
                if Z: 
                    A=G[[k-1 for k in Z],:]; _,s,Vt=np.linalg.svd(A); B=Vt[len(Z):].T
                else: B=np.eye(m)
                C=np.linalg.lstsq(B,M@B,rcond=None)[0]
                ev=min(abs(np.linalg.eigvals(C))); worst=min(worst,ev); cnt+=1
    return cnt,worst
for n in (4,5,6,7):
    cnt,w=run(n,300 if n<7 else 100)
    print(f"n={n}: {cnt} (speeds, face) pairs; smallest |eigenvalue| of a face return map = {w:.6f}  (expanding iff > 1)")
