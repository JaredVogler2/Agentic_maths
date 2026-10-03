# F03 Proof draft: the Kim-Kim conjecture holds for three classes (M = 3)

Opportunity: PS-L022 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
For the M/M/1 DPS queue with three classes, mu_1 >= mu_2 >= mu_3 (exponential rates), rho < 1, and weight vectors
alpha, beta with (mu_k alpha_k) and (mu_k beta_k) non-increasing in k (in particular any non-increasing alpha, beta):
alpha_{i+1}/alpha_i <= beta_{i+1}/beta_i (i = 1, 2) implies E[N](alpha) <= E[N](beta), equivalently
T^DPS(alpha) <= T^DPS(beta). This is the M = 3 case of the Kim-Kim conjecture as stated by Osipova (2008,
Theorem 1 without restriction (5)), slightly strengthened (theta = mu g ordered instead of g ordered).
Status: proved on paper by an agent (draft); not yet adversarially reviewed.

## Evidence
`PROOF.md` in this folder (Steps 1-6). Key new ingredients: the adjoint/derivative formula
dE[N]/dx_m = sum_{i<=m<j} q_ij q_ji (T_i + T_j)(y_i - y_j) (A0 Lemma 4, generalising Osipova's Lemma 7 to unequal
arrival rates), the theta-form (1-rho) y_j + sum_k q_jk (y_j - y_k) = mu_j, the ordering lemma (mu and theta ordered
=> T ordered), and the explicit 2x2 difference system whose only possibly-negative term is dominated through the
polynomial identity theta1(theta1+theta2)(theta2+theta3) - theta2(theta1-theta2)(theta1+theta3)
= theta1^2 theta3 + 2 theta1 theta2^2 + theta2^2 theta3.

## Verification
* `verification/check_m3_proof_steps.py`: every identity/inequality (S1-S6) checked in exact rationals on 599
  instances, 121 of them with y_1 < y_2 (outside Osipova's sufficient condition); derivative also matched to exact
  difference quotients of E[N]; negative controls (theta_2 < theta_3) break the hypotheses as expected (beta_2 < 0 in
  149/149, T_2 > T_3 in 109/149).
* Independent second argument: coefficient-positivity certificate for M = 3 (`work/A4_symbolic/positivity_ring.py 3`,
  log `positivity_ring_M3.log`): all 13 polynomials have non-negative coefficients; consistency of the certificate
  polynomials with the definitions checked exactly (`verification/check_certificate_consistency.py 3`, 96 cases + 20
  cuts). The certificate shares Steps 1-4 (FMI system, reduction, Lemma 4, Lemma 5) with the hand proof but not
  Steps 5-6.
* No violation in float searches (6.4M samples) or the exact M = 3 grid (48,600 comparable pairs) (F05).
* Correlated-verification caveat: all checks were written by the same agent in one session; the FMI system itself
  is validated against a CTMC (F01) but its derivation is taken from FMI 1980 via Osipova 2008.

## Novelty
Searched 2026-10-03: arXiv API (titles/abstracts "discriminatory processor sharing"), Crossref 2021-2026,
Semantic Scholar citations of the 2022 note (1 citer, unrelated topic), WebSearch for three-class DPS weight
monotonicity, full text of Osipova 2008, Verloop-Ayesta-Borst 2010 §6, Verloop thesis §7.5, Aalto et al. "Beyond
processor sharing" survey. No proof of the M = 3 case found. NOT checked (blocked): Kim 2022 (Queueing Syst. 100,
the open-problem note), Kim-Kim-Kim 2013 (ORL 41), Kim-Kim 2006 (IEEE Commun. Lett.), Fiems-Prabhu 2025.
Novelty class (§10), provisional: new result (special case of a published open question) - to be confirmed by
reading S1 and S4; if either contains the M = 3 case this becomes "new proof of a known result" or a rediscovery.

## Caveats and open questions
* Exponential service only (the FMI system).
* General M is not proved here; M = 4 has a computer-assisted certificate (F04); F06 gives the reduction and
  numerical evidence to M = 6.
* The statement-fidelity check against the 2022 wording is impossible until S1 is read (it may pose the question
  with unordered weights or for mean queue size per class).

## Provenance
Found by the PS-L022 agent (Claude, workflow run of 2026-10-03), no owner direction beyond the lead. Reproduce:
`python3 verification/check_m3_proof_steps.py` and `python3 work/A4_symbolic/positivity_ring.py 3`. Disclosure:
private.

## Promotion
Not promoted (it is the headline result of PS-L022 itself). Candidate minimum publishable unit: "The Kim-Kim
conjecture for three (and four) classes" short note, pending novelty confirmation and red team.

**Red team 2026-10-03 (separate session, same model family - correlated evidence).** PROOF.md Steps 1-6 audited by
hand and by an exact checker written from the definitions (`red_team/redteam_proof_checks.py`; derivative by
dual numbers, not the adjoint formula; 0 failures on about 1,650 random rational instances per run incl. equal mu,
rho = 1 - 1e-9, weight ratios 1e-9 and 1, theta-ordered but g-unordered weights). Verdict SURVIVES; only cosmetic
issues (L is minus the generator in the Step 3 remark; cite FMI 1980 for T solving (1)). See
`red_team/REDTEAM_PROOF_2026-10-03.md`.
