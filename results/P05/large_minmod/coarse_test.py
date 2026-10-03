import sys
from ortools.sat.python import cp_model
k,P=int(sys.argv[1]),int(sys.argv[2]); slack=int(sys.argv[3]) if len(sys.argv)>3 else 3
md=cp_model.CpModel(); L={};R={};lanes={}
for i in range(P+1,k+1):
  for j in range(P+1,k+1):
    if 2*i+j>=k+slack and i+2*j>=k+slack:
      v=md.NewBoolVar(""); L.setdefault(i,[]).append(v); R.setdefault(j,[]).append(v); lanes.setdefault(i+j-2,[]).append(v)
ok=True
for c in range(P+1,k+1):
  if c not in L or c not in R: ok=False; break
  md.AddExactlyOne(L[c]); md.AddExactlyOne(R[c])
for l in lanes.values(): md.AddAtMostOne(l)
s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=30
print(ok and s.StatusName(s.Solve(md)))
