# F01 — Singleton-collapse theorem for subset atomicity

## Theorem
Let C=(Lambda,R) be subset atomic with respect to atom set Delta and composition matrix D. Then for every nonempty Delta' subseteq Delta, C is subset atomic with respect to Delta'. In particular, C is subset atomic iff it is subset atomic with respect to a singleton atom set {A} for some species A in Lambda.

## Proof
Fix nonempty Delta' subseteq Delta and choose A0 in Delta'. Define a linear map T from old atom-count vectors on Delta to new atom-count vectors on Delta' as follows:
- each retained atom A in Delta' maps to one copy of itself;
- each omitted atom B in Delta\Delta' maps to two copies of A0.

For every species S define d'_S=T(d_S), and let D'=DT in matrix notation (with the orientation adjusted conventionally).

1. Conservation. Every reaction preserves every old atom count, i.e. stoichiometric matrix M satisfies M D=0. Therefore M D'=M D T=0.

2. Retained atom rows. If A in Delta', then because D is a subset-atomic witness d_A is the unit vector e_A on Delta. T(e_A)=e_A on Delta'. Thus each retained atom has exactly its required unit composition.

3. Omitted atoms become molecules. If B in Delta\Delta', then d_B=e_B originally, hence d'_B=2e_A0. Its new molecular size is exactly 2.

4. Old molecules remain molecules. For S in Lambda\Delta, ||d_S||_1>=2. T replaces each omitted-atom occurrence by two retained-atom occurrences and leaves retained occurrences unchanged, so ||d'_S||_1>=||d_S||_1>=2.

5. Every retained atom occurs in a molecule. For each A in Delta', the original subset-atomic witness requires A to occur in d_S for some S in Lambda\Delta. That S remains a molecule under Delta', and its A-coordinate is not decreased by T. Hence the usage condition persists.

All subset-atomic axioms therefore hold for Delta'. Taking any A in Delta gives the singleton corollary. The reverse implication is tautological.

## Corollary — exact singleton characterization
Let M be the stoichiometric matrix. C is subset atomic iff there exists A in Lambda and an integer vector d indexed by Lambda such that:
- M d=0;
- d_A=1;
- d_S>=2 for every S != A.

For singleton Delta={A}, the condition that A occurs in a molecular composition is automatic because every S != A has d_S>=2 (provided Lambda has a nonatom, as required by the definition).

## Significance
Doty–Zhu (Natural Computing 2018) prove Subset-Atomic is in NP, prove the fixed-atom-set version strongly NP-complete, and leave unrestricted Subset-Atomic NP-completeness as Conjecture 5.9. Their discussion emphasizes multiple possible atom sets. The theorem above collapses all valid atom sets to singleton witnesses and replaces exponential atom-subset selection by |Lambda| affine integer-kernel feasibility checks.

This does NOT yet settle NP-hardness or polynomial-time membership beyond the known NP upper bound.
