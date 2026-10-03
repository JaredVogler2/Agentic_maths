"""Reproduce Malinovsky (2020) Example 1 / Table 1 (q = 0.62,0.62,0.65,0.68)."""
from fractions import Fraction as F
from itertools import permutations
from nested_dp import gpta_cost, gpta_best, make_solver, pairwise_adaptive
qv = [F(62,100), F(62,100), F(65,100), F(68,100)]
# Table 1 permutations listed by q values
table = [("0.68 0.65 0.62 0.62",3.8576),("0.68 0.62 0.65 0.62",3.8449),("0.68 0.62 0.62 0.65",3.8545),
("0.65 0.68 0.62 0.62",3.8576),("0.65 0.62 0.68 0.62",3.8449),("0.65 0.62 0.62 0.68",3.8659),
("0.62 0.65 0.68 0.62",3.8449),("0.62 0.65 0.62 0.68",3.8659),("0.62 0.68 0.65 0.62",3.8449),
("0.62 0.68 0.62 0.65",3.8545),("0.62 0.62 0.68 0.65",3.8749),("0.62 0.62 0.65 0.68",3.8863)]
n=0
for s,ep in table:
    vals=[F(x) for x in s.split()]
    used=[False]*4; order=[]
    for v in vals:
        for i in range(4):
            if not used[i] and qv[i]==v: used[i]=True; order.append(i); break
    c=gpta_cost(qv,order); n+=1
    print(s, "GPTA exact =", c, "=", f"{float(c):.6f}", "paper EP =", ep, "match4dp" if round(float(c),4)==ep else "DIFF")
V,full=make_solver(qv)
opt=V(full,0)
print("OPT nested (all procedures) =", opt, "=", f"{float(opt):.7f}")
b,a=gpta_best(qv); print("GPTA* =", b, float(b), "order", a)
print("adaptive GPTA-structured =", float(pairwise_adaptive(qv)))
V2,_=make_solver(qv,maxsize=2); print("nested restricted to |test from B|<=2:", float(V2(full,0)))
print("checked", n, "table rows")
