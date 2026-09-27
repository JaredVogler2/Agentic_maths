#!/usr/bin/env python3
"""Numerical LP dual of the exact-cover relaxation (IRDCS of [1,n] with all moduli >= M). Usage: lp_dual.py n M.
Prints the optimal point weights w and modulus weights z; the tent shape of w motivated Theorem LB."""
import sys
from ortools.linear_solver import pywraplp
# dual: max sum_x w_x - sum_m z_m  s.t. for each class C: sum_{x in C} w_x - z_m <= 0, z>=0, w free; bounded by box
def dual(n,M,box=100):
    s=pywraplp.Solver.CreateSolver("GLOP")
    w={x:s.NumVar(-box,box,"") for x in range(1,n+1)}
    z={m:s.NumVar(0,s.infinity(),"") for m in range(M,n)}
    for m in range(M,n):
        for a in range(1,m+1):
            if a+m<=n:
                s.Add(sum(w[x] for x in range(a,n+1,m))<=z[m])
    s.Add(sum(w.values())-sum(z.values())<=1)
    s.Maximize(sum(w.values())-sum(z.values()))
    s.Solve()
    return s.Objective().Value(),[w[x].solution_value() for x in range(1,n+1)],[z[m].solution_value() for m in range(M,n)]
n,M=int(sys.argv[1]),int(sys.argv[2])
v,w,z=dual(n,M)
print("obj",v)
print("w:"," ".join(f"{x:.2f}" for x in w))
print("z:"," ".join(f"{x:.2f}" for x in z))
