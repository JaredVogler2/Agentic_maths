# F07 Rotation-poset counter (50x faster) and annealing at n = 11, 13 from the published instances

Opportunity: PS-L041 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
(a) Tool: `work/A5_rotation_poset/rp.c` counts stable matchings as ideals of the rotation poset (Gale-Shapley, one
maximal elimination chain, explicit type-1/type-2 precedences, ideal recursion along the chain order) and, as a
second algorithm in the same file, by a matching-level DFS that generates each ideal once along the chain order
without using the precedence relation. Both agree with the definition-level brute force on 908 instances
(`work/A5_rotation_poset/validate_rp.out`: 600 random n = 2..7 and 308 1-3-swap mutants of the 48/61/81/83/85/388
instances) and on every published and claimed instance (F01, F03, F04: 81, 83, 85, 365, 388, 1690, 7123, 27059, 268,
48, 61). Speed as an annealing score: about 15000 evaluations/s at n = 11 and 6000/s at n = 13 (the backtracking
counter of A1 did 300/s at n = 11).
(b) Observation (annealing, swap moves, score = #stable, log-scale Metropolis, T0 = 0.005 -> 2e-4, calibrated by
re-finding 388 from the Ong 365 instance in 400k moves):
* n = 11 from Ong 1690: seed 1111 -> 1733, seed 1112 -> 1790 (2M moves each). The 1790 instance has poset H(50;5,6)
  (the F06 helix), found independently of the F06 construction.
* n = 13 from Ong 7123: no improvement in 3.5 CPU-minutes (seed 1311, stopped by hand before its 1.5M-move schedule
  ended, so the cooling was incomplete; plus two earlier runs at too high T).
* From the F06 helix instances (n = 9: 1.5M moves; n = 11: 1.5M; n = 13: 240 s, cut by its timeout before the
  1M-move schedule finished): no improvement over 388 / 1790 /
  8048 (these are at least robust local optima for swap moves at these temperatures).
Negative for n = 13 annealing; the n = 13 gain came from structure (F06), not from search.

## Evidence
Logs and best files in `work/A5_rotation_poset/runs/` (hotT/ = discarded runs at T0 = 0.03, which wandered off;
cal/ = temperature calibration). Ledger: `work/SEARCH_LEDGER.md` (A5).

## Verification
The counters are validated as in (a); the claimed 1790 at n = 11 is recounted in F06 by counters not shared with the
search. The other values here are search outputs (no claim).

## Novelty
Method note only. Counting stable matchings via rotation-poset ideals is classical (Irving-Leather 1986,
Gusfield-Irving 1989; UNVERIFIED_FROM_MEMORY for exact theorem numbers). Novelty class: none claimed (tooling and
negative search result).

## Caveats and open questions
Short runs (minutes per seed); n = 13 annealing from 8048 with longer schedules or defect moves (cf. the 85 at
n = 7) is untried.

## Provenance
PS-L041 follow-up agent (Claude), 2026-10-03, run claude/jolly-faraday-hmxakl wave 2. Reproduce:
`cd work/A5_rotation_poset && gcc -O2 -o rp rp.c -lm && python3 validate_rp.py`. AI-core. Private.

## Promotion
Not promoted.
