# verify_T2-N06 — adversarial openness check + feasibility pilot

T2-N06 (shortest word containing every permutation of [n] as a subsequence, OEIS A062714; scout key OEIS-SUPERSEQ;
record in `SCOUTING/scout_oeis.md` § OEIS-SUPERSEQ).
Agent run started 2026-09-26 (resumed after a usage-limit interruption; no earlier T2-N06 files existed on disk, so this
run starts from scratch). Status of this file: IN PROGRESS (written incrementally; sections marked TODO are unfinished).

Claim labels follow Prompt2 §12/§13. Pilot code and data: `SCOUTING/pilots/T2-N06/`.

Definition used: a(n) = minimum length L of a word w in {1..n}^L such that every permutation of {1..n} occurs in w as a
(not necessarily contiguous) subsequence. Scout claims to test: a(1..9) = 1, 3, 7, 12, 19, 28, 39, 52, 66 known;
best published general upper bound ceil(n^2 - 7n/3 + 19/3) (Radomirovic 2012) = 83 at n = 10; no a(10) and no n = 10
word of length <= 82 known.

## Part 1 — hostile literature check (all sources accessed 2026-09-26)

TODO

## Part 2 — feasibility pilot

TODO

## Verdict

TODO
