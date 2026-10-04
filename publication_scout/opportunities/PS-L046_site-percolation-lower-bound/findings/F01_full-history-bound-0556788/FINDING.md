# F01 Full-history van den Berg–Ermakov comparison: p_c^site(Z^2) ≥ 0.556788 (computer-certified candidate)

Opportunity: PS-L046 · Date found: 2026-10-03 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Track(s): P

## Claim
For independent site percolation on the square lattice Z^2,

  **p_c^site(Z^2) ≥ 0.556788** (certified at p = 443212/10^6, i.e. 1 − p = 0.556788; safer margin 0.55678 at
  p = 44322/10^5, min slack 1.6·10^-5),

improving van den Berg–Ermakov (1996), whose method gives exactly 0.5560829 (F02). Status: a computer-assisted theorem candidate. The finite certificate is checked in exact rational arithmetic and
was independently reimplemented by the red team. The complete reduction is written in `PROOF_reduction.md` and
survived a 2026-10-04 hostile referee after two write-up defects were repaired. No human probabilist has reviewed it.
F03's 0.5567880904 is an observed ceiling of the abstract single-parent box model, not a proved ceiling for every
single-parent construction on the actual lattice.

Gain over the record: +0.000788 over the stated 0.556 and +0.000705 over the method's true value 0.5560829.
Numerically p_c ≈ 0.5927460 (search snippets quote 0.59274605079210(2) from the graph-polynomial method, attributed
to Jacobsen; UNVERIFIED_FROM_MEMORY), so the gap shrinks from 0.0367 to 0.0360.

## Argument (proof sketch)
1. *Unchanged from vdBE (S1, Lemma 2.4 and Sect. 3).* Let L ⊂ S* be the Menshikov–Pelikh two-layer lattice. If the
   growth process on S driven by the ε-variables can be coupled so that it contains the open cluster of 0 in site
   percolation on S at parameter 1−p, then θ_S(1−p) > 0 ⇒ θ_L(p) > 0, and Fisher's inequality gives
   p_c(S) ≥ 1−p. The coupling exists if, at every step, the conditional joint law of the selected vertex's children's
   ξ-values, given all earlier ξ-values, stochastically dominates the product measure π_{1−p} (Strassen).
2. *New observation.* Each vertex receives its ξ-value exactly once, through the edge to its parent, and ξ(child) =
   η(parent, child). So the full history is the set of values η(e) over the edges e of the exploration tree. The
   ε(v) are i.i.d. and each η(e) is a function of its two endpoint ε's, so the factor graph of the history is a
   tree. The posterior of ε(b2), for the selected vertex b2, is therefore the exact belief-propagation product of
   messages. b2's children have never been touched, so their η's are conditionally a mixture of product laws
   Σ_β P(ε(b2)=β | history) ν_β.
   vdBE instead condition on the exact value of ε(d), the grandparent's state, which gives an artificially extreme
   worst case (their Remark (iv) foresees that more information would help).
3. *Finite certificate.* We over-approximate the set of all reachable beliefs by boxes in ratio coordinates. The
   boxes cover: U = beliefs from a vertex's subtree; D = beliefs of a processed vertex excluding one child, for each
   pair of slot types (parent slot type, target slot type); DR = the root. Every combination of child options is
   allowed: absent, rejected (η = 0, fresh prior), or accepted with any reachable subtree belief. This is a superset
   of the realisable histories, which is conservative. A pure step maps the boxes into themselves, and they contain
   the base beliefs, so induction on the exploration tree puts every reachable belief inside them. The domination
   inequalities are linear in the parent's unnormalised belief, so checking them at every box corner (18 up-sets of
   {0,1}^3, both orientations) suffices. The root step (4 children, 166 up-sets) is checked separately.

## Evidence
* `work/A1_tree_bp_box.py` (model, float fixed point; output `work/A1_tree_bp_box.out`: float critical p
  0.4432119096).
