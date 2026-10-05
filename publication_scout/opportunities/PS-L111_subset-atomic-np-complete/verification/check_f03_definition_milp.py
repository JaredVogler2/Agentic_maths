#!/usr/bin/env python3
"""Definition-level MILP verifier for the F03 reduction.

Unlike the algebraic checker, this program does NOT assume Delta={A}.
For each candidate nonempty atom set Delta it directly enforces the journal
subset-atomic axioms as integer linear constraints:
- atom rows are unit vectors;
- every nonatom has total decomposition size >=2;
- every atom occurs in at least one molecular decomposition;
- every reaction conserves every atom.

Default audit: every nonempty monotone 3-clause formula on four variables.
Negative control: replace 7 by 6; the all-four-triples unsatisfiable formula
then becomes subset atomic with all molecular counts 2, so the checker must
detect a mismatch.
"""
from itertools import combinations
import argparse
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix

def one_in_three_sat(n, clauses):
    for bits in range(1<<n):
        if all(sum((bits>>i)&1 for i in c)==1 for c in clauses):
            return True
    return False

def subset_atomic(n, clauses, clause_constant=7):
    N=1+2*n  # A, X0,X0',X1,X1',...
    reactions=[]
    for i in range(n):
        r=np.zeros(N,int); p=np.zeros(N,int)
        r[1+2*i]=1; p[2+2*i]=1
        reactions.append((r,p))
    for clause in clauses:
        r=np.zeros(N,int); p=np.zeros(N,int)
        r[0]=clause_constant
        for i in clause: p[1+2*i]+=1
        reactions.append((r,p))

    for mask in range(1,1<<N):
        delta=[a for a in range(N) if (mask>>a)&1]
        delta_set=set(delta); k=len(delta); nv=N*k
        rows=[]; lows=[]; highs=[]
        def ix(S,aidx): return S*k+aidx
        # atomic species are their own unit vectors
        for S in delta:
            for aidx,a in enumerate(delta):
                row=np.zeros(nv); row[ix(S,aidx)]=1
                v=1 if S==a else 0
                rows.append(row); lows.append(v); highs.append(v)
        # molecular size >=2
        molecules=[S for S in range(N) if S not in delta_set]
        for S in molecules:
            row=np.zeros(nv)
            for aidx in range(k): row[ix(S,aidx)]=1
            rows.append(row); lows.append(2); highs.append(np.inf)
        # each atom occurs in at least one molecule
        for aidx in range(k):
            row=np.zeros(nv)
            for S in molecules: row[ix(S,aidx)]=1
            rows.append(row); lows.append(1); highs.append(np.inf)
        # atom conservation
        for r,p in reactions:
            net=p-r
            for aidx in range(k):
                row=np.zeros(nv)
                for S in range(N):
                    if net[S]: row[ix(S,aidx)]=net[S]
                rows.append(row); lows.append(0); highs.append(0)
        A=csr_matrix(np.vstack(rows))
        result=milp(np.zeros(nv),integrality=np.ones(nv),
                    bounds=Bounds(np.zeros(nv),np.full(nv,np.inf)),
                    constraints=LinearConstraint(A,np.array(lows),np.array(highs)),
                    options={"time_limit":1.0})
        if result.success: return True
    return False

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--negative-control",action="store_true")
    args=ap.parse_args()
    n=4; triples=list(combinations(range(n),3))
    mismatches=0; tested=0
    constant=6 if args.negative_control else 7
    for mask in range(1,1<<len(triples)):
        clauses=[triples[j] for j in range(len(triples)) if (mask>>j)&1]
        truth=one_in_three_sat(n,clauses)
        crn=subset_atomic(n,clauses,constant)
        tested+=1
        mismatches += (truth!=crn)
    if args.negative_control:
        assert mismatches>0, "negative control unexpectedly passed"
        print({"tested":tested,"mismatches":mismatches,"negative_control":"DETECTED"})
    else:
        assert mismatches==0
        print({"tested":tested,"mismatches":0,"definition_level":"PASS"})

if __name__=="__main__": main()
