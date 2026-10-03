# PS-L075 lead record

Scout record (raw_leads.json, scout_id TCPE-05, tier C, scout promise 4): "Connelly's conjecture for ternary triangulated
disc packings: decide the 72 open radius triplets (of 149 applicable cases) by finding denser non-triangulated packings
or by interval-arithmetic density-redistribution proofs."  The scout's facts were re-checked here against S1-S4 (see
literature/SOURCES.md): 164 cases, 15 unsaturated, 16 ternary-proven, 16 binary-proven (1-15, 19), 45 counterexamples,
72 open (Pchelina thesis Sec. 5.1).  Correction to the scout: the 164 pairs are from Fernique-Hashemi-Sizova 2021
(arXiv:1808.10677), not arXiv:2107.14079 (that is Fernique's binary bounds paper).

## Comparative advantage (§5)
Counterexamples are periodic packings with algebraic radii: they can be certified in exact rational arithmetic in
seconds, and the search over deformations of known dense packings is mechanical and wide rather than deep.  The
authors' own counterexample search (code in their repository) covered only part of the deformation families; a
systematic re-run with the full set of binary flows of Fernique 2022 is exactly the kind of tedious, checkable sweep
an agent does well.  The positive direction (proving optimality for the open cases) needs a less local density
redistribution (thesis Sec. 5.1) and is much harder.
