# F01 hostile self-review

Checks performed against Definition 5.1 / constraints (5.1) of Doty–Zhu.

Potential failure modes:
1. Conservation under atom merging: survives because new columns are nonnegative integer linear combinations of old conserved columns.
2. Omitted atom species must become valid molecules: factor 2 is essential; mapping B->A0 would give forbidden molecular size 1. Factor 2 gives exactly size 2.
3. Existing molecules could shrink below 2: impossible; the map preserves retained counts and doubles omitted counts.
4. Retained atom usage condition could disappear: impossible because each retained atom already occurred in an old molecule, and old molecules remain molecules.
5. Isomerism restriction: subset atomicity as used by Doty–Zhu does not prohibit molecular species sharing a composition; the construction may create such sharing but this is permitted.
6. Empty/proper atom-set issue: Delta' is explicitly nonempty; the original definition requires molecular species, and omitted atoms themselves become molecules if Delta' is proper. For Delta'=Delta, original witness applies.

Verdict: SURVIVES internal adversarial proof audit. Independent expert/literature review still required before novelty claim is publication-grade.
