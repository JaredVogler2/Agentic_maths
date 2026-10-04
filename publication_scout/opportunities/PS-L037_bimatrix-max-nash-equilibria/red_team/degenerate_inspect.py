# Inspect entries flagged DEGENERATE by rt_check.c with exact Fractions (independent re-derivation):
# list supporting hyperplanes through >= 5 points (non-simplex facets / degenerate faces).
import sys, itertools
from fractions import Fraction as Fr
import sympy as sp
tags = set(sys.argv[2].split(','))
def det(M): return sp.Matrix(M).det()
for line in open(sys.argv[1]):
    t = line.split()
    if t[0] not in tags: continue
    nv = int(t[1]); v = [int(x) for x in t[2:]]; P = [v[5*i:5*i+5] for i in range(nv)]
    supp = {}
    for S in itertools.combinations(range(nv), 4):
        sg = [det([P[i] for i in S] + [P[j]]) for j in range(nv) if j not in S]
        if all(s >= 0 for s in sg) or all(s <= 0 for s in sg):
            on = frozenset(list(S) + [j for j in range(nv) if j not in S and det([P[i] for i in S] + [P[j]]) == 0])
            if len(on) >= 4 and sp.Matrix([P[i] for i in S]).rank() == 4: supp[on] = 1
    big = [sorted(F) for F in supp if len(F) > 4]
    print(t[0], "supporting hyperplanes (faces of dim 3):", len(supp), " simplex facets:", sum(1 for F in supp if len(F) == 4),
          " non-simplex facets:", big)
print("entries inspected:", len(tags))
