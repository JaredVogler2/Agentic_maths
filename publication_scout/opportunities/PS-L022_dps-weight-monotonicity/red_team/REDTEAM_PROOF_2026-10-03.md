# Red team of PROOF.md Steps 1-6 (F03, M = 3) and the shared reduction behind F04 (M = 4)

Date: 2026-10-03. Red-team session (Claude, workflow subagent). Target: `findings/F03_m3-proof-draft/PROOF.md`
(full text read), `findings/F01..F06/FINDING.md`, `work/A0_reformulation.md`, `deep_dive.md`,
`work/A4_symbolic/positivity_{flint,ring}.py` and committed logs (all full text).
Stance: assume the proof is wrong; try to break each step by hand and by exact computation.

**Correlation caveat.** This session is the same model family (Claude) as the agent that wrote PROOF.md and the
earlier re-check. Agreement here is correlated evidence, not an independent human review. The checker below was
written from the definitions in PROOF.md / Osipova eq. (1) and imports no project code (the certificate check in
§3 deliberately exec's the committed certificate's setup code, because the object under test is that code).

**Verdict: SURVIVES.** No mathematical gap found in Steps 1-6 or in the F04 reduction. Two cosmetic wording
issues (§4). Level recommendation 3 -> 4 (for F03; F04 likewise, its reduction is the one checked here).

## 1. Hand audit, step by step

| step | what was attacked | result |
|---|---|---|
| 1 FMI theta-form | C_kj = lambda_j g_j/(theta_j+theta_k) = rho_j p_jk; the j = k term (C_kk = rho_k/2) included consistently; Z-matrix + positive T with AT > 0 => non-singular M-matrix | correct. Relies on FMI 1980 for "the true mean sojourn times solve (1)" (external input, validated by CTMC: §2) |
| 2 theta-box | {theta non-increasing} = {x_m <= log(mu_m/mu_{m+1})} is a product of half-lines, so every one-coordinate-at-a-time chain point between alpha <= beta stays inside; alpha, beta non-increasing g => in theta-box because mu is non-increasing; derivative needed on the closed box | correct. Direction: (4) is x^alpha <= x^beta and the claim is E[N] non-decreasing in each x_m, consistent |
| 3 adjoint formula and sign conventions | re-derived d(lambda.T) = -w.(dA)T; pair term (T_i+T_j) g_i g_j (w_i lambda_j mu_i - w_j lambda_i mu_j)/(theta_i+theta_j)^2; q_ij q_ji = lambda_i lambda_j g_i g_j/(theta_i+theta_j)^2; y-system (3) | correct, sign included (also exact-equal to a derivative computed without the formula, §2) |
| 4 Lemma 5 | re-derived the subtracted equation; every p_jk - p_jl <= 0 including j = k (1/2 - theta_k/(theta_k+theta_l)) and j = l; needs BOTH mu and theta ordered | correct; negative control: with theta unordered T-order fails in 148/200 random instances, so the hypothesis is genuinely used |
| 5 difference system | eq1-eq2 and eq2-eq3 re-derived by hand: alpha_1 = a+q12+q21+q13, beta_1 = q13-q23, alpha_2 = a+q23+q31+q32, beta_2 = q21-q31; Cramer; alpha_2+beta_2, alpha_1-beta_1 | correct |
| 6 signs | det*dE/dx_1 decomposition, S >= K13 q12 - K12 beta_1, factorisation, Lemma 5 use (T_3 >= T_2), polynomial identity theta1^2 theta3 + 2 theta1 theta2^2 + theta2^2 theta3 (expanded by hand) | correct |
| F04 reduction | mu = mu_M 1 + sum Delta_l 1_[1..l]; T = T_1 1 + sum (T_{k+1}-T_k) 1_[k+1..M]; differenced system B_d D = e_l (L kills constants, so RHS of row j is [j = l]); B_d non-singular (if B_d D = 0 then (aI+L)y is a constant vector, so y = const, D = 0); flint row scaling: adj(DB)[:,l] = adj(B)[:,l] det(D)/s_l, hence P = C^w * Lm * det(DB)/s_l; nonneg-coefficient non-zero det => det > 0 | correct; identity P = C^w Lm det(DB)/s_l confirmed at random points against C^w computed from the definitions (§3) |

## 2. Exact numerical red team (own implementation)

`red_team/redteam_proof_checks.py` (Fraction arithmetic; derivative by forward-mode dual numbers over Fraction
through Gaussian elimination of the FMI system as printed in Osipova eq. (1) - no use of the adjoint formula).
Instance families (rotated): generic; all mu equal; two adjacent mu equal; mu within 1e-6; rho = 1 - 1e-4, 1e-6,
1e-9; rho = 1e-3, 1e-6; weight ratios in {1, 1e-9, 1e-4, 1 - 1e-6}; a load share 1e-6; 40% of instances have theta
ordered but g NOT ordered (the strengthening). Two runs: n = 150 per M, seed 20261003 (`redteam_proof_checks.out`)
and n = 1500 per M, seed 777 (`redteam_proof_checks_n1500_seed777.out`). Run 2 counts (M = 2, 3, 4 pooled):

