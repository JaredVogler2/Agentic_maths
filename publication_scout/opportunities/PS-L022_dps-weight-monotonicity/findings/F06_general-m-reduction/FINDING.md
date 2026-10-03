# F06 General-M reduction to inequalities for a reversible killed Markov chain, with numerical evidence to M = 6

Opportunity: PS-L022 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
**Proved for every M (F03 Steps 1-4, `work/A0_reformulation.md`).** With theta_k = mu_k g_k, p_jk =
theta_j/(theta_j + theta_k), q_jk = rho_k p_jk, a = 1 - rho, L the generator with rates q_jk, h^l = (aI + L)^{-1}
1_[1..l], Delta_l = mu_l - mu_{l+1} and T the FMI mean sojourn times:

    dE[N]/dx_m = sum_{l=1}^{M-1} Delta_l C_{m,l},   C_{m,l} = sum_{i<=m<j} q_ij q_ji (T_i + T_j)(h^l_i - h^l_j),

and T_1 <= ... <= T_M whenever mu and theta are non-increasing. The chain L is reversible with respect to
pi_k = rho_k/theta_k (pi_j q_jk = rho_j rho_k/(theta_j + theta_k)), and h^l_i = E_i[time-discounted occupation of
{1..l}] = P_i(X_tau in {1..l})/a, tau ~ Exp(a).

**Conjecture R (observed pattern).** For every M, every rho_k > 0, a > 0, theta_1 >= ... >= theta_M > 0 and every
s in {1..M}, l, m in {1..M-1}:

    C^(s)_{m,l} := sum_{i<=m<j} q_ij q_ji (1[i>=s] + 1[j>=s]) (h^l_i - h^l_j) >= 0.

Conjecture R implies the Kim-Kim conjecture for that M (in the slightly stronger theta-ordered form), because
C_{m,l} = T_1 C^(1)_{m,l} + sum_{k} (T_{k+1} - T_k) C^(k+1)_{m,l} with non-negative weights.

**Status of Conjecture R.** Proved for M = 3 and M = 4 by coefficient positivity (F04). Numerically:
`work/A3_coefficients/tfree_signs.py` (seed 8): M = 3, 4, 5, 6 with 74,386 / 74,431 / 74,496 / 73,841 random
instances, no C^(s)_{m,l} below -1e-9 relative (worst -1.4e-11, roundoff at near-degenerate points);
`coeff_signs.py` (seed 7, T from the FMI system): about 221k instances per M = 3..6, no negative C_{m,l} (worst
-1.6e-14 relative).

**Observed extremal ratio.** For Kim-Kim-ordered weights the ratio of the derivative to the sum of absolute pair
contributions has infimum 1/3 in all searches (M = 3, 4, 5), approached when three classes of nearly equal size
form one high-weight class followed by two tied low-weight classes and rho -> 1. Mechanism (M = 3 cut 1): there
T_2 = T_3 and q_13 - q_23 -> rho_3/2, so the positive pair term K_13 D_13 tends to exactly twice |K_12 D_12|.

## Evidence
Scripts and JSON outputs in `work/A3_coefficients/`; identity checks in `verification/check_certificate_consistency.py`
(decomposition exact on 20 + 30 random DPS cuts).

## Verification
Float evidence only for M >= 5 (differenced well-conditioned formulation, validated to 1e-13 against exact values).
Not a proof. A natural proof route is a matrix-forest (all-minors matrix-tree) expansion of (aI + L)^{-1}: every
entry is a positive sum over rooted spanning forests, and the coefficient positivity seen for M = 3, 4 suggests a
combinatorial pairing; not attempted yet.

## Novelty
The reduction is new relative to S2 (Osipova's route needs monotone y, which fails: F02) as far as the readable
literature goes. Novelty class: new result (reduction, partial), provisional; S1/S4 unread.

## Caveats and open questions
* Variant V2 (unordered weights) is not covered: Lemma 5 needs mu and theta ordered.
* Conjecture R is stronger than needed (it allows arbitrary non-decreasing T, not just the FMI T).

## Provenance
PS-L022 agent run 2026-10-03. Reproduce: `python3 work/A3_coefficients/tfree_signs.py 120 8`,
`python3 work/A3_coefficients/coeff_signs.py 180 7`.

## Promotion
Not promoted. If Conjecture R is proved for all M, the Kim-Kim conjecture (Osipova 2008 form) follows for all M;
that would be the headline, and this finding would become its Section 3.
