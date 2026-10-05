# F03 independent reproduction — definition-level MILP

A second checker was implemented from the journal definition rather than from the reduced equation x_i+x_j+x_k=1.

For every candidate nonempty atom set Delta it constructs an integer feasibility model enforcing:
1. unit decomposition of every atom species;
2. l1 molecular size >=2;
3. each atom used in at least one molecular composition;
4. reaction-by-reaction conservation of every atom.

Executed checks:
- every 4-variable nonempty formula over distinct 3-variable clauses: 15 formulas, 14 YES / 1 NO, zero mismatches;
- 40 deterministic random 5-variable formulas: 22 YES / 18 NO, zero mismatches;
- total candidate atom sets explicitly tested across these cases: 37,393;
- zero reduction mismatches.

The unsatisfiable cases force the solver to reject every candidate atom set, directly testing the alternative-Delta escape that made the source paper's fixed-atom reduction insufficient.

A negative-control mode changes the clause coefficient 7 to 6. This deliberately breaks the reduction and must produce a mismatch; CI should run both the positive audit and this mutation.
