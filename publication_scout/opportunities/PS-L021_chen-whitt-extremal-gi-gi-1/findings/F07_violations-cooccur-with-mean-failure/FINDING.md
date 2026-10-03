# F07 Every transient k ≥ 2 violation found so far co-occurs with a mean (k = 1) violation on the same side

Opportunity: PS-L021 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
* In all five exact certificates (C1, C2, C3a, C3b, C4), the mean ordering E[W_n(F_u,G)] ≤ E[W_n(F,G)] ≤ E[W_n(F_0,G)]
  fails on the same side and at the same n as the certified k ≥ 2 violation (exact, `hypothesis_check.out`).
* In the 119 float-screened transient violations of the seed-3 screen (n ≤ 4, k = 2..4,
  `work/A1_exact_lindley/screen_all_seed3_n4.jsonl`), 0 are "pure" higher-moment violations. Every one has the mean
  violated on the same side (`pure_higher_moment_scan.out`, float).
* At n = ∞ this is a theorem (F05(ii)). For n < ∞ it is only a pattern.

## Evidence
Files in this folder. Scripts: `work/A4_hypothesis_match/hypothesis_check.py` and `pure_higher_moment_scan.py`.

## Verification
The certificate part is exact. The screen part is float re-evaluation, and the screen's selection is biased toward
large violations. A null over a finite random sample proves nothing beyond it.

## Novelty
Not a novelty claim. It records that the transient counterexamples also sit on top of known-type k = 1 failures. An
open question worth one targeted search: is there a transient instance with mean order intact but E[W_n^k] order
violated for some k ≥ 2? Such an instance would make the correction independent of the k = 1 story.

## Caveats and open questions
See above.

## Provenance
Agent session 2026-10-03 (PS-L021).

## Promotion
Not promoted.
