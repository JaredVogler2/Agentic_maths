# F03 Bui's neighbourhood inequalities hold exactly for all n <= 18

Opportunity: PS-L048 · Date found: 2026-10-04 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Let N_T(n) be the number of pairs (P, t), P an n-cell fixed polyomino and t a translate of the neighbourhood type T
of Bui (arXiv:2511.00461v2; required cells inside P, crossed cells outside P). For every n <= 18:
(a) every inequality of Lemma 1 (6 types E,F,G,H,L,M), of Lemma 'full' (17 types C..Z) and of Thm 1 of
arXiv:2412.20143 holds (468 inequality instances, 0 violations, 184 of them equalities at n >= 2);
(b) A(n) <= G(n); (c) the splitting identities F=G+P, G=E+Q, H=D+S, T=X+V, R=Y+W hold exactly.
The exact counts N_T(n), n <= 18, are tabulated in `work/A2_enum/check_lemmas_n18.out`.

## Evidence
`work/A2_enum/redel_hist.c` (Redelmeier, 12-bit window histogram), `patterns.py` (types; cross-checked
programmatically against the TeX macros \myC..\myZ), `check_lemmas.py`, outputs `check_lemmas_n14.out`,
`check_lemmas_n18.out`.

## Verification
Second implementation with a different algorithm (`verification/indep_counts.py`: set-based growth + direct
pattern test, no bitmask window) agrees on all 20 sequences for n <= 12 (`indep_counts_n11.out`, `indep_counts_n12.out`).
For 13 <= n <= 18 the counts rest on one implementation plus the checks A(n) = OEIS, sum of histogram = n A(n),
and the five exact splitting identities (126 checks).

## Novelty
Novelty class: stronger verification of a published claim (finite range). Bui's lemmas are proved by hand; this is a
sanity check, not a proof.

## Caveats and open questions
Counts for n in 13..18 are single-implementation (correlated).

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. Private.

## Promotion
Not promoted (feeds F04).
