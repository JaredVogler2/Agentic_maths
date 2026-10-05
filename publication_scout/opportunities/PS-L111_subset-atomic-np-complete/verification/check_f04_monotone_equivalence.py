#!/usr/bin/env python3
"""Definition-level finite falsification for the F04 MONOTONE-1-IN-3-SAT reduction.

No solver dependency. For every subset of all distinct 3-variable clauses on
n=3,4,5 variables, compare:
  (A) exhaustive Boolean one-in-three satisfiability, and
  (B) exhaustive molecular counts d_j in {2,3} satisfying d_i+d_j+d_k=7.

Why {2,3} is exhaustive for variables occurring in clauses:
each d_j>=2 and each clause sums three such values to 7, hence every incident
d_j is at most 3. Unused variables do not affect either decision problem.

This checks the clause-encoding equivalence only. The twin-exclusion lemma is
a symbolic proof obligation in THEOREM.md; an optional MILP cross-check can
enumerate arbitrary atom sets separately.
"""
from itertools import combinations, product

def boolean_sat(n, clauses):
    for bits in product((0,1), repeat=n):
        if all(sum(bits[i] for i in c)==1 for c in clauses):
            return True
    return False

def molecular_feasible(n, clauses):
    used=sorted({i for c in clauses for i in c})
    if not clauses:
        return True
    for vals in product((2,3), repeat=len(used)):
        d=dict(zip(used,vals))
        if all(sum(d[i] for i in c)==7 for c in clauses):
            return True
    return False

def main():
    total=yes=no=0
    by_n={}
    for n in range(3,6):
        universe=list(combinations(range(n),3))
        ct=cy=cn=0
        for mask in range(1<<len(universe)):
            clauses=[universe[k] for k in range(len(universe)) if (mask>>k)&1]
            a=boolean_sat(n,clauses)
            b=molecular_feasible(n,clauses)
            assert a==b,(n,clauses,a,b)
            ct+=1; total+=1
            if a: cy+=1; yes+=1
            else: cn+=1; no+=1
        by_n[n]=(ct,cy,cn)
    print({"checked":total,"yes":yes,"no":no,"failures":0,"by_n":by_n})

if __name__=="__main__":
    main()
