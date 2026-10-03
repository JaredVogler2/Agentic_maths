# F06 Exact reduction of the zero-injection K4 case to a conic ∩ cubic (explicit sextic + Heron admissibility test)

Opportunity: PS-L071 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
At P = 0 (generic signed couplings with 20 simple complex solutions and A, B, C pairwise distinct), write
p_ik = sin(theta_k - theta_i). The 12 non-trivial equilibria, modulo rotation and theta -> -theta, correspond to the 6
intersection points, in the plane of circulations f_ik = b_ik p_ik on K4, of the Klein-quadric conic
ab(A-B) + ac(A-C) + bc(B-C) = 0 (A = 1/(b12 b34), B = 1/(b13 b24), C = 1/(b14 b23); it passes through the 4
triangle-cycle points, hence has a rational parametrisation m) with the unit cubic p12p13p23 - p12p14p24 + p13p14p34 -
p23p24p34. Restricting gives a sextic R6(m) with coefficients explicit in b. A real root gives a real pair of
equilibria iff the Heron form H(p12, p13, p23) > 0 (H < 0: a hyperbolic pair, not on the torus). Hence
#real = 8 + 2 N_c, and 20 real at P = 0 iff R6 has 6 real roots all with H > 0.

## Evidence
`../../work/A2_p0_exact/` (derive.py/.out, identities.py/.out: 12 symbolic identities incl. det S = H/(4 p12^2 p13^2
p23^2); reduce.py; crosscheck.out: 22/22 exact agreement with verification/exact_count.py incl. MNMH Table I = 16 and
F02 = 18 (F02: 6 real roots, 5 admissible, 1 hyperbolic)).

## Verification
Red team `../../red_team/REDTEAM_2026-10-03b_A2.md`: re-derived the reduction; 8/8 instances agree across four methods
(reduce.py, msolve on the full system, msolve on the plane chart without the m-parametrisation, exact_count.py).
Fixes required: the conic degenerates when A, B, C are not pairwise distinct (reduce.py must refuse to count there;
one test gave 8 vs 10); cap statements must say "isolated" (uniform coupling has a positive-dimensional real set).
Correlated (agent-only) evidence.

## Novelty
MNMH 2016 (arXiv:1603.05908) reduce P = 0 to a sextic but report that they could not compute it symbolically; this
reduction is explicit. Not searched separately beyond the PS-L071 audit. Novelty class: new proof technique /
new result (minor), pending audit.

## Caveats and open questions
Conjecture C (A2) — N_c − N_h ≤ 4 — would give a P = 0 cap of 18; observed in ~10^7 samples + 3×10^6 hill-climb
evaluations (red team), not proved. Its class-0/4 refinement is false (F07).

## Provenance
Research agent A2 + red team, workflow `wf_93f5e8bd-c26`, 2026-10-03, branch `claude/jolly-faraday-4236np`.
Disclosure status: private.

## Promotion
Not promoted (supporting result for the PS-L071 note; a P = 0 cap proof would be its own section).
