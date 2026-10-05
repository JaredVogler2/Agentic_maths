# PS-L046 pre-submission review packet

**Claim under review:** a computer-assisted extension of the van den Berg–Ermakov growth-process comparison certifies
[
p_c^{site}(\mathbb Z^2) \ge 0.556788.
]

Status: proposed result pending independent probabilist review and specialist bibliography; not peer reviewed and no public priority claim is made.

## What the reviewer should attack

1. Does the tested-edge history used in the adaptive exploration really form the tree structure required by the exact belief-propagation calculation?
2. Is the induction showing that every reachable cavity belief remains in the finite rational box family complete for arbitrary exploration depth?
3. Does the finite stochastic-domination certificate check every required increasing event, including the root case?
4. Is the blockwise coupling argument sufficient to produce an i.i.d. Bernoulli field without accidentally conditioning sibling variables on the latent exploration state?
5. Is the lift from the auxiliary growth process to the matching lattice and then to the square-lattice threshold exactly the same valid architecture as in the cited classical argument?
6. Does the endpoint (0.556788) follow with the claimed non-strict inequality from the exact certificate?
7. Has any post-1996 source already supplied a rigorous lower bound above 0.556 or the same full-history mechanism?

## Recommended reading order

1. `manuscript/NOTE_draft.md`
2. `findings/F01_full-history-bound-0556788/PROOF_reduction.md`
3. `verification/FIDELITY.md`
4. `verification/check_boxes_exact.py`
5. `red_team/HOSTILE_REFEREE_REDUCTION_2026-10-04.md`
6. `literature/NOVELTY_AUDIT_2026-10-04.md`

## Evidence already present

- independent exact reimplementation of the finite certificate;
- 218 exact containment checks and 599 exact stochastic-domination inequalities;
- negative controls and endpoint failure at the next tested decimal;
- hostile line-by-line review of the full reduction, with identified writing defects repaired;
- bounded current novelty search finding no later lower-bound improvement.

These are still correlated AI-assisted checks. A probabilist should independently assess the coupling/reduction rather than only rerun the certificate.

## Scope discipline

The paper should claim only the rigorous lower-bound improvement. It should not claim a new exact value of the threshold, a universally optimal comparison method, or novelty for belief propagation itself. The optional A6 multi-parent extension should not delay review of the finite theorem.
