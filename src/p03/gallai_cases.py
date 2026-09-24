# Enumerate join structures K_a v F_1 v ... v F_s of a 10-critical graph on n<=18 vertices
# F_j: k_j-critical with connected complement, k_j>=3, n_j >= 2k_j-1 (Gallai).
# Lower bound on e(F_j): k=3 -> odd cycle: n edges (n odd); k>=4 -> Kostochka-Yancey.
import itertools, math
def ky(k,n):
    if k==3: return n if n%2==1 else None  # 3-critical = odd cycles
    return math.ceil(((k+1)*(k-2)*n - k*(k-3))/(2*(k-1)))
K=10; NMAX=18
surv=[]
def parts(rem, mink):
    # multisets of k_j >=3 summing to <= rem
    yield []
    for k in range(mink, rem+1):
        for rest in parts(rem-k, k):
            yield [k]+rest
for ks in parts(K,3):
    a = K - sum(ks)
    if a<0: continue
    # choose n_j for each
    ranges=[range(2*k-1, NMAX+1) for k in ks]
    for ns in itertools.product(*ranges):
        n = a+sum(ns)
        if n>NMAX: continue
        if not ks and a==K: continue  # K10
        es=[ky(k,m) for k,m in zip(ks,ns)]
        if any(e is None for e in es): continue
        e = a*(a-1)//2 + sum(es) + a*sum(ns) + sum(ns[i]*ns[j] for i in range(len(ns)) for j in range(i+1,len(ns)))
        if e > 6*n-12: continue
        # every sub-join must also satisfy edge bound: check sub-joins of subsets of pieces + subset of apexes
        ok=True
        for aa in range(0,a+1):
            for r in range(0,len(ns)+1):
                for sub in itertools.combinations(range(len(ns)), r):
                    nn=aa+sum(ns[i] for i in sub)
                    if nn<3: continue
                    ee=aa*(aa-1)//2+sum(es[i] for i in sub)+aa*sum(ns[i] for i in sub)+sum(ns[i]*ns[j] for i,j in itertools.combinations(sub,2))
                    if ee>6*nn-12: ok=False
        if ok: surv.append((n,a,list(zip(ks,ns)),e,6*n-12))
for s in sorted(surv): print(s)
