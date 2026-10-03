# F05 At n = ∞, the k ≥ 2 cumulants are always line-1 ordered, so mean order implies order of every moment; steady-state k ≥ 2 counterexamples exist only on top of k = 1 failures

Opportunity: PS-L021 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` · Track(s): P · Novelty class: probably a new
proof of a known result for part (i) (it overlaps the Chen–Whitt 2022 cumulants working paper, Theorem 1(a)); part
(ii) is a mechanism statement for our correction.

## Claim
Setting of Chen & Whitt QUESTA 97 (2021), Sect. 1.1–2.1. F ∈ P_{a,2}(1, c², [0, M]); any service law G with
E[V^{k+1}] < ∞ and ρ < 1. S_n = Σ_{i≤n}(V_i − U_i).

**(i) Swap lemma.** For every n ≥ 1 and every real k ≥ 2:
E_{F_u}[(S_n^+)^k] ≤ E_F[(S_n^+)^k] ≤ E_{F_0}[(S_n^+)^k].
Hence the truncated cumulants C_{k,m} = Σ_{n≤m} E[(S_n^+)^k]/n (1 ≤ m ≤ ∞) and the steady-state cumulants
κ_k(W) = C_{k,∞} (Spitzer) satisfy line 1 of display (1) for every k ≥ 2. This holds with no condition linking M_a and
ρM_s, unlike the working paper's Theorem 1(a), which assumes M_a ≤ ρM_s.

**(ii) Reduction.** Every cumulant of W is ≥ 0, since each one is a sum of nonnegative terms. The k-th moment is a
polynomial in κ_1, …, κ_k with nonnegative coefficients (complete Bell polynomial). Therefore:
* if E[W(F,G)] ≤ E[W(F_0,G)], then E[W(F,G)^k] ≤ E[W(F_0,G)^k] for all k ≥ 1;
* likewise, E[W(F_u,G)] ≤ E[W(F,G)] implies the lower side for every k.

**Consequence.** Any steady-state counterexample to Theorem 1(a) for some k ≥ 2 must also be a counterexample to the
k = 1 analogue, which is known to fail. S1–S3 (F02) are such instances: the E[W]² gap exceeds the gaps of the
correctly ordered κ_2, κ_3, κ_4. Equivalently, Theorem 1(a) for moments holds wherever the mean ordering holds. For
example, it holds for exponential G by Eckberg 1977 / Whitt 1984, as cited in the cumulants paper §6. That citation
is UNVERIFIED_FROM_MEMORY at the level of the original papers.

## Proof sketch
(i) Replace U_1, …, U_n by F_0-distributed copies one at a time. At each step, condition on all the other variables
and write Y for the rest of the sum, so that S_n = Y − U_j. Then φ(u) = E[((Y − u)^+)^k] satisfies
φ''(u) = k(k−1)E[((Y−u)^+)^{k−2}] (for k = 2 this is 2P(Y > u)), which is nonincreasing in u. So −φ is 3-convex on
[0, M]. By (34) of the paper, X(F_0) ≤_{3-cx} X(F) ≤_{3-cx} X(F_u), so E φ(U_j) is largest under F_0 and smallest
under F_u. Chaining the n swaps gives (i). This is the same calculation as F03 (n = 1), applied to partial sums
instead of the Lindley recursion; the latter is where it breaks (the Lemma 5 defect).

(ii) Spitzer's identity: κ_k(W) = Σ_{n≥1} E[(S_n^+)^k]/n ≥ 0. The moment–cumulant relation m_k = B_k(κ_1, …, κ_k)
has nonnegative coefficients. B_k is increasing in each argument on the nonnegative orthant, so componentwise
ordering of (κ_1, …, κ_k) gives ordering of m_k. ∎ (Sketch; not expert-checked.)

## Evidence
* `swap_lemma_check.out`: exact Fractions, 4 distinct instances (C1/C2, C3a/C3b, C4 laws), n = 1..5, k = 1..4.
  0 failures for k ≥ 2 (60 comparisons). For k = 1, 19 failures, as expected, which shows the check can fail.
* `cumulants_from_moments.out`: float cumulants from the steady-state moments (Spitzer method, F02). For F_A, F_B and
  F_C, κ_2, κ_3, κ_4 are ordered against both F_0 and F_u, while κ_1 is not. 3 laws checked.

## Verification
Agent reasoning plus the exact and float consistency checks above (same session; correlated). Needs a human check of
the 3-convexity step for atomic Y, which uses the divided-difference definition, and of the Bell-polynomial
monotonicity.

## Novelty
Part (i) is very likely known in substance. Chen–Whitt 2022 (cumulants working paper) prove Theorem 1(a) under
M_a ≤ ρM_s via the corrected Lemma 3, and Bergmann et al. 1979 is cited there for cumulant comparisons (not read).
Part (ii) is elementary. We did not find it stated anywhere read (literature/HYPOTHESIS_MATCH_2026-10-03.md). It
lowers the novelty margin of F02: the steady-state k ≥ 2 failures are a quantitative consequence of the known mean
failures, not an independent phenomenon.

## Caveats and open questions
* Transient (n < ∞) moments are not polynomials in the truncated cumulants (Kingman 1962, as cited in P4), so (ii)
  does not cover C1–C4. See F07 for the empirical pattern.
* Can the mean fail while all moments k ≥ 2 still hold? Yes: the F04 steady-state screen shows 12/64 mean failures
  with 0 k = 2, 3 failures.

## Provenance
Agent session 2026-10-03 (PS-L021), while matching hypotheses. Reproduce:
`python3 work/A4_hypothesis_match/swap_lemma_check.py` (seconds).

## Promotion
Not promoted.
