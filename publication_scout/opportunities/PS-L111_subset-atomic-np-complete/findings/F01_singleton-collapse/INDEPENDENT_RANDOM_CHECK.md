# Independent randomized algebra check for F01

Date: 2026-10-04
Seed: 20261004
Trials: 1000 random valid subset-atomic decomposition matrices.

For each trial:
1. choose 1..4 atoms and 1..6 molecular species;
2. set atom rows to the identity and random molecular rows to nonnegative integer vectors of l1 norm >=2;
3. generate 0..4 reaction stoichiometry vectors from the exact rational nullspace of D^T, clearing denominators, so every generated reaction conserves every original atom;
4. for every nonempty subset Delta' of the original atom set, apply F01's map: retained atoms -> themselves; every omitted atom -> two copies of the first retained atom;
5. recheck exactly: reaction conservation, retained identity rows, and l1>=2 for every new nonatom.

Result: 1000/1000 trials passed for every nonempty atom subset; 0 failures.

This is not a proof and is not used as one. It is an implementation-independent falsification check of the written proof's transformation and caught no edge case.
