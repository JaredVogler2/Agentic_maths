# F11 Red team of F10 and COMBINED_THEOREM.md: the γ1 = γ2 interior reduction survives an independent exact DP (256,000 states, 160 sets, n ≤ 40); one wording flaw and two gaps

Opportunity: PS-L023 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` (finite exact checks; F10 keeps its
own labels) · Track(s): P

## Claim
1. F10 §A (reduction) holds in every check, with γ1 = γ2 normalised to 1, a = µ1, b = µ2. The parts checked are:
   * the Beta law e^{−T_k} ~ Beta(a,k), re-derived by hand;
   * G = w1 L(n1; a, b) − w2 B(n1, n2);
   * the closed form of B;
   * "SP1 optimal from every state ⇔ G ≥ 0 everywhere", which holds because the MDP is finite and acyclic. G(m) < 0
     also gives strict suboptimality at m with no induction;
   * the D12 identity.

   An independent exact DP (gmpy2 rationals, no project imports) agrees: 160 random rational sets with γ1 = γ2 and
   a ≠ b, n ≤ 40, 0 failures at 256,000 states. Lemma M holds at 249,600 consecutive pairs. Lemma D12 (a > b) holds at
   120,000 states.
2. Wording flaw in COMBINED Prop. 3 and Theorem 4(d): "T strictly between c0 and c1" fails at (1,1), where T = c1
   exactly for every (a,b).
3. Gap: "Lemma M ⇒ (ii)" for a < b also needs Theorem 4(c) (lim T = c0, a sketch). The statement and the dependency
   map omit this.
4. Gap: §B's limit is a sketch. The computation was redone by hand and is correct, but the domination step is
   unwritten.
5. Fidelity: Theorems 1 and 2 match S1's Conjecture 1 wording as frozen in deep_dive §1. The weak-optimality reading
   is forced, because under strict uniqueness (ii) fails on the (C) boundary (Δ(1,1) = 0).

## Evidence
`red_team/REDTEAM_F10_COMBINED_2026-10-03.md`. Code and outputs in `red_team/redteam_F10_2026-10-03/`: `rt10_dp.py`,
`rt10_check.py`, `rt10_controls.py`, `rt10_nc_gamma.py`, `rt10_d12coef.py`, `*_output.txt`.

## Verification
Exact checks:
* A = L: 256,000 states.
* B closed form: 16,000 states, by a positive-sum route different from F10's.
* V_SP1 closed form (Beta law, all mixed moments up to order 10): 19,360 states.
* P(K1 ≤ j): 8,800 cases.
* D12 identity: 256,000 states.
* Equivalence at four r values per set: 640 tests, plus 1,075,840 per-state checks.
* Edges: T(n,1) = 1/Q, T(1,n) = X, 6,400 states each.
* Theorem 1(b) bound at general rates: 2,400 states.

Negative controls:
* γ1 ≠ γ2 breaks B in 40/40 sets, while A = L(n1; µ1/γ1, µ2/γ1) correctly still holds.
* A mutant with in-service abandonment breaks A in 40/40 sets.
* The perturbed Beta law breaks B at 16,000/16,000 states.
* C1 violated by 30% gives G < 0 inside the box in 22/24 sets; the other 2 have their witness beyond n = 40.
* r just below max T makes SP1 suboptimal in 160/160 sets.
* N1 is reproduced in 107/160 sets.

Same model family as the F10 author, so the evidence is correlated.

## Novelty
Novelty class: stronger verification of a project claim. Not a result on its own.

## Caveats and open questions
* Finite checks only (n ≤ 40 against the DP).
* Lemma M and Lemma D12 remain open.
* §B remains a sketch.
* The S1 wording was taken from the project's frozen quotation (deep_dive §1). This session did not re-open S1.

## Provenance
Red-team agent session, run claude/jolly-faraday-8pbn9a, 2026-10-03, started by a workflow orchestration script with
no human direction in-session. Reproduce from `red_team/redteam_F10_2026-10-03/` (about 1 min, 2 cores):
`python3 rt10_check.py 160 40 10 20261003 0 2` and `... 1 2`; `python3 rt10_controls.py`;
`python3 rt10_nc_gamma.py`; `python3 rt10_d12coef.py`. Disclosure status: private.

## Promotion
Not promoted.