* `work/A2_certify_box.py NUM DEN`: exact `fractions.Fraction` certificate (post-fixed-point containment, 10 box
  checks; 310 domination inequalities). Output `work/A2_certify_box.out`: CERTIFIED for 0.556700, 0.556780, 0.556785
  and 0.556788. NOT certified for 0.556800, as expected (negative control).
* `work/A3_tree_bp_polygon.py`: an independent formulation with exact convex hulls (polygons) in place of boxes. It
  converges to the same critical value 0.5567880904 by depth 12. So the boxes lose nothing here, and the value is
  the method's optimum. Output `work/A3_polygon_float.out`.

## Verification
* Exact rational arithmetic for every inequality of the certificate. The verifier prints its counts: 10
  containments and 310 domination inequalities, with slack 1.6e-7 at p = 0.443212 and 1.6e-5 at p = 0.44322.
* Independent brute-force check from the definitions, `verification/check_histories_bruteforce.py`. It runs the
  actual growth process on Z^2 (real geometry, a fixed vertex order, adversarially biased ε samplers) and computes
  posteriors by enumerating all ε's of the tested vertices, with no belief propagation. It checks that the parent's
  belief lies in the certified box and that the exact children law dominates π_{1−p} at p = 0.4433. Result: 5665 histories checked;
  5665/5665 beliefs inside the certified box; min domination slack 3.19e-3 (CHECK PASSED,
  `verification/check_histories_bruteforce.out`).
* The model conventions are validated by F02: the same ε-adjacency reproduces all 13 table entries of vdBE to 6
  digits. Negative control: deleting the diagonal edges of L makes the vdBE check fail (`work/neg_control_eta.out`,
  slack −0.0657).
* Caveat: all verification remains AI-mediated. The exact certificate has a separately written red-team implementation,
and the complete reduction has an independent hostile internal review, but a percolation expert should still review
the adaptive-history and coupling lemmas.

## Novelty
Searched on 2026-10-03; see `../../literature/SOURCES.md` and `../../deep_dive.md` §2. No rigorous lower bound
above 0.556 was found. The upper-bound work (Wierman 1995; Oberly–Wierman 2024/25) is upper bounds only. Riordan–
Walters 2007 and BBW give confidence intervals, not bounds. Georgakopoulos–Panagiotis 2021 gives Z^3 only, and
Virchenko–Cherkashin 2025 gives 0.34–0.38. A refreshed 2026-10-04 search found no collision; Oberly–Wierman's 2024 bounds article explicitly describes the
0.556 lower bound as unchanged since 1996 while improving the upper bound. A full MathSciNet/zbMATH/Google-Scholar
forward-citation audit remains a human bibliography gate; see `../../literature/NOVELTY_AUDIT_2026-10-04.md`.
Novelty class (§10): new result (a small improvement of a published bound, by extending the published method).

## Caveats and open questions
* The improvement is small (+0.0008). On its own it is a thin note. The value of the project depends on extending
  the scheme to multi-parent or adaptive exploration (Menshikov–Pelikh-style) or to other comparison lattices
  (F03 gives a Monte Carlo ceiling of about 0.576 for the L-route).
* Step 2 should be written as a lemma with full measure-theoretic detail (stopping-time and filtration formulation
  of the coupling).
* The vertex order and the "imaginary children" of vdBE are not needed here, because children are always fresh. A
  reviewer should confirm this.

## Provenance
Found by the agent session for PS-L046 on 2026-10-03 (Daily Discovery Program, automated run, no owner direction).
Reproduce with `cd work && python3 A2_certify_box.py 443212 1000000` (under 1 s). Disclosure status: private.

## Promotion
Promoted internally to ladder level 7 on 2026-10-04 after the full reduction survived hostile review with fixes,
the exact certificate remained independently reproduced, and the novelty audit found no collision. Not for external
circulation until human probabilist and bibliography review.
