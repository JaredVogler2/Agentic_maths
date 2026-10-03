# F03 Tandem (p = 1/2 and p = 1) parameter sets whose optimal policy violates both halves of the monotonicity conjecture

Opportunity: PS-L024 · Date found: 2026-10-03 · Label: `CANDIDATE_COUNTEREXAMPLE` · Track(s): P

## Claim
Model, criterion and conjecture exactly as in Zayas-Cabán & Cochran (2023), Section 3, operator T (p. 836) and
Section 5.1 (pp. 839–840); frozen in `deep_dive.md` §1. Δ(x) = D1(x) − D2(x); Δ < 0 means serving station 1 is the
unique optimal action, Δ > 0 station 2.

**Certified on the truncated chain** (box {0..L}², block rule, L = 14, 20 and 30, exact rational arithmetic; every
optimal stationary policy of the truncated MDP takes the stated actions):

| case | p | parameters (λ1, λ2, µ1, µ2, β1, β2, h1, h2, K1, K2) | half violated | states | Δ (average cost) |
|---|---|---|---|---|---|
| C1 | 1 | 2, 1, 8, 8, 4, 1/2, 1, 4, 4, 0 | x1 | station 1 at (1,1), station 2 at (2,1) | −1.0131, +1.0714 |
| C2 | 1/2 | 2, 1/2, 8, 8, 4, 2, 4, 2, 4, 4 | x1 | station 1 at (1,1), station 2 at (2,1) | −0.6993, +0.3473 |
| D1 | 1 | 2, 1, 8, 8, 4, 1/2, 4, 4, 4, 0 | x1 | (1,2)→(2,2) and (2,1)→(3,1) | −0.5172, +1.2801; −0.7425, +0.8433 |
| C3 | 1 | 2, 1, 8, 4, 1/2, 2, 2, 1, 0, 1 | x2 | station 2 at (1,2), station 1 at (1,3) | +0.1704, −0.0846 |
| C4 | 1/2 | 1, 1/2, 8, 4, 1/2, 2, 4, 2, 1, 4 | x2 | (3,3)→(3,4); (2,7)→(2,8) | +0.2480, −0.1584; +0.0025, −0.3571 |
| P46 | 1/4 | 3, 1, 4, 12, 3, 3, 1.605, 0.512, 2.743, 1 | x1 | station 1 at (1,1), station 2 at (2,1) | −0.1437, +0.1380 |
| P54 | 1/4 | 3, 1, 12, 4, 3, 3, 1.252, 1.051, 0.402, 1 | x2 | (1,2)→(1,3) and (2,1)→(2,2) | +0.0215, −0.0254; +0.0157, −0.0260 |
| P55 | 1 | 3, 1, 12, 4, 3, 3, 1.463, 2.214, 1.803, 1 | x1 | station 1 at (1,1), station 2 at (2,1) | −0.0629, +0.0164 |

P46, P54 and P55 are drawn from the authors' own single-server numerical design (online appendix A.4, "General
single-server scenario": λ1 = 3, K2 = 1, corner values of λ2, µ1, µ2, β1, β2, p, costs uniform on [0.1, 3]); see F05.

Every case except the discounted-only D2 (finding F04) also violates the conjecture under discounting with
α = 1/10 and α = 1/100 (same or neighbouring states; `work/A2_exact_certification/make_certs.out`). Values are
decimal roundings of exact rationals (denominators of several hundred digits).

**Infinite-state model, discounted criteria: lifted by an exact truncation-error bound** (coupling lemma in
`verification/truncation_bound.py`, assumptions listed in `verification/SPEC.md`). For α = 1/10 and α = 1/100 every
claimed violation of C1, C2, C3, C4, D1 (L = 30) and P46, P54, P55 (L = 20) satisfies |Δ_L| > bound at both states
(bounds between 2e-30 and 1.1e-3, against margins ≥ 0.011): `verification/truncation_bound_L30.out`,
`truncation_bound_P_L20.out`. So, if the lemma is right, these are counterexamples to the conjecture for the
α-discounted criterion of the paper's infinite-state model (Theorem 4.2), for p ∈ {1/4, 1/2, 1}.

