"""Independent cross-check of the stable-set bound via CP-SAT ILP:
max sum x s.t. x_u+x_v<=1, y_u+y_v<=1 (edges), x_i+y_i<=1, sum x = sum y.
Usage: python3 ilp_check.py hullfile [names_file]  -> prints name k"""
import sys
from ortools.sat.python import cp_model
def kstar(F):
    V=len(F); E=[(i,j) for i in range(V) for j in range(i+1,V) if bin(F[i]&F[j]).count('1')==3]
    m=cp_model.CpModel(); x=[m.NewBoolVar('')for _ in range(V)]; y=[m.NewBoolVar('')for _ in range(V)]
    for i,j in E: m.Add(x[i]+x[j]<=1); m.Add(y[i]+y[j]<=1)
    for i in range(V): m.Add(x[i]+y[i]<=1)
    m.Add(sum(x)==sum(y)); m.Maximize(sum(x))
    s=cp_model.CpSolver(); s.parameters.num_workers=1; s.parameters.max_time_in_seconds=600
    st=s.Solve(m); assert st==cp_model.OPTIMAL, st
    return int(s.ObjectiveValue())
want=None
if len(sys.argv)>2: want=set(open(sys.argv[2]).read().split())
for line in open(sys.argv[1]):
    t=line.split('|')[0].split(); name=t[0]
    if want is not None and name not in want: continue
    F=list(map(int,t[7:])); print(name,kstar(F),flush=True)
