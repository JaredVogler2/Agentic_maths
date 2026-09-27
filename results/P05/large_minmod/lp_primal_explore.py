#!/usr/bin/env python3
"""Exploratory: primal LP relaxation support (which (a,m) classes carry weight) for n, M."""
import sys
from ortools.linear_solver import pywraplp
n,M=int(sys.argv[1]),int(sys.argv[2])
s=pywraplp.Solver.CreateSolver("GLOP")
y={}
for m in range(M,n):
    for a in range(1,m+1):
        if a+m<=n: y[a,m]=s.NumVar(0,1,"")
for m in range(M,n):
    s.Add(sum(y[a,m] for a in range(1,m+1) if (a,m) in y)<=1)
for x in range(1,n+1):
    s.Add(sum(y[a,m] for (a,m) in y if a<=x and (x-a)%m==0)==1)
s.Minimize(sum(v*m for (a,m),v in y.items()))
print(s.Solve())
N=n+1
for (a,m),v in sorted(y.items(),key=lambda k:k[0][1]):
    if v.solution_value()>1e-6:
        pts=list(range(a,n+1,m))
        print(m, round(m/N,3), [round(p/N,3) for p in pts], round(v.solution_value(),2))
