# F01 Complexity of (P) still stated open; two equivalent formulations recorded

Opportunity: PS-L017 · Date found: 2026-10-04 · Label: `OPEN_CONFIRMED_AS_OF_20261004` · Track(s): P

## Claim
(a) Openness. The complexity of (P) = 1|p_j(t) = 1 + alpha_j t|sum C_j is stated open by S1 (2020, Sec. 2: "the time
complexity of problem (P) is still unknown") and by Atsmony & Mosheiov (CIE 2022, abstract: "The complexity status of
these problems has been an open question for the last three decades"). None of the works citing S1 (7), S3 (14) or
Mosheiov 1991 since 2021 (16) claims a resolution, judging by title or abstract. This is a status record, not a result.

(b) Equivalent formulations, both elementary and stated here for search purposes.
- *Window form.* F = (n+1) + sum_{1<=l<=r<=n} prod_{k=l}^{r} a_k. So (P) asks for an arrangement of n numbers > 1 on a
  line that minimises the sum of the products over all contiguous blocks. Property 2 (mirror symmetry) is immediate
  from this form. The identity was checked exactly on 4,000 random schedules (`verification/lemma_L1_check.py`).
- *Matrix-ordering form.* With state (S, C, 1), each job is the nonnegative upper-triangular 3x3 matrix
  [[1, a, 1], [0, a, 1], [0, 0, 1]]. So (P) is a special case of the "optimal multiplication ordering" problem of Kubo,
  Makino & Sakamoto (arXiv:2402.10451). Their Theorem 4(ii) proves that problem strongly NP-hard for m >= 3, "even if
  all matrices are nonnegative ... and upper triangular". That is a general class containing (P); it does not settle
  (P).

## Evidence
`deep_dive.md` §2; `literature/SOURCES.md` (inspection levels); OpenAlex queries listed there.

## Verification
The citation screening is at title or abstract level. Three sources were blocked and not read: the 2020 review (S4),
the 2025 EJOR survey (S5) and the 2023 CIE note (S6). The window identity is exact and computer-checked; the matrix
form is a hand derivation, checked only by inspection.

## Novelty
Novelty class (§10): literature identification (status record only; no new result claimed). The window and matrix
forms are routine rewritings that the specialists very likely know (S1's eqs. (2)-(5) are window-type formulas).

## Caveats and open questions
The most likely places for a 2023-2026 partial result (S4, S5, S6) are unread; they are owner tasks.

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04.

## Promotion
Not promoted.
