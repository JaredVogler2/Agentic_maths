# F02 Osipova's sufficient condition (monotone adjoint vector y) fails for M = 3, although the conjecture holds there

Opportunity: PS-L022 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Osipova (2008) proves the Kim-Kim inequality by showing (Lemma 7) that it suffices that the vector
y = 1'(E - B^(alpha))^{-1} M is non-increasing, and (Lemma 8) that y is non-increasing when mu_{j+1}/mu_j <= 1 - rho.
1. (Proved, F03 Step 5) For M = 3 with mu_1 = mu_2 > mu_3, g_1 > g_2 and rho_3 > 0, y_1 < y_2 always:
   y_1 - y_2 = -beta_1 Delta_2/det with beta_1 = rho_3 (p_13 - p_23) > 0. So the monotone-y route cannot prove the
   conjecture beyond restrictions of Osipova's type; any general proof must use the K-weights.
2. (Exact instances, `work/A2_search/osipova_counter_instances.py`, output `.out`) three rational instances with
   y_1 < y_2 and both Kim-Kim derivatives strictly positive, e.g. in Osipova's own setting of equal arrival rates:
   lambda = (1/5, 1/5, 1/5), mu = (1, 1, 1/2), g = (1, 1/2, 1/4), rho = 4/5: y_1 - y_2 = -6/149,
   dE[N]/dx_1 = 0.0901..., dE[N]/dx_2 = 0.2639...; and a strict-rates instance lambda = (1/10, 3/10, 1/10),
   mu = (1, 99/100, 1/2), g = (1, 1/2, 1/2): y_1 - y_2 = -29003/2214200, derivatives 0.0164..., 0.0963....
3. (Float, F05) y is non-monotone in about 1.8% (M = 3), 3% (M = 4) and 3.8% (M = 5) of random ordered samples, never
   with a negative Kim-Kim derivative.

## Evidence
Exact rationals (Fraction) from the FMI system and its adjoint; y is the same vector as Osipova's y (her lambda_i = 1
normalisation corresponds to y_k = mu_k w_k/lambda_k with A^T w = lambda).

## Verification
Exact arithmetic; the derivative values are recomputed from the adjoint formula (validated against exact finite
differences, F01 V5/V7). The identity in item 1 is part of the exact step check `verification/check_m3_proof_steps.py`.

## Novelty
A statement about the limits of a published proof technique; not found in S2/S3. Novelty class: new result (minor,
technical), provisional.

## Caveats and open questions
Osipova's Remark 2 (set equal weights for classes with close means) is a way around the restriction for designing
weights; it does not prove the conjecture.

## Provenance
PS-L022 agent run 2026-10-03. Reproduce: `python3 work/A2_search/osipova_counter_instances.py`.

## Promotion
Not promoted (a remark inside the M = 3 note).
