#!/usr/bin/env python3
"""Independent SALBP-1 solution checker, written from the definition:
 every task assigned to exactly one station in 1..m; for each arc (i,j): station(i) <= station(j);
 for each station k: sum of task times <= cycle time c. Objective = number of stations used (max index).
Usage: check_salbp1.py instance.alb solution.txt   (solution: lines 'task station')
Prints number of tasks/arcs/stations checked and the objective. Exit 1 on any violation."""
import sys
from alb import read_alb
def check(inst, assign):
    n,c,t,prec=inst
    assert len(assign)==n, f"assigned {len(assign)} of {n} tasks"
    for i in range(1,n+1): assert i in assign and assign[i]>=1, f"task {i} unassigned/bad"
    for (i,j) in prec: assert assign[i]<=assign[j], f"precedence {i}->{j} violated ({assign[i]}>{assign[j]})"
    m=max(assign.values()); load=[0]*(m+1)
    for i,k in assign.items(): load[k]+=t[i-1]
    for k in range(1,m+1): assert load[k]<=c, f"station {k} load {load[k]}>{c}"
    used=sum(1 for k in range(1,m+1) if load[k]>0)
    return m, used, len(prec)
if __name__=='__main__':
    inst=read_alb(sys.argv[1]); assign={}
    for line in open(sys.argv[2]):
        p=line.split()
        if len(p)==2 and p[0].isdigit() and p[1].isdigit():
            a=int(p[0]); assert a not in assign, f"task {a} assigned twice"; assign[a]=int(p[1])
    try:
        m,used,na=check(inst,assign)
    except AssertionError as e:
        print("INVALID:",e); sys.exit(1)
    print(f"VALID: checked {inst[0]} tasks, {na} arcs, {m} stations; stations used (nonempty) = {used}; objective m = {m}")
