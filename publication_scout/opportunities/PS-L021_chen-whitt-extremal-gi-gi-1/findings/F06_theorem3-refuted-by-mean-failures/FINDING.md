# F06 Theorem 3 of Chen–Whitt (2021) as stated (≤_{2,2} over all t ∈ ℝ) forces mean ordering, so it is already contradicted by the known k = 1 counterexamples

Opportunity: PS-L021 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` · Track(s): P · Novelty class: correction of a
published claim (elementary; weak novelty)

## Claim
Published definition (33), QUESTA 97 p. 110: X_1 ≤_{2,2} X_2 iff E[((X_1 − t)^+)^2] ≤ E[((X_2 − t)^+)^2] for all t ∈ ℝ.
For X_i ≥ 0 and t ≤ 0 this reads E[X_1²] − E[X_2²] ≤ 2t(E[X_1] − E[X_2]). Letting t → −∞ forces E[X_1] ≤ E[X_2].

Theorem 3 (37)/(38), with V_1 = V_2 = G and U_1 = F ≥_{3-cx} U_2 = F_0 (by (34)), would give
W_n(F,G) ≤_{2,2} W_n(F_0,G) for all n ≥ 1 and n = ∞, and hence E[W_n(F,G)] ≤ E[W_n(F_0,G)]. This contradicts:
* the k = 1 counterexamples that the published paper cites itself (p. 105: "counterexamples to the natural analogs of
  Theorem 1 (a) and (b) above … were provided, respectively, in §8 of [31] [Wolff–Wang 2003]");
* Chen–Whitt 2021b (two-point distributions);
* our exact instances. For example, C1 at n = 2: E[W_2(F_A,G)] ≈ 0.22488 > E[W_2(F_0,G)] ≈ 0.18215 (exact fractions in
  `hypothesis_check.out`). Lower side, C2: E[W_2(F_B,G)] < E[W_2(F_u,G)].

Theorem 3 is therefore false as stated, independently of our k ≥ 2 counterexamples, by a two-line argument from facts
available at publication time. In this form it is not a claim about moments; our C1–C4 also refute it directly at
t = 0.

## Evidence
`hypothesis_check.out`: exact E[W_n] (j = 1) for all five certificates. The mean is violated on the same side in
every certificate, and the comparisons are exact.

## Verification
Elementary algebra plus exact rationals (agent; correlated). A human should confirm that (33) is meant for all
t ∈ ℝ, as printed, and not t ≥ 0. A t ≥ 0 version would not force mean ordering. Our t = 0 violations (C1–C4, S1–S3)
refute either reading.

## Novelty
We did not find this observation stated in the correction (which attributes the problem to Lemma 5's proof), the
cumulants working paper, the 2021b paper, or Yan Chen's thesis (literature/HYPOTHESIS_MATCH_2026-10-03.md). It is
elementary, so an expert would likely regard it as a remark rather than a result.

## Caveats and open questions
The correction already downgrades Theorem 3 to a conjecture. F06 only adds that, in its stated form, that conjecture
was already false at k = 1.

## Provenance
Agent session 2026-10-03 (PS-L021). Reproduce: `python3 work/A4_hypothesis_match/hypothesis_check.py`.

## Promotion
Not promoted.
