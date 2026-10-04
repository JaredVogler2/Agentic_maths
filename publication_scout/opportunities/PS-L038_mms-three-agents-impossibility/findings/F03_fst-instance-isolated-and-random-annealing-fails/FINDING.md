# F03 Negative pilot: FST instance is isolated; soft-max annealing finds nothing below 39/40 (m = 9-11)

Opportunity: PS-L038 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
(a) Exhaustively checked: 12 random single-entry mutations by ±1/±2 of the FST goods and chores instances
(6 each) all yield an instance with an exact MMS allocation (ratio exactly 1). (b) Observed, not exhaustive:
simulated annealing on a soft-max (K = 200-600) of the per-allocation worst ratio, from random starts at m = 9
(4 runs x 40 s, ~130k evaluations each), never produced any negative example (best ratio 1), i.e. it fails the
calibration of rediscovering a 1/40 gap; started from scaled FST instances padded with zero-valued items (goods
m = 10 x2, x3; m = 11 x2; chores m = 10, 11 x2; 90 CPU-s each, 34k-103k evaluations) it never improved on the seed
(39/40 resp. 44/43). No instance with ratio < 39/40 (goods) or > 44/43 (chores) was seen.

## Evidence
`verification/negative_controls.out`; `work/A1_soft_annealing/mms_sa.c`, `runs/calib_m9_goods.txt`,
`runs/sa_*.out`/`.log`; `work/SEARCH_LEDGER.md` rows R1-R2.

## Verification
(a) by the exact verifier `verification/mms_exact.py`. (b) is a heuristic search record; the reported best ratios are
exact integer fractions from the C evaluator, which reproduces both FST values (F02).

## Novelty
Novelty class (§10): none (negative pilot record; not a mathematical claim beyond (a)).

## Caveats and open questions
Local search over integer values is the wrong tool here: negative examples sit on thin sets where many tight
equalities hold simultaneously (FST: every agent's MMS bundles exactly 40, maximum valuation sums to 122), so a
single-entry move breaks them. Next attempts should enumerate combinatorial structures (MMS partitions plus tight
bundles) and solve an LP/MILP per structure, as FST did for m = 9.

## Provenance
Run claude/jolly-faraday-tnc5k0, 2026-10-03/04. Private.

## Promotion
Not promoted.

## Red-team note (2026-10-04)
Independent exhaustive scan (`red_team/rt_2026-10-03c/rt_verify.py`): all 3 x 9 x 4 = 108 single-entry ±1/±2 mutations
of each FST instance (216 in all) admit an MMS allocation, which strengthens (a). "Ratio exactly 1" does not generalise:
8 chores mutations (decreasing one entry by 2) give best ratio 42/43 < 1. The m = 10-11 seeds are 9-item instances padded
with zero-valued items, and every run ended at its seed, so no instance with 10 or more non-zero items was ever the best one found.
