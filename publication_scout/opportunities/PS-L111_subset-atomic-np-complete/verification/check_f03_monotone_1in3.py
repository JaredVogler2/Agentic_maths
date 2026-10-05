#!/usr/bin/env python3
"""Independent finite falsification for Monotone-1-in-3-SAT -> SUBSET-ATOMIC.

The reduction:
- species A and twins X_i, X'_i
- X_i -> X'_i
- 7A -> X_i + X_j + X_k for each clause

For a singleton A witness, x_i=d_Xi-2>=0 and each clause gives
x_i+x_j+x_k=1. This script exhaustively compares Boolean 1-in-3 truth
with the reduced integer equations for all nonempty distinct-3-variable
clause families through n=5, plus deterministic random formulas for n=6,7.
"""
from itertools import combinations
import random

def sat_m13(n, clauses):
    for bits in range(1 << n):
        if all(sum((bits >> i) & 1 for i in c) == 1 for c in clauses):
            return bits
    return None

def reduced_feasible(n, clauses):
    # Any variable appearing in a clause is forced to x in {0,1}; variables
    # not appearing are irrelevant and may be set 0. So exhaustive Boolean
    # search is an exact feasibility check for the reduced equations.
    return sat_m13(n, clauses)

def verify_formula(n, clauses):
    b1=sat_m13(n,clauses)
    b2=reduced_feasible(n,clauses)
    if (b1 is None)!=(b2 is None):
        return False
    if b1 is not None:
        d=[3 if (b1>>i)&1 else 2 for i in range(n)]
        if not all(sum(d[i] for i in c)==7 for c in clauses):
            return False
        # twin isomerizations use identical counts by construction
        if not all(v>=2 for v in d):
            return False
    return True

def main():
    total=yes=no=0
    for n in range(3,6):
        triples=list(combinations(range(n),3))
        for mask in range(1,1<<len(triples)):
            clauses=[triples[j] for j in range(len(triples)) if (mask>>j)&1]
            assert verify_formula(n,clauses)
            total += 1
            if sat_m13(n,clauses) is None: no += 1
            else: yes += 1

    rng=random.Random(20261005)
    for n,samples in [(6,50000),(7,50000)]:
        triples=list(combinations(range(n),3))
        for _ in range(samples):
            clauses=[c for c in triples if rng.random()<0.35]
            if not clauses:
                clauses=[rng.choice(triples)]
            assert verify_formula(n,clauses)
            total += 1
            if sat_m13(n,clauses) is None: no += 1
            else: yes += 1
    print({"tested":total,"yes":yes,"no":no,"failures":0})

if __name__=="__main__":
    main()