| check | objects | failures |
|---|---|---|
| FMI vs own truncated CTMC (float; M = 2, 3, edge mass <= 7e-14; worst rel. err 1.3e-12) | 4 | 0 |
| theta-form (1) == printed FMI system | 13,500 equations | 0 |
| equal mu => E[N] = rho/(1-rho) for every g | 645 instances | 0 |
| y from A^T w = lambda == y from (3) | 4,500 | 0 |
| adjoint formula (2) == dual-number derivative (exact equality) | 9,000 cuts | 0 |
| finite-difference sign/direction cross-check | 900 | 0 |
| derivative >= 0 on theta-box | 9,000 | 0 |
| global: E[N](alpha) <= E[N](beta) for random alpha <= beta in theta-box | 4,500 pairs | 0 |
| chain points stay in theta-box | 13,500 | 0 |
| Lemma 5 (T non-decreasing) | 4,500 | 0 |
| reversibility pi_j q_jk = pi_k q_kj | 4,500 | 0 |
| Step 5 (each identity/inequality separately) and Step 6 (decomposition, S >= lower bound, factorisation, p-inequality, polynomial identity, S >= 0, both cuts >= 0), M = 3 | 1,500 instances x 20 checks | 0 |
| F04 decomposition sum_l Delta_l C_{m,l} == derivative | M = 3: 3,000; M = 4: 4,500 | 0 |
| F04 T-parts C^w_{m,l} >= 0 (Conjecture R) | M = 3: 18,000; M = 4: 54,000 | 0 |

Non-vacuity: y non-monotone (outside Osipova's route) in 178 (M = 3) and 251 (M = 4) instances. Negative controls
(200 M = 3 instances): mu increasing gives a negative derivative in 200/200; theta unordered breaks beta_1 >= 0 in
197/200 and T ordering in 148/200. Exact numbers for the full count table: see the `.out` files.

## 3. Certificate re-runs (task part 2) and certificate-vs-definition check

Installed: sympy 1.14.0, python-flint 0.9.0, mpmath 1.3.0. Re-ran unchanged committed scripts; logs in
`red_team/reruns_2026-10-03/`. After stripping timings, every line (polynomial names, term counts, negative counts)
is identical to the committed logs:

| run | polynomials | negative coefficients | identical to committed log |
|---|---|---|---|
| positivity_flint.py 3 | 13 | 0 | yes |
| positivity_flint.py 4 | 37 | 0 | yes |
| positivity_ring.py 3 | 13 | 0 | yes |
| positivity_ring.py 4 (65.8 s) | 37 | 0 | yes |

`red_team/cert_vs_definitions.py` (output `cert_vs_definitions.out`): the flint polynomials P, evaluated at random
positive integer points (a, rho in 1..9, u in 0..5), equal C^w_{m,l} * Lm * det(D B_d)/s_l with C^w computed from
the definitions by exact Gaussian elimination on aI + L: M = 3: 72 (polynomial, point) pairs over 12 polynomials;
M = 4: 108 pairs over 36 polynomials; 0 mismatches; det(D B_d) > 0 at every point. (Random-point evaluation, not a
symbolic identity proof; the identity itself is derived in §1.)

## 4. Issues found (none load-bearing)

1. PROOF.md Step 3 Remark calls L "the generator"; with (Ly)_j = sum_k q_jk (y_j - y_k), L is MINUS the generator.
   The stated y_j = E_j[mu(X_tau)]/a is right for the chain with rates q_jk, so only the word is off.
2. PROOF.md Step 1 takes "T solves (1) and T > 0" from FMI 1980 (via Osipova). That is an external input, validated
   numerically (CTMC) here and in F01, but a written note should cite FMI 1980 for it explicitly.
3. F04 FINDING.md caveat "second CAS still to do" is stale (flint and sympy implementations exist and now both
   re-run identically).

## 5. M = 5 flint run (task part 3)

`work/A4_symbolic/M5_flint_2026-10-03/run_m5_resumable.py` exec's the committed `positivity_flint.py` setup code
verbatim (everything before its `ok = True` line) and loops over the same 81 polynomials in the same order (det +
4 l x 4 m x 5 T-parts), writing one JSON per polynomial to `results/` and skipping finished ones (resumable); hard
wall limit 40 min, one core. Outcome: **81 of 81 done, 0 negative coefficients, 0 identically-zero polynomials**,
largest 9,217,249 terms, 1,466 s wall (16:06-16:31 UTC), not stopped for time. The first 27 term counts are
identical to the committed partial log `positivity_flint_M5.log`. Only one implementation (flint) was run for M = 5;
the sympy-ring version was not re-run (too slow), and the certificate-vs-definition point check (§3) was NOT done
for M = 5. Had a negative coefficient appeared, it would NOT have been a counterexample (coefficient positivity is
only sufficient). Read with §1 (the reduction is uniform in M), this is a computer-assisted certificate of the
theta-ordered Kim-Kim statement for M = 5 at PROOF_DRAFT strength, pending a second-implementation re-expansion.

Extra exact check, M = 5 (variant of `redteam_proof_checks.py` with the M loop set to (5,), n = 400, seed 5555,
output `redteam_proof_checks_M5_n400_seed5555.out`): 1,600 cuts with the adjoint formula exactly equal to the
dual-number derivative and >= 0; 400 global pairs ordered correctly; 1,600 F04 decompositions exact; 32,000 T-parts
C^w >= 0; 85 instances with y non-monotone; 0 failures.

## Files
`red_team/redteam_proof_checks.py`, `.out`, `_n1500_seed777.out`; `red_team/cert_vs_definitions.py`, `.out`;
`red_team/reruns_2026-10-03/{flint3,flint4,ring3,ring4}.log`;
`work/A4_symbolic/M5_flint_2026-10-03/{run_m5_resumable.py,run_2026-10-03.log,results/*.json}`.
