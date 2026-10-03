# Boundary test of the RT SAT encoder: random tiny RCPSP instances, optimum by SAT bisection vs exhaustive brute force.
import random, itertools, os, tempfile
from rcpsp_sat import decide
random.seed(777)
def brute(n,K,cap,d,r,succ,H):
    best=None
    real=list(range(1,n-1))
    for S in itertools.product(range(H+1),repeat=len(real)):
        st=[0]+list(S)+[0]
        st[n-1]=max(st[j]+d[j] for j in range(n-1))
        ok=all(st[i]+d[i]<=st[j] for i in range(n) for j in succ[i])
        if not ok: continue
        ms=st[n-1]
        if best is not None and ms>=best: continue
        for k in range(K):
            for t in range(ms):
                if sum(r[j][k] for j in range(n) if st[j]<=t<st[j]+d[j])>cap[k]: ok=False;break
            if not ok: break
        if ok: best=ms
    return best
agree=0; N=40
for it in range(N):
    m=random.randint(3,5); n=m+2; K=random.randint(1,2); cap=[random.randint(2,4) for _ in range(K)]
    d=[0]+[random.randint(1,3) for _ in range(m)]+[0]
    r=[[0]*K]+[[random.randint(0,cap[k]) for k in range(K)] for _ in range(m)]+[[0]*K]
    succ=[[] for _ in range(n)]
    for i in range(1,n-1):
        for j in range(i+1,n-1):
            if random.random()<0.25: succ[i].append(j+1)
    for i in range(1,n-1):
        if not any(i+1 in succ[p] for p in range(n)): succ[0].append(i+1)
        if not succ[i]: succ[i].append(n)
    toks=[n,K]+cap
    for j in range(n): toks+= [d[j]]+r[j]+[len(succ[j])]+succ[j]
    fn=tempfile.mktemp(suffix='.rcp'); open(fn,'w').write(' '.join(map(str,toks)))
    succ0=[[x-1 for x in s] for s in succ]
    H=sum(d); bf=brute(n,K,cap,d,r,succ0,H)
    T=H
    while T>=0 and decide(fn,T,60)['status']=='SAT': T-=1
    sat_opt=T+1
    agree+= (bf==sat_opt)
    if bf!=sat_opt: print('MISMATCH',it,bf,sat_opt,toks)
    os.remove(fn)
print('ENCODER BOUNDARY TEST: %d random instances, %d agree with brute force'%(N,agree))
