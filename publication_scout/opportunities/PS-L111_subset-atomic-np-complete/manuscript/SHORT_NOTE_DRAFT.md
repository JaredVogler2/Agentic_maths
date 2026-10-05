> **SUPERSEDED HISTORICAL DRAFT.** This singleton-collapse short note predates the canonical direct F04 hardness proof. It is retained for provenance only. Use `manuscript/MANUSCRIPT.md` for the current publication unit.\n\n# Singleton witnesses for subset-atomic chemical reaction networks

## Abstract
Subset atomicity requires the indivisible units of a chemical reaction network to themselves be species. Doty and Zhu showed that deciding subset atomicity belongs to NP and that the variant with a prescribed atom set is strongly NP-complete, leaving the complexity of the unrestricted problem open. We prove a structural reduction: every subset-atomic network admits a witness with exactly one atomic species. More strongly, if a network is subset atomic with respect to Delta, then it remains subset atomic with respect to every nonempty subset of Delta. Consequently unrestricted subset atomicity is equivalent to checking, for each candidate species A, whether the stoichiometric kernel contains a nonnegative integer conservation vector d with d_A=1 and d_S>=2 for all S != A. This removes the apparent combinatorial search over atom subsets and isolates the remaining complexity in an affine integer-kernel feasibility problem.

## Main theorem
[Insert F01 theorem and proof verbatim after bibliography audit.]

## Consequences
1. Atom-set cardinality is not an invariant of subset atomicity: every positive cardinality witness collapses to cardinality one.
2. The unrestricted decision problem can be written as a disjunction of |Lambda| integer feasibility systems, one per candidate atom.
3. Any NP-hardness proof for unrestricted Subset-Atomic may without loss of generality target singleton-atom witnesses.
4. The result explains why simply adapting the fixed-Delta hardness reduction is delicate: forgetting Delta permits atom types to be merged.

## Remaining work before submission
- full forward-citation search of Doty–Zhu 2018;
- independent proof review;
- verify exact definition/version correspondence between conference, arXiv, and journal versions;
- decide whether the singleton characterization itself is sufficient for a short note or should be combined with a full complexity classification.
