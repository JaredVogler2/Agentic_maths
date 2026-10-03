# F01 Theorem M: an explicit IRDCS family with minimum modulus → ∞

Opportunity: PS-L055 · Date found: 2026-10-02 · Label: `PROOF_DRAFT` (+ `VERIFIED_FINITE_RESULT` instances) · Track(s): P

## Claim
For every t ≥ 5 with gcd(t, 6) = 1, h = (t − 1)/2, there is an IRDCS of [1, 45t] (distinct moduli ≥ 2, exact
partition, every class a full residue class with ≥ 2 points) whose classes have 2 or 3 points and whose moduli are
exactly the integers in [12t − h, 31t + h]. Proved (elementary). Hence MPS open problem (1) has a positive answer.

## Evidence
`research/P05_MPS1_CONSTRUCTION_2026-10-02.md` (Lemmas 1–5, plan table); `results/P05/mps1_construction/explicit_k45.py`.

## Verification
Literal definition check for all admissible t ≤ 999 and t = 2003; `verifiers/p05_verify.py`, `p05_verify.c`,
`p05_verify_rs` accept 76 certificates; agent red-team with an implementation written only from the document
(166 t ≤ 500). Caveat: all checks were written by instances of the same LLM.

## Novelty
Quick web searches 2026-10-02 (this run and the red-team): no answer found. Re-audit 2026-10-03
(`literature/PRIOR_ART_AUDIT_2026-10-03.md`): no prior answer found; closest prior is Emanuel's thesis Ch. 5 (finite
examples to m₁ = 50). Statement fidelity confirmed (`literature/STATEMENT_FIDELITY_2026-10-03.md`): this answers the
second part of MPS 2009 problem (1) (IWOCA 2007 (3); WCNT 006:13(iii)), not Conjecture 5.1 or the "every M" variant.
Novelty class if it survives expert review: new result. Residual gaps: published DM version, Google Scholar/MathSciNet.

## Caveats and open questions
Only lengths 45t (and 46t, 49t, 57t, 58t from other plans) are covered; all large n is open (Conjecture C23).

## Provenance
Session `session_01QqUN5gzN9GHQqX4A4FHaJ3`, 2026-10-02. Reproduce: `python3 results/P05/mps1_construction/explicit_k45.py 5 7 11 13`.

## Promotion
Not promoted.
