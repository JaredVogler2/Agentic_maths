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
F04: certified λ ≤ 4.4980 (N = 18 exact initial terms in Bui's 17-type system); F06: λ ≤ 4.4922 (N = 20); both
conditional on Bui's Lemma 'full' (unrefereed hand proof, checked for n ≤ 20). Red team RT01: SURVIVES_WITH_CORRECTIONS
(argument re-derived, counts n ≤ 18 reproduced by a second enumerator, checker bug C1 fixed, 11/11 negative controls).
Prior art: Bui 4.5238 (preprint), Barequet–Shalah 4.5252 (refereed).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | OPEN_CONFIRMED_AS_OF_20261004 | best published bound found is 4.5238 (Bui v2); competition HIGH (Bui) |
| F02 | REPRODUCED_BASELINE | 2+2√2, 4.63, 4.5238 reproduced exactly; A001168 n ≤ 18 reproduced |
| F03 | VERIFIED_FINITE_RESULT | Bui's inequalities hold for all n ≤ 18 (468 instances) |
| F04 | PROOF_DRAFT | exact initial terms (N = 18) certify λ ≤ 4.4980 (conditional on Bui's lemma) |
| F05 | OBSERVED_PATTERN | bound still falls ~0.003 per extra exact term (confirmed at N = 19, 20) |
| F06 | PROOF_DRAFT | N = 20 exact initial terms certify λ ≤ 4.4922 (conditional on Bui's lemma) |

## Next gate
Line-by-line read of Bui's Lemma 'full' appendix; second-algorithm counts for n = 19, 20; N ≥ 22 and a certificate
≤ 4.487 (falsifiable, see STATUS.md).
