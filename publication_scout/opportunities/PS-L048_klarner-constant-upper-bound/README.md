# PS-L048 Klarner's constant: rigorous upper bound below 4.5238

**Status:** active · **Track(s):** P · **Ladder level:** 3 · **Label:** `PROOF_DRAFT` · **Portfolio role:** secondary (recommended)

## The question
Lower the rigorous upper bound on Klarner's constant λ (growth constant of fixed polyominoes, estimated ≈ 4.0626),
currently 4.5238 (Bui, arXiv:2511.00461v2, May 2026), with an exactly checkable certificate.

## Why it matters
λ is a classical constant of enumerative combinatorics / statistical physics; the upper bound moved only from
4.6496 (1973) to 4.5252 (2019/2022) to 4.5238 (2026).

## Why an agent can win here (§5)
Bui's dominating recurrences start from n = 1; feeding them exact occurrence counts (pure enumeration) lowers the
threshold while keeping a seconds-checkable rational certificate. See `lead.md`.

## Where things stand
F04: certified λ ≤ 4.4980 (N = 18 exact initial terms in Bui's 17-type system), conditional on Bui's Lemma 'full';
independent exact checker + 9/9 negative controls. Prior art: Bui 4.5238, Barequet–Shalah 4.5252.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | OPEN_CONFIRMED_AS_OF_20261004 | best published bound found is 4.5238 (Bui v2); competition HIGH (Bui) |
| F02 | REPRODUCED_BASELINE | 2+2√2, 4.63, 4.5238 reproduced exactly; A001168 n ≤ 18 reproduced |
| F03 | VERIFIED_FINITE_RESULT | Bui's inequalities hold for all n ≤ 18 (468 instances) |
| F04 | PROOF_DRAFT | exact initial terms (N = 18) certify λ ≤ 4.4980 (conditional on Bui's lemma) |
| F05 | OBSERVED_PATTERN | bound still falls ~0.003 per extra exact term at N = 18 |

## Next gate
Red team F04, independent counts for n = 13..18, then N ≥ 20 counts (TM counter) aiming at a certificate ≤ 4.49.
