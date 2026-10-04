#!/usr/bin/env python3
"""SALBP-1 by CP-SAT (independent of BBR): x[i,k] binary with earliest/latest station windows
(E_i = ceil(head_i/c), L_i = M - ceil(tail_i/c)+1 with heads/tails incl. own time), precedence via station index
s_i = sum k x[i,k], station capacity, minimise number of stations.  Usage: cpsat_salbp1.py inst.alb timelimit [solfile]"""
import sys, math, time
from ortools.sat.python import cp_model
from alb import read_alb
def solve(path, tl, solfile=None, workers=2):
    n,c,t,prec=read_alb(path)
    succ=[[] for _ in range(n)]; pred=[[] for _ in range(n)]
    for a,b in prec: succ[a-1].append(b-1); pred[b-1].append(a-1)
    # topological order
    indeg=[len(p) for p in pred]; order=[i for i in range(n) if indeg[i]==0]; k=0
    while k<len(order):
        for j in succ[order[k]]:
            indeg[j]-=1
            if indeg[j]==0: order.append(j)
        k+=1
    assert len(order)==n
    # heads/tails: total time of all (transitive) predecessors incl. self
    anc=[set() for _ in range(n)]
    for i in order:
        for p in pred[i]: anc[i]|=anc[p]|{p}
    desc=[set() for _ in range(n)]
    for i in reversed(order):
        for s in succ[i]: desc[i]|=desc[s]|{s}
    E=[math.ceil((t[i]+sum(t[a] for a in anc[i]))/c) for i in range(n)]
    Tl=[math.ceil((t[i]+sum(t[d] for d in desc[i]))/c) for i in range(n)]
    LB1=math.ceil(sum(t)/c)
    # heuristic UB: station-oriented first fit in topological order (largest time first among available)
    assign={}; done=set(); st=0
    while len(done)<n:
        st+=1; load=0
        while True:
            av=[i for i in range(n) if i not in done and all(p in done for p in pred[i]) and load+t[i]<=c]
            if not av: break
            i=max(av,key=lambda i:t[i]); done.add(i); assign[i]=st; load+=t[i]
    M=st
    m=cp_model.CpModel()
    L=[M-Tl[i]+1 for i in range(n)]
    x={}
    for i in range(n):
        for k in range(E[i],L[i]+1): x[i,k]=m.NewBoolVar('')
        m.AddExactlyOne([x[i,k] for k in range(E[i],L[i]+1)])
    s=[m.NewIntVar(E[i],L[i],'') for i in range(n)]
    for i in range(n): m.Add(s[i]==sum(k*x[i,k] for k in range(E[i],L[i]+1)))
    for a,b in prec: m.Add(s[a-1]<=s[b-1])
    for k in range(1,M+1):
        terms=[t[i]*x[i,k] for i in range(n) if (i,k) in x]
        if terms: m.Add(sum(terms)<=c)
    obj=m.NewIntVar(max(LB1,max(E)),M,'obj')
    for i in range(n): m.Add(obj>=s[i])
    m.Minimize(obj)
    for i in range(n): m.AddHint(s[i],assign[i])
    sv=cp_model.CpSolver(); sv.parameters.max_time_in_seconds=tl; sv.parameters.num_workers=workers
    t0=time.time(); r=sv.Solve(m)
    res=dict(status=sv.StatusName(r),obj=sv.ObjectiveValue() if r in (cp_model.OPTIMAL,cp_model.FEASIBLE) else None,
             bound=sv.BestObjectiveBound(),LB1=LB1,UBheur=M,time=round(time.time()-t0,2))
    if solfile and r in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        with open(solfile,'w') as f:
            for i in range(n): f.write(f"{i+1} {sv.Value(s[i])}\n")
    return res
if __name__=='__main__':
    print(solve(sys.argv[1], float(sys.argv[2]), sys.argv[3] if len(sys.argv)>3 else None))
