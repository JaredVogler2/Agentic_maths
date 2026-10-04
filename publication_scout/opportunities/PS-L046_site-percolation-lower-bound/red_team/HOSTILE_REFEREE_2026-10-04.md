# PS-L046 hostile referee — reduction proof

Date: 2026-10-04 · Target: F01 `PROOF_reduction.md` · stance: assume the claimed lower bound is false and locate the first invalid implication.

**Verdict: SURVIVES_WITH_FIXES, but do not promote past level 6 without an independent execution of the exact certificate and a clean publication gate.** I found no theorem-breaking gap in the reduction as written. The remaining risks are bibliographic and correlated implementation risk.

## Dependency map

The claimed implication is:

1. exact finite conditions C1–C6 at p=0.443212;
2. invariant-box induction controls every reachable cavity posterior;
3. therefore every offspring law stochastically dominates Bernoulli(q), q=0.556788;
4. adaptive Strassen coupling produces an i.i.d. Bernoulli(q) field omega dominated by accepted exploration sites;
5. an infinite omega cluster forces an infinite eta cluster;
6. eta percolation in L implies p-percolation in the matching lattice S*;
7. Fisher duality then gives p_c(Z2) >= q.

I attacked each arrow separately.

## Objection ledger

| id | attack | verdict / required treatment |
|---|---|---|
| R1 | Is L really embedded in S*? | SURVIVES. The displayed phi separates parity layers and maps all five edge types to distance 1 or sqrt(2). |
| R2 | Does eta-path connectivity imply one connected L path, rather than unrelated open copies at intermediate sites? | SURVIVES. The two copies of an intermediate site are joined by the vertical L edge when both are open. |
| R3 | Does the adaptive exploration history condition on unexamined epsilon variables indirectly through selection decisions? | SURVIVES. Selection and child sets are functions of the recorded history; the extra randomization V is independent. Given the history, every tested eta factor has both endpoints already examined, leaving unexamined epsilon variables product-pi. This is the key adaptivity point and should remain explicit. |
| R4 | Is the tested-edge graph always a tree? | SURVIVES. Every newly examined non-root vertex is assigned exactly one parent at first examination; no later tested edge is added to an already examined neighbor. |
| R5 | Is belief propagation exact? | SURVIVES conditional on R4. The posterior factor graph on examined epsilon variables is a tree, so sum-product gives the exact cavity marginal. |
| R6 | Could previously examined non-child neighbors alter the selected vertex's posterior despite having no tested edge to it? | SURVIVES. Their existence/identity is history-measurable but imposes no epsilon factor incident to the selected vertex beyond the tested tree. |
| R7 | Fewer-than-three children: does domination survive deletion of coordinates? | SURVIVES. Increasing cylinders prove stochastic domination passes to marginals. |
| R8 | Does the stepwise Strassen coupling really make omega globally i.i.d., rather than merely conditionally correct in batches? | SURVIVES. The proof should emphasize that each new batch has product Bernoulli(q) law conditional on the complete past; induction on assigned coordinates gives all finite-dimensional product marginals. The martingale presentation is valid but more elaborate than necessary. |
| R9 | Is fairness of the processing order needed to turn an infinite omega cluster into an infinite accepted set? | SURVIVES. The die-out dichotomy is sufficient: if exploration terminates, every neighbor of every accepted site has been examined, so a finite accepted set cannot contain an infinite omega-open component under omega<=xi. |
| R10 | Root mismatch: xi(0) has probability 1-q^2, not q. | SURVIVES if C6a holds. The explicit root thinning produces Bernoulli(q) and preserves omega<=xi. |
| R11 | Does L percolation imply S* percolation at the same p under the correct probability law? | SURVIVES. The embedding is spanning/bijective on vertices and epsilon is exactly iid Bernoulli(p) on the two L layers, hence on S* after phi. |
| R12 | Is Fisher used in the correct direction? | SURVIVES. If q>p_c(S), the coupling yields p_c(S*)<=p=1-q, contradicting p_c(S)+p_c(S*)>=1. |
| R13 | Do C2–C4 actually cover every possible message configuration, including absent/rejected/accepted non-parent slots? | SURVIVES at proof level. The three-way option split is exhaustive for a processed vertex in the tested tree. |
| R14 | Is the cavity induction circular? | SURVIVES. U is proved bottom-up on the finite tested subtree; D/DR is proved by depth from the root and consumes already-established U bounds for side branches. |
| R15 | Are corner checks sufficient for message-box extrema? | SURVIVES. Each ratio is linear-fractional with coordinatewise derivative sign independent of that coordinate, so extrema occur at box corners. |
| R16 | Are corner checks sufficient for stochastic-domination inequalities in C5? | SURVIVES. After multiplication by the positive normalizer, each inequality is affine in the cavity ratio coordinates; positivity on every corner implies positivity throughout the box. |
| R17 | Is checking only nontrivial increasing events enough? | SURVIVES. On a finite Boolean cube, stochastic domination is equivalent to inequalities for all increasing events; empty/full events are equalities and can be omitted. |
| R18 | Thin numerical slack could be floating-point artefact. | NOT A PROOF GAP if the advertised checker truly uses exact rationals. This is the most important publication-gate execution check. |
| R19 | The phrase “first improvement since 1996” may be a priority overclaim. | OPEN bibliographic gate. Forward citations / specialist databases still need checking. This affects novelty, not validity. |
| R20 | Original Strassen/Fisher citations were not independently re-read. | FIX/packaging. The finite Strassen case can be proved directly or cited through vdBE; Fisher should be verified against the primary/source-quality literature before submission. |

## Required fixes / packaging constraints

1. Keep the theorem statement as a **computer-assisted lower bound**, not a numerical experiment.
2. Preserve the distinction between theorem validity and novelty: R19 can downgrade publication novelty without invalidating the bound.
3. In the manuscript, replace “martingale proves independence” shorthand with the simpler conditional-product induction or explicitly state both.
4. Publication verification must execute the exact-rational checker from a clean environment and require the p=0.556788 certificate to pass while a nearby negative control fails.
5. Do not call the bound a record until the forward-citation/specialist bibliography gate is closed.

## Referee conclusion

The mathematical reduction from C1–C6 to p_c^site(Z2) >= 0.556788 survives this hostile pass. The most failure-sensitive points—adaptive conditioning (R3), global iid coupling (R8), cavity induction (R14), and corner reduction (R15–R16)—have coherent proofs. I would promote the **proof** from level 5 to level 6, with the explicit caveat that this remains AI-only review. Level 7 should require a clean exact-certificate execution/CI wrapper plus manuscript packaging; level 8 should require specialist bibliography and human probabilist review.
