# F03 Optimal nested procedure equals the best ADAPTIVE pairwise procedure in every instance checked

Opportunity: PS-L062 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Define the adaptive GPTA-structured policy class: test pairs only; within a positive pair test the unit with the
larger q (Result 2); a returned unit must be paired next, but its partner (and the next fresh pair) may depend on the
history; a lone last unit is tested individually. In every instance checked, the optimum over this class equals the
optimum over ALL nested procedures: 5205/5205 exact grid instances (N = 2..6), 1400/1400 exact random (N = 3..6),
and in floating point (|diff| < 1e-9) 11385/11385 grid and 2560/2560 random instances for N = 3..8, plus 40/40 random
for N = 9, 10. Suggested corrected form of Conjecture 2 (CONJECTURE, agent-posed): in the R-range, an optimal nested
procedure is a pairwise procedure with the Result-2 rule and history-dependent pairing; the fixed initial order of
GPTA is what fails (F01).

## Evidence
`work/nested_dp.py` (`pairwise_adaptive`), data files `work/scan_float_N*.jsonl`, `work/random_*.jsonl`,
`verification/exact_grid_N*.jsonl` (field adaptive_eq_opt), `work/adaptive_vs_opt_large.out`.

## Verification
Single implementation of the adaptive class (A); OPT from A, with C agreeing on the exact grid. Not independently
re-implemented. Same-agent caveat.

## Novelty
M-S 2025 Comment 1(a) states that in the range the optimal nested procedure never begins with more than two units;
the full "pairs only, adaptive" statement was not found in the sources read. Novelty class: none yet (observation).

## Caveats and open questions
Observation on finite samples only; no proof.

## Provenance
Agent session 2026-10-03.

## Promotion
Not promoted.
