# Verification specification — PS-L111 / F04

The computational checks are auxiliary falsification tests. The publication claim is proved symbolically in F04/THEOREM.md.

## Checker A: `check_f04_monotone_equivalence.py`
For n=3,4,5:
1. enumerate every possible family of distinct monotone clauses, where a clause is a 3-subset of n variables;
2. decide one-in-three satisfiability by exhaustive Boolean assignments;
3. decide molecular feasibility independently by exhaustive assignments d_j in {2,3} for variables used by clauses;
4. require equality of the two decision values for every formula;
5. print total checked, YES, NO and failure count.

Why {2,3} is complete on used variables: three nonatom counts each >=2 must sum to 7.

Expected committed result: 1,042 formulas; 493 YES; 549 NO; 0 failures.

## Checker B: `check_f04_arbitrary_delta_milp.py` — arbitrary-Delta MILP cross-check
Encode the journal Definition 3 + Definition 6 directly for each candidate nonempty Delta subseteq Lambda:
- atom species rows are their required distinct unit vectors;
- nonatom decomposition vectors are nonnegative integers with l1 >=2;
- every reaction conserves every atom coordinate.
- Definition 3 atom occurrence is already satisfied by each atom species' required unit row; no stronger molecular-occurrence condition is imposed.

Compare existence of any feasible Delta with direct Boolean one-in-three satisfiability. This checker intentionally does not use the twin-exclusion lemma as a preprocessing rule.

The MILP cross-check is a second implementation, but because it was agent-written it is not described as independent human verification.

## Proof obligations not delegated to computation
- legality of the reactions;
- arbitrary-Delta twin exclusion;
- polynomial-time construction;
- NP membership from the published paper;
- novelty and statement fidelity.


## Negative control
Run `check_f04_arbitrary_delta_milp.py --negative-control`. It changes the clause coefficient from 7 to 6; the resulting CRN encoding is intentionally no longer equivalent to one-in-three satisfiability. The checker must detect at least one mismatch, guarding against a verifier that accepts all constructions indiscriminately.
