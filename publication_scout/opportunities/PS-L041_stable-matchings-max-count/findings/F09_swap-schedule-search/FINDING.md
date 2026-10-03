# F09 Swap-schedule search: 420 (n = 9), 1855 (n = 11), 9936 (n = 13), 37622 (n = 15); boundary gadgets on the helix give nothing

Opportunity: PS-L041 · Date found: 2026-10-03 · Label: `CANDIDATE_CONSTRUCTION` (instances) + `OBSERVED_PATTERN`
(boundary-gadget negative, realisation pattern) · Track(s): P

## Claim
Explicit stable-marriage instances (complete strict lists, standard model) with exactly

| n | 9 | 11 | 13 | 15 |
|---|---|---|---|---|
| #stable matchings (this finding) | **420** | **1855** | **9936** | **37622** |
| previous best of ours (F04 / F06 helix) | 388 | 1790 | 8048 | 35525 |
| best published (Ong et al. 2025 file) | 365 | 1690 | 7123 | 27059 |

Files: `instance_n9_420.txt`, `instance_n11_1855.txt`, `instance_n13_9936.txt`, `instance_n15_37622.txt` (format
as in F03/F06: n, men's lists, women's lists, 1-based, best first), full lists of their stable matchings
(`*_stable_matchings.txt`), and the swap schedules that generate them (`schedule_*.txt`: line 1 "n L", then L
rotations "a b c", 0-based men, c = -1 for a 2-rotation). So M(9) >= 420, M(11) >= 1855, M(13) >= 9936,
M(15) >= 37622 (lower bounds only; computationally certified counts).

## How (the new idea)
1. **The 85 decoded.** The order-7 85 (F03) has 20 rotations, all of size 2. Read as a *swap schedule* (from
   M0 = identity, each rotation exchanges the partners of two men), its men make 5,6,6,6,5,6,6 moves (40 of the
   possible 42 = n(n-1) "man-moves"), whereas the helix H(18;3,4) uses 36 (6,5,6,5,6,4,4: two lag-4 men stop after
   4 moves, 6 couples unused). Level structure (`work/A8_boundary_defects/levels_cmp.out`): the helix is a width-3
   braid of 6 levels of 3 rotations, each rotation covering 2 of the 3 rotations of the "previous" layer. The 85 has
   7 levels of sizes 3,3,**2**,3,3,3,3: levels 1-2 coincide with the helix; at level 3 the rotation that would cover
   {2a, 2c} (helix rotation m3-m7) is missing, so 2c (m5-m7) stays open and is covered only at levels 4 and 5 (by
   4b = m7-m2 and 5c = m4-m5; long covers spanning 2 and 3 levels); from level 4 on the braid continues with a phase
   shift, which leaves room for 2 extra rotations at the top (20 vs 18) that use 4 of the helix's 6 unused couples.
   So the defect is a "slip" of one strand in the braid near the bottom, not a local gadget at the top or bottom.
2. **Exact reformulation (pattern, see caveat).** For a swap schedule with no couple formed twice (rotations of
   size 2 or 3), the *canonical realisation* (man: partners in order of formation, then the other women by index;
   woman: partners in reverse order, then the other men by index; the rule of F06) has rotation poset = union of the
   men's chains (type-1 precedences only), and its number of stable matchings equals the number of "stopping
   patterns": a DP over time with state = set of stopped men (a rotation is in the ideal iff none of its men has
   stopped; otherwise all its men stop). Checked by rp.c (both of its algorithms) on 600 random maximal schedules
   n = 4..7 (300 with 2-rotations only, 300 with 2- and 3-rotations): 600/600 agree in R and count
   (`test_realise.out`, `test_realise3.out`), and on the 85, the helices n = 7..13 and every instance here.
   This turns the search into a pure combinatorial problem over schedules (no preference lists).
3. **Search.** Simulated annealing over schedules (`sa.c`: 2-rotations; `sa3.c`: also 3-cycles, env P3),
   moves = change / insert / delete / relocate a rotation, score = log(ideal count) from the DP. Re-finds 85 at n = 7
   from random starts in seconds (3 of 4 seeds) and 416 at n = 9 in 21 of 22 random-start runs; with 3-cycles, 420 at
   n = 9 (16 of 24 runs; 33 rotations: 32 of size 2 and one of size 3). n = 11: 1855 (53 rotations), n = 13: 9936
   (73 rotations, one of size 3), n = 15: 37622 (91 rotations), all from runs of 20M-60M moves (1-5 min each); all
   run logs in `work/A8_boundary_defects/runs/ALL_RUNS.log`. Results are rugged across seeds at n >= 11 (n = 11
   random starts: 1698-1855), so these are not claimed optimal for the schedule space.
