# PS-L111 — Complexity of Subset-Atomic CRNs

**Field:** theoretical chemical reaction networks / complexity
**Track:** P
**Status:** active
**Level:** 1
**Label:** OPENNESS_RECONFIRMED

Doty–Zhu prove Subset-Atomic is in NP and Subset-Fixed-Atomic is strongly NP-complete, then state Conjecture 5.9: unrestricted Subset-Atomic is NP-complete. A fresh literature search on 2026-10-04 found the original 2017/2018 paper and no later resolution.

## Why this is agent-suitable
This is a finite combinatorial decision problem. Verification is exact integer linear algebra. The published fixed-atom reduction from Monotone-1-in-3-SAT is explicit and small; the missing step is to force or recover the atom set without giving it as input.

## New structural formulation
For stoichiometric matrix A, a subset-atomic witness is a nonempty Delta subset of species plus a nonnegative integer matrix D such that A D=0, atom rows form the identity on Delta, every nonatom row has l1 norm >=2, and every atom occurs in at least one nonatom composition. Thus the conjecture is a discrete basis-selection problem inside the nonnegative integer kernel of A.

## First falsifiable attack
Start from the published Monotone-1-in-3 reduction with intended atoms {T,F,P,Q}. Search automatically for small forcing gadgets G_A that have the following property under subset atomicity: designated species A must be atomic in every valid witness, while preserving satisfiability when A is intended atomic. Enumerate CRNs with <=4 auxiliary species and <=5 bounded-coefficient reactions, encode subset atomicity as MILP for every possible atom subset, and retain only gadgets with a machine-checkable exhaustive certificate.

If such a forcing gadget exists, attach four copies to the published reduction; then prove that the resulting unrestricted network is subset atomic iff the SAT instance is satisfiable, yielding NP-hardness and hence NP-completeness.

Kill criterion: exhaustive bounded gadget search plus structural analysis shows this forcing strategy impossible; then switch to direct reduction.
