# F02 For p = 0 the conjecture is already contradicted in the literature (Larrañaga–Ayesta–Verloop 2013)

Opportunity: PS-L024 · Date found: 2026-10-03 · Label: `PRIOR_ART_COLLISION` · Track(s): P

## Claim
The Zayas-Cabán–Cochran (ZC&C) model with p = 0 is the two-class single-server queue with abandonment during
service (ZC&C say so on p. 839, citing Down–Koole–Lewis 2011). For that model, Larrañaga, Ayesta & Verloop,
"Dynamic fluid-based scheduling in a multi-class abandonment queue", Performance Evaluation 70(10):841–858 (2013)
(cited by ZC&C as [30]):
* Proposition 1 (fluid model, proved): when c̃1µ1 ≥ c̃2µ2 and c̃1µ1/θ1 ≤ c̃2µ2/θ2, the optimal fluid control serves
  class 1 below a switching curve h(n1) and class 2 above it, and (Remark 2) "the switching curve h(·) ... is
  decreasing in n1";
* Section 3.3 and Figure 3: the optimal policy of the stochastic model "SM1" (abandonment also in service, the ZC&C
  setting), computed by value iteration, has the same shape ("priority is given to class 2 above the curve and to
  class 1 below the curve").
A decreasing curve with station 1 served below it means: station 1 optimal at (x1, x2) just below the curve and
station 2 optimal at (x1+1, x2): the x1-half of the ZC&C conjecture fails. So, for the special case p = 0 that the
conjecture as worded includes, its failure was documented (numerically, plus a proved fluid analogue) nine years
before the conjecture was printed.

Our exact certificates confirm it on truncated chains: C5 (p = 0, x1-half: λ1=3, λ2=1/2, µ1=2, µ2=8, β1=4, β2=1/4,
h1=h2=2, K1=4, K2=1; station 1 uniquely optimal at (1,1), station 2 at (2,1); Δ = −0.3152, +0.5395 under the average
criterion), and C6 (p = 0, x2-half: λ1=1, λ2=1/2, µ1=8, µ2=1, β1=β2=2, h1=1, h2=4, K1=0, K2=1; station 2 uniquely
optimal at (1,1), station 1 at (1,2); Δ = +0.0461, −0.1035). C6 has both the cµ and the cµ/θ orderings favouring
station 1, so it is not of the fluid type of LAV Proposition 1; LAV also report stochastic switching curves where the
fluid control is a strict priority (their Fig. 3c–d), so we do not claim C6's type is new.

For the discounted criteria (α = 1/10, 1/100) the C6 violation is lifted to the infinite-state model by the exact
truncation bound (`verification/truncation_bound_L30.out`, bound ≤ 3e-29); C5's bound at L = 30 is too weak
(β2 = 1/4 makes Z's mean 14), so C5 stays truncated-chain only.

## Evidence
LAV 2013 full text (author copy, sha256 in `literature/SOURCES.md`), Sections 1–3.3 read 2026-10-03. Certificates
`work/A2_exact_certification/certs/C5_*`, `C6_*`; policy pictures `work/A2_exact_certification/pictures.out`.

## Verification
`verification/verify_certificates.py` (C5, C6 under average, α = 1/10 and α = 1/100: all pass, claims verified).

## Novelty
Novelty class (§10): **literature identification** for p = 0 (the published conjecture's special case was already
contradicted by prior work, which the conjecture's authors cite). The exact certification of C5/C6 is at most
"stronger or certified verification of a known claim" (on truncated chains).

## Caveats and open questions
Down–Koole–Lewis 2011 (full text not accessible, 403) and Blok's 2016 thesis were not read; they may already contain
explicit non-monotone examples for p = 0.

## Provenance
PS-L024 discovery agent, 2026-10-03, branch claude/jolly-faraday-hmxakl. Private.

## Promotion
Not promoted.