4. **Boundary gadgets on the helix (the requested idea): negative.** The same annealer with a frozen helix middle
   (rotations kept fixed and undeletable; insertions anywhere allowed) never beat the helix: n = 9 frozen [6,26):
   388 (3 seeds), frozen [11,21): 388 (2); n = 11 frozen [8,42): 1790 (3), frozen [17,33): 1790 (3), 10M-20M moves
   each. The improved instances are not helix-plus-gadget: their posets have width 4 at n = 9 and contain "doubled"
   rotations (two rotations with the same cover set, i.e. 4-man M(4)-like blocks), and they use more couples
   (man-moves: n = 9 67 of 72 vs helix 64; n = 11 106 of 110 vs 100; n = 13 147 of 156 vs 144). Freezing as little
   as the middle third of the helix already blocks every improvement found.

## Evidence
`work/A8_boundary_defects/`: `parse_poset.py` (+ `parse_poset.out`: chains, move counts, Hasse), `levels_cmp.py`
(+ `.out`), `sched.py` (trajectory, DP, canonical realisation, rp round trip; `sched_roundtrip.out`), `sa.c`,
`sa3.c`, `batch*.sh`, `runs/` (schedules and logs), `inst/`, `save_inst.py`, `realise_file.py`.

## Verification
`python3 verification/check_f09.py` (output `verification/check_f09.out`, PASS): checked 4 instances; for each,
(1) the lattice counter `verification/smp.py` with every one of the 49833 listed matchings re-tested by an inline
O(n^2) blocking-pair test, (2) the red team's DFS counter `red_team/rt_count.py`, (3) the red team's C brute force
over all n! matchings `red_team/rt_brute.c` for n = 9 and 11 (362880 and 39916800 matchings checked). All agree
with the claims (420, 1855, 9936, 37622). Negative controls: 40 single-swap mutants (lattice == DFS on all 40; all
40 change the count); 800 random non-listed matchings rejected. Also `rp.c` (search-side counter, two algorithms)
agrees. None of the verification counters is the search code (sa*.c, sched.py DP). Correlated caveat: all counters
were written by agents of one model family.

## Novelty
§12 check, 2026-10-03 (short): OEIS searches "16,85,420", "85,420,1855", "420,1855,9936", "1855,9936",
"stable matchings 9936": no match (saved in `literature/openness_2026-10-03_F09/`); arXiv API query
abs:"stable matchings" AND abs:"maximum number" (newest first): nothing relevant after 2017 except an unrelated
2026 almost-stable paper (saved). The F06 openness checks (A357271 rev. 23, Ong et al. 2025 file) give the
published bests in the table. Not checked: Thurber 2002 full text, Eilers' unpublished work. Encoding instances by
2-rotation schedules is probably close to classical constructions (Irving-Leather 1986; Gusfield-Irving 1989:
UNVERIFIED_FROM_MEMORY); the specific counts appear new. Novelty class: improved lower bounds (small, incremental:
+8%, +3.6%, +23%, +6% over our own previous bests; +15%, +10%, +39%, +39% over published).

## Caveats and open questions
* Lower bounds only. The realisation pattern (item 2) is checked, not proved; the claimed counts do not depend on
  it (each instance is counted directly).
* n = 17 (published 200832 vs helix 154684) and even orders (n = 8, 10, 12: 268, 1000, 6472) were not tried.
* The n >= 11 values come from few short runs and are likely improvable with more compute; n = 9 looks saturated
  for this space (420 in 16/24 runs, never more).
* A red-team recount and an uncorrelated check are the next gate. Any OEIS update is a public action for the owner
  (§3.4).

## Provenance
PS-L041 research agent (Claude), 2026-10-03, Daily Discovery workflow run. Reproduce: `cd work/A8_boundary_defects
&& gcc -O2 -o sa sa.c -lm && gcc -O2 -o sa3 sa3.c -lm`; e.g. `P3=0.1 ./sa3 9 6 10000000 0.05 0.001 out.s3 -`
(gives 420); then `python3 realise_file.py out.s3`. AI-core. Private.

## Promotion
Not promoted.
