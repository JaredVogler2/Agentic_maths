# F12 Common lifetime rate (γ1 = γ2): B(n1, n2) is affine in F08's edge-A sequence, and Conjecture 1(ii) holds on the strip n1 ≤ 2 except in two parameter bands (proof draft)

Opportunity: PS-L023 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` (Prop. 5, Cor. 6, Theorems A and B). The §5
items for n1 = 3, 4 are `OBSERVED_PATTERN`, except (α), which is certified. Track(s): P

## Claim
Normalise γ1 = γ2 = 1, and write a = µ1, b = µ2, c0 = b/a, c1 = (b+1)/(a+1). Λ(m) = L(m; b, a) is F08's edge-A
sequence, and T(n1, n2) = B(n1, n2)/L(n1; a, b) is F10's threshold.

1. **Affine reduction, every n1 (proof draft).** For a − b ∉ {1, …, n1},
   B(n1, n) = R_{n1}(n) + S_{n1}(n) Λ(n−1), with explicit rational R and S.
   *Proof idea.* Write the Beta laws in F10's closed form as signed mixtures of Beta(c, 1) laws. Then use
   E g(Bin(m, Beta(c, 1))) = g(m) − L(m; b, c) together with the closed forms L(m; b, b) = m/(m+b) and
   L(m; b, c+1) = ((c+1−b) L(m; b, c) + bm/(c+1))/(m+c+1).
   *Consequence.* F10 §D's fitted first-order n2-recurrence is derived for every n1. For n1 = 2 it reads
   (n+a+1)(n+b+1) κ̃(n−1) Z(n) = (n−1)(n+b+1) κ̃(n) Z(n−1) + σ(n), where κ̃ is an explicit quadratic in n and σ is
   explicit for Z = B − c0 L and for Z = B − c1 L.
2. **Theorem A (µ1 < µ2, proof draft).** T(2, n) < c0 for all n ≥ 1. So if γ1 = γ2, µ1 < µ2 and (C) hold, SP1 is
   optimal from every initial state with n1 ≤ 2. This is the side that F10's interchange (D12) route cannot reach,
   and the one where the binding limit c0 is approached slowly.
3. **Theorem B (µ1 > µ2, two of the bands, proof draft).** T(2, n) < c1 for all n when µ1 ≥ µ2 + 2γ, or when
   µ2 < µ1 ≤ µ2 + γ and µ1 ≥ γ.
4. **Corollary.** Conjecture 1(ii) for γ1 = γ2 holds on {n1 ≤ 2} (all n2) for every parameter vector outside
   (O-A) µ2 < µ1 < γ and (O-B) µ2 + γ < µ1 < µ2 + 2γ. Those two bands are open. They have no counterexample in exact
   checks up to n2 = 500.
5. **Proof method.** Theorems A and B are an induction along n2 with two routes at each step, generalising F08:
   * the derived recurrence, used where κ̃ keeps its sign;
   * the affine relation with F08's proved bound D(n−1) ≶ D*(n−1), used where κ̃ has the other sign.

   The polynomial inequalities are certified by Pólya-type substitutions with nonneg coefficients:
   * P0: 79 terms;
   * κ̃: 33 and 35 terms;
   * σ: 97, 135 and 15 terms;
   * ℓ: 10 terms;
   * A1: 11 terms.
6. **Precise blocker for (O-A) and (O-B).** κ̃ changes sign at a finite index. In a window after that index the
   recurrence inequality runs the wrong way, and the affine route needs an upper bound on D(n−1) sharper than
   D(1). Margins can be about 1% (exploratory, float-level scan), so a simple rational supersolution is unlikely to
   close it uniformly.
7. **Beyond n1 = 2 (observed; one ingredient certified).** For µ1 < µ2 the affine-route certificate H0* ≥ 0 is
   certified for n1 = 1, 2, 3, 4 (single-sign coefficients: 27, 110, 301 and 643 monomials). The full two-route
   coverage holds at every tested state for n1 = 1, 3, 4 (60 sets each, n ≤ 50). The remaining pieces for general
   n1 are the initial-segment property of κ̂ and the sign of the forcing.

## Evidence
`work/A6_strip_n1_2_2026-10-03/`:
* `PROOF_STRIP2.md`: the full proof draft, with every certificate listed.
* `derive.py` (`derive_output.txt`): the mixture calculus and Proposition 5, in sympy.
* `verify_strip2.py`, run in four modes:
  * `sym` → `sym_output.txt`: 26 symbolic checks and certificates.
  * `exact 500 20` → `exact_output.txt`.
  * `dp 150` → `dp_output.txt`.
  * `neg` → `neg_output.txt`.
* `general_check.py` (`general_check_output.txt`) and `coverage.py` (`coverage_lt_output.txt`): the general-n1
  checks.
* `build_n1.py`: builds the symbolic pickles. `exact_eval.py`: float-free evaluation.

## Verification
* **Symbolic (sympy 1.14).** 26 PASS, 0 FAIL (`sym_output.txt`). They cover:
  * Lemmas F2–F4 and the Beta-mixture laws (Mellin transforms);
  * the derived recurrence, as a polynomial identity in a free Λ(n−2), giving σ0 = 2b(a−b)ℓ;
  * the closed form of β(n);
  * H0* = −b(a−b)P0/den;
  * the start values Z0(1) and Z1(1);
  * the certificates CERT-LT, GT1a/b, GT2a/b and GT3, and the ℓ and A1 sign certificates.
* **Exact (Fractions; SP1 policy evaluation from F10's code), n2 ≤ 500.**
  * Classes: µ1 < µ2 (27 sets), a ≥ b+2 (23), b < a ≤ b+1 with a ≥ 1 (24), and the open bands (O-A) and (O-B)
    (20 each). These include near-ties, a = b+1, a = b+2 and extreme ratios.
  * The affine form equals the SP1 evaluation at every non-pole state.
  * T ≤ max(c0, c1) holds at every state, and strict betweenness holds for n ≥ 2.
  * The recurrence identity has 0 failures.
  * In the three proved classes, every n is covered by one of the two routes: 0 route failures.
  * In the open bands, windows (n covered by neither route) do occur: 21 states in (O-A) and 28 in (O-B). T ≤ c1
    still holds at all of them.
  * Totals: 114 sets and 57,000 states (`exact_output.txt`).
* **Independent DP.** The red team's optimal DP (`red_team/redteam_F10_2026-10-03/rt10_dp.py`, imported
  read-only), with γ ≠ 1 rescaled and 24 sets, 8 of them exactly on the (C) boundary: Δ_opt(2, n) equals
  w2(r L(2) − B(2, n)) at 3,600 states, n ≤ 150, with 0 mismatches and no Δ < 0.
* **Negative controls.**
  * A mutated Λ recursion breaks the B agreement in 19/19 sets.
  * r = 0.999 c0 (µ1 < µ2, a ≥ 1) produces G(2, n) < 0 within n ≤ 400 in 11/12 sets. The 12th set needs larger n,
    because the approach is like n^{−a}.
  * P0 on the wrong side (b < a) has 49 of 136 coefficients negative, so the certificate is side-specific.
  * Flipping the forcing sign breaks the recurrence in 20/20 sets.
* **Correlated evidence.** One agent session wrote the proof and all the checks; the DP cross-check uses a separate
  red-team code base, but from the same model family. All evidence is correlated, there has been no red team yet,
  and human review is needed.

## Novelty
No new literature search in this session; it relies on the project audit (deep_dive §2; S15, Jacobson 2012 and its
thesis, remain unread). The ingredients are standard: Beta/Mellin mixture calculus and induction on a first-order
recurrence. The novelty class (candidate) is a structural result on an open case plus a partial proof (strip
n1 ≤ 2, most parameters). This is not a resolution of Conjecture 1(ii).

## Caveats and open questions
* Theorems A and B depend on F10 §A's closed form for B (red-teamed SURVIVES, F11), on F08 Lemma 4 (red-teamed
  SURVIVES, F09), and on the one-step-deviation criterion (F11).
* The bands (O-A) and (O-B) are open on the strip.
* For n1 ≥ 3, only the observations in Claim 7 are available.
* The window margins quoted in PROOF_STRIP2.md §4 come from exploratory float-level scans (`exploration/`), not
  from the exact runs.
* Next steps:
  1. A red team of Proposition 5 and Theorem A.
  2. Prove (β) and (γ) for all n1 in the µ1 < µ2 case. This would settle (ii) for γ1 = γ2, µ1 < µ2 at every state.
  3. For (O-B), look for a sharper upper bound on D, or a second invariant.

## Provenance
Agent theorist session, run claude/jolly-faraday-8pbn9a, 2026-10-03, launched by a workflow orchestration script
(no human direction in-session). Discovery route:
* Splitting the Beta laws into Beta(c, 1) components showed that only L(·; b, c) sequences appear.
* A contiguity relation in c reduces them all to F08's edge-A sequence.
* The scheme from F08's two-case proof was then reused.

Reproduce (`cd work/A6_strip_n1_2_2026-10-03`):
`python3 verify_strip2.py sym; python3 verify_strip2.py exact 500 20; python3 verify_strip2.py dp 150;`
`python3 verify_strip2.py neg; python3 build_n1.py 1 2 3 4; python3 general_check.py; python3 coverage.py 3 1 60 50 lt`.
On one core: sym about 10 s, exact about 15 min, dp about 10 s; build_n1 for n1 = 4 about 4 min.
Disclosure status: private.

## Promotion
Not promoted. It feeds `manuscript/COMBINED_THEOREM.md` Theorem 4 (the orchestrator decides). With F08 it would give
"(ii) for γ1 = γ2 on {n1 ≤ 2}, outside two bands".
