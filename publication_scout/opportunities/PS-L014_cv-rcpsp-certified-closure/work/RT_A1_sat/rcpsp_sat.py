#!/usr/bin/env python3
"""Red-team independent RCPSP decision procedure: time-indexed ORDER encoding to pure CNF
(own weighted sequential-counter PB encoding), solved with CaDiCaL 1.9.5 via python-sat.
Shares no code with the deep-dive's CP-SAT/HiGHS models or checker.
Question answered: does a schedule with makespan <= T exist?  SAT -> schedule (decoded, re-checked by RT checker)."""
import sys, json, time, threading
from pysat.solvers import Solver

def parse(path):
    v=[int(x) for x in open(path).read().split()]
    n,K=v[0],v[1]; cap=v[2:2+K]; p=2+K; d=[];r=[];s=[]
    for j in range(n):
        d.append(v[p]); r.append(v[p+1:p+1+K]); ns=v[p+1+K]; s.append([x-1 for x in v[p+2+K:p+2+K+ns]]); p+=2+K+ns
    assert p==len(v)
    return n,K,cap,d,r,s

class Enc:
    def __init__(s): s.nv=0; s.cl=[]
    def new(s): s.nv+=1; return s.nv
    def add(s,c): s.cl.append(c)

def atmost_weighted(E, lits, w, R):
    """sum w_i*[lit_i] <= R via sequential counter: c[i][v] <-> partial sum of first i+1 terms >= v (only -> needed)."""
    prev=[None]*(R+2)  # prev[v] literal meaning sum so far >= v (v=1..R)
    for i,(x,wi) in enumerate(zip(lits,w)):
        if wi>R: E.add([-x]); 
        cur=[None]*(R+2)
        for v in range(1,R+1):
            c=E.new(); cur[v]=c
            if prev[v] is not None: E.add([-prev[v],c])
            if v<=wi: E.add([-x,c])
            elif prev[v-wi] is not None: E.add([-x,-prev[v-wi],c])
        # overflow: x and prev >= R-wi+1 -> conflict
        if wi<=R:
            lo=R-wi+1
            if lo>=1 and prev[lo] is not None: E.add([-x,-prev[lo]])
        prev=cur

def build(n,K,cap,d,r,succ,T):
    pred=[[] for _ in range(n)]
    for i in range(n):
        for j in succ[i]: pred[j].append(i)
    # topological order
    indeg=[len(pred[j]) for j in range(n)]; order=[j for j in range(n) if indeg[j]==0]; k=0
    while k<len(order):
        i=order[k]; k+=1
        for j in succ[i]:
            indeg[j]-=1
            if indeg[j]==0: order.append(j)
    assert len(order)==n
    ES=[0]*n
    for i in order:
        for j in succ[i]: ES[j]=max(ES[j],ES[i]+d[i])
    LS=[T-d[j] for j in range(n)]
    for i in reversed(order):
        for j in succ[i]: LS[i]=min(LS[i],LS[j]-d[i])
    if any(LS[j]<ES[j] for j in range(n)): return None
    E=Enc(); TRUE=E.new(); E.add([TRUE])
    y={}  # y[j,t] <-> S_j <= t
    def Y(j,t):
        if t<ES[j]: return -TRUE
        if t>=LS[j]: return TRUE
        return y[j,t]
    for j in range(n):
        for t in range(ES[j],LS[j]): y[j,t]=E.new()
        for t in range(ES[j],LS[j]-1): E.add([-y[j,t],y[j,t+1]])
    for i in range(n):
        for j in succ[i]:  # S_i + d_i <= S_j  :  S_j<=t -> S_i<=t-d_i
            for t in range(ES[j],LS[j]):
                a=Y(i,t-d[i])
                if a==TRUE: continue
                if a==-TRUE: E.add([-y[j,t]])
                else: E.add([-y[j,t],a])
    for k in range(K):
        for t in range(T):
            lits=[];w=[]
            for j in range(n):
                if d[j]==0 or r[j][k]==0: continue
                if not (ES[j]<=t<=LS[j]+d[j]-1): continue
                a=Y(j,t); b=Y(j,t-d[j])  # running at t <-> S_j<=t and not S_j<=t-d_j
                if a==-TRUE or b==TRUE: continue
                run=E.new(); cl=[run]
                if a!=TRUE: cl.append(-a)
                if b!=-TRUE: cl.append(b)
                E.add(cl); lits.append(run); w.append(r[j][k])
            if sum(w)>cap[k]: atmost_weighted(E,lits,w,cap[k])
    return E,Y,ES,LS

def decide(path,T,tlim,solver='cadical195'):
    n,K,cap,d,r,succ=parse(path)
    t0=time.time(); b=build(n,K,cap,d,r,succ,T)
    if b is None: return dict(instance=path,T=T,status='UNSAT_CPM',wall=0)
    E,Y,ES,LS=b
    with Solver(name=solver,bootstrap_with=E.cl) as s:
        res=s.solve()   # wall-clock limit enforced by the parent process (decide_limited); CaDiCaL has no interrupt in pysat
        out=dict(instance=path,T=T,vars=E.nv,clauses=len(E.cl),wall=round(time.time()-t0,2))
        if res is None: out['status']='UNKNOWN'
        elif res is False: out['status']='UNSAT'
        else:
            m=set(l for l in s.get_model() if l>0)
            def val(l): return (l in m) if l>0 else (-l not in m)
            starts=[]
            for j in range(n):
                S=next(t for t in range(ES[j],LS[j]+1) if val(Y(j,t)))
                starts.append(S)
            out['status']='SAT'; out['starts']=starts; out['makespan']=max(starts[j]+d[j] for j in range(n))
    return out

def _child(q,path,T,tlim,solver):
    q.put(decide(path,T,tlim,solver))
def decide_limited(path,T,tlim,solver='cadical195'):
    import multiprocessing as mp
    q=mp.Queue(); p=mp.Process(target=_child,args=(q,path,T,tlim,solver)); t0=time.time(); p.start()
    try: out=q.get(timeout=tlim)
    except Exception: out=None
    p.join(1)
    if p.is_alive(): p.terminate(); p.join()
    if out is None: out=dict(instance=path,T=T,status='UNKNOWN',wall=round(time.time()-t0,2))
    return out

if __name__=='__main__':
    print(json.dumps(decide(sys.argv[1],int(sys.argv[2]),float(sys.argv[3]))))
