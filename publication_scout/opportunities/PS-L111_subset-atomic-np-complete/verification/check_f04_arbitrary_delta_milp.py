#!/usr/bin/env python3
"""Definition-level arbitrary-Delta falsifier for PS-L111 / F04.

This checker deliberately does NOT assume the twin-exclusion lemma or Delta={A}.
For every nonempty candidate atom set Delta it enforces the Natural Computing
journal Definition 3 + Definition 6 directly:
  * every atom species has its own unit decomposition;
  * every nonatom has integer l1 decomposition size >= 2;
  * every reaction conserves every atom coordinate.

Definition 3's condition that each atom occur in the decomposition of some
species is automatically satisfied by the atom species' own unit decomposition.

Default: all 16 monotone 3-clause families on n=4 variables.
Mutation: --negative-control changes clause coefficient 7 to 6 and must be
detected as non-equivalent to one-in-three satisfiability.
"""
from itertools import combinations
import argparse
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix

def one_in_three_sat(n, clauses):
    for bits in range(1 << n):
        if all(sum((bits >> i) & 1 for i in clause) == 1 for clause in clauses):
            return True
    return False

def subset_atomic(n, clauses, clause_constant=7):
    # species order: A, X0, X0', X1, X1', ...
    N = 1 + 2*n
    reactions = []
    for i in range(n):
        react = np.zeros(N, dtype=int)
        prod = np.zeros(N, dtype=int)
        react[1 + 2*i] = 1
        prod[2 + 2*i] = 1
        reactions.append((react, prod))
    for clause in clauses:
        react = np.zeros(N, dtype=int)
        prod = np.zeros(N, dtype=int)
        react[0] = clause_constant
        for i in clause:
            prod[1 + 2*i] += 1
        reactions.append((react, prod))

    for mask in range(1, 1 << N):
        delta = [a for a in range(N) if (mask >> a) & 1]
        delta_set = set(delta)
        k = len(delta)
        nv = N*k
        rows, lows, highs = [], [], []

        def ix(species, atom_index):
            return species*k + atom_index

        # Atom species are distinct unit vectors.
        for species in delta:
            for atom_index, atom_species in enumerate(delta):
                row = np.zeros(nv)
                row[ix(species, atom_index)] = 1
                value = 1 if species == atom_species else 0
                rows.append(row); lows.append(value); highs.append(value)

        # Every nonatom is a molecule of total integer size at least 2.
        for species in range(N):
            if species not in delta_set:
                row = np.zeros(nv)
                for atom_index in range(k):
                    row[ix(species, atom_index)] = 1
                rows.append(row); lows.append(2); highs.append(np.inf)

        # Componentwise atom conservation in every reaction.
        for react, prod in reactions:
            net = prod - react
            for atom_index in range(k):
                row = np.zeros(nv)
                for species in range(N):
                    if net[species]:
                        row[ix(species, atom_index)] = net[species]
                rows.append(row); lows.append(0); highs.append(0)

        A = csr_matrix(np.vstack(rows))
        result = milp(
            np.zeros(nv),
            integrality=np.ones(nv),
            bounds=Bounds(np.zeros(nv), np.full(nv, np.inf)),
            constraints=LinearConstraint(A, np.array(lows), np.array(highs)),
            options={"time_limit": 2.0},
        )
        if result.success:
            return True
    return False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--negative-control", action="store_true")
    args = ap.parse_args()

    n = 4
    triples = list(combinations(range(n), 3))
    coefficient = 6 if args.negative_control else 7
    mismatches = 0
    yes = no = 0

    for mask in range(1 << len(triples)):
        clauses = [triples[j] for j in range(len(triples)) if (mask >> j) & 1]
        truth = one_in_three_sat(n, clauses)
        crn = subset_atomic(n, clauses, coefficient)
        yes += int(truth)
        no += int(not truth)
        mismatches += int(truth != crn)

    if args.negative_control:
        assert mismatches > 0, "negative control unexpectedly passed"
        print({"tested": 16, "mismatches": mismatches, "negative_control": "DETECTED"})
    else:
        assert mismatches == 0
        print({"tested": 16, "yes": yes, "no": no, "mismatches": 0, "arbitrary_delta": "PASS"})

if __name__ == "__main__":
    main()