**Infinite-state model, average criterion: NOT certified.** Evidence that the truncation does not drive the signs: the exact Δ at the
claimed states agrees between L = 14, 20 and 30 to all printed digits; float Δ at L = 40, 80, 160 (block) agree too;
under smoothed-rate truncation (a different rule that perturbs all rates by O(x/L)) Δ converges towards the
block-rule values as L = 80, 160, 320 (`work/A3_sweep/srt_convergence.out`), with the sign pattern already present at
L = 80 for C1, C2, C3 and at L ≥ 160 for C4@(3,3). C4@(2,7) has a small margin (+0.0025) and its SRT values have not
yet changed sign at L = 320; treat it as the weakest claim.

**Shape.** In C1, C2 station 1 is optimal only at (1,1) in [1,9]×[1,8]; everywhere else station 2. In C3, C4 station
2 is optimal only in a bounded corner near small x1 and small x2. C1, C2, D1 fit the mechanism of LAV 2013
(F02): the immediate index µ1(c̃1 − p c̃2) vs µ2c̃2 favours station 1 while the large-queue index (divided by β)
favours station 2. In C3 and C4 µ1(c̃1 − p c̃2) < 0 (serving station 1 raises the cost rate at once), yet station 1 is
optimal at most states; the corner where station 2 is optimal is bounded in x2. We have no explanation of C3/C4 yet.

## Evidence
* Search: `work/A3_sweep/grid_search.py` (outputs `grid_avg.jsonl`, `grid_disc.jsonl`: about 7% of 3,000 draws from a
  grid of simple rationals have a strict violation in [1,8]², with all three p values and both halves).
* Exact: `work/A2_exact_certification/exact_pi.py` (python-flint exact policy iteration), `make_certs.py`
  (`make_certs.out`, `summary_all.json`), `make_small_certs.py` (writes the committed L = 14 certificates).
* Pictures: `work/A2_exact_certification/pictures.out`.

## Verification
* `verification/verify_certificates.py` (stdlib Fractions; substitutes the exact values into the evaluation and
  optimality equations, checks irreducibility, boundary non-idling, the claimed signs, and rescans [1,8]²): 39
  certificates, 8,775 states, 40 claimed strict violations, all pass.
* `verification/truncation_bound.py`: recomputes the L = 30 (L = 20) exact solutions, re-checks them with the
  substitution checker, and applies the exact bound.
* `verification/negative_controls.py`: 9/9 mutated certificates rejected; 2 positive controls.
* Correlated-verification caveat: model reading, search and checker are by the same agent. The checker shares no
  code with the solver, but a shared misreading of the model (e.g. of the routing at the boundary, or of
  "abandonment during service") would affect both. The red team should re-derive the model from the paper.

## Novelty
Searched 2026-10-03 (see `literature/SOURCES.md`, `deep_dive.md` §2): ZC&C full text; its 2 citing works; LAV 2013
full text (Sections 1–3.3); DKL 2011 abstract; Ayhan-group 2023–2026 abstracts. No published counterexample for
p > 0 was found. The p = 0 analogue is in LAV 2013 (F02), so the mechanism is known; the tandem instances are a
modest extension. Novelty class (§10): **new result** (minor; counterexamples to an informally stated published
conjecture in the p > 0 cases), resting on a known mechanism for p = 0. A §9.6 30-minute check in the discovery's own
terms ("tandem queue abandonment non-monotone optimal policy", "switching curve decreasing", "cμ/θ tandem") found
nothing more (web search, 2026-10-03).

## Caveats and open questions
1. Truncation: the discounted lift rests on a coupling lemma written by the same agent (not yet reviewed); the
   average criterion has no infinite-state argument yet (vanishing-discount or a direct bound on relative values).
2. The conjecture is informal ("one might conjecture") and does not fix the criterion; both criteria are covered.
3. The ZC&C paper also discusses switching curves "when total congestion exceeds a certain number"; our examples
   do not rule out other monotone structures (e.g. in x1 + x2).

## Provenance
PS-L024 discovery agent, run 2026-10-03, branch claude/jolly-faraday-hmxakl. Reproduce: `cd verification && python3
verify_certificates.py`. Private; nothing disclosed.

## Promotion
Not promoted. With the red team's confirmation of the model reading and the coupling lemma, an average-cost
argument, and an explanation of the C3/C4 shape, it could be a short note (OR Letters / PEIS).
