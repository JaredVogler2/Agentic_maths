# Red team 2026-10-03c: PS-L045 (Z^3 SAW connective constant, memory-16 bound)

Independent red-team agent; no project code imported. Code and outputs: `red_team/rt_2026-10-03c/`
(`rt_build.cpp`, `rt_brute.c`, `rt_d3k14.out`, `rt_d3k16.out`, `rt_d2k22.out`, `brute_vs_automaton.out`,
`closed_walk_check.txt`). Compute: about 0.3 CPU-hours, 2 cores, peak about 1.4 GB.

## Headline
The mathematics survives; the novelty does not. D. MacDonald, S. Joseph, D. L. Hunter, L. L. Moseley, N. Jan,
A. J. Guttmann, "Self-avoiding walks on the simple cubic lattice", J. Phys. A 33 (2000) 5973-5983,
doi:10.1088/0305-4470/33/34/303. Its abstract (Crossref/OpenAlex, 76 citations) says: "A new, improved rigorous
upper bound for the connective constant µ<4.7114 is obtained." 4.7114 < 4.7319 (F03), so pre-registered K1 is met.
Kim–Pinna 2025 and MathWorld both miss this paper. Caveat: I read only the abstract. The full text is paywalled, so the
method and rigour of 4.7114 come from the abstract; a human should read the paper.

## Verdicts
| # | claim | verdict | evidence |
|---|---|---|---|
| 1 | mu(Z^3) <= 79388253/2^24 = 4.7319086194 | SURVIVES as a mathematical statement; the "beats the published bound" framing is REFUTED (see 5) | Fresh builder (`rt_build.cpp`): trimmed-suffix state, but the trim index is the max over all j (no monotonicity assumed), a different canonical form (axis/sign relabelling by first appearance, not the minimum over 48 images), its own open-addressing hash and its own i128 CW certificate. Results: 12,994,574 orbits and 53,163,324 nonzeros (identical), power iteration 4.731908554500, own certificate P = 79388253 (identical), 0 bad rows, P-1 rejected. Superset argument 2(a)-(c) re-derived and correct (j+dist changes by 0 or +2 per step; the quotient lumping is valid because the forward count depends only on the orbit). |
| 2 | automaton counts exactly the walks with no loop of length <= k | SURVIVES (strengthened) | The project's check (OEIS to n<=16) only tests SAW counts, so it cannot detect over-pruning. Added checks: (a) definition-level brute-force DFS (`rt_brute.c`) equals the automaton for d=3, k=4,6,8,10 with n<=13 and d=2, k=8,12 with n<=22, which covers many walks with loops longer than k; (b) at k=16, f(17) = 473730252102 = A001412(17) and f(18) - c_18 = 3891176352 = A001413(9), the number of 18-step SAW cycles, exactly as theory requires. |
| 3 | 4.7386306999 <= mu(3,14) <= 4.7386308312 and PT's 4.7387 is mu(3,14) rounded up | SURVIVES | Own run (3,14): 759,774 orbits, 3,112,374 nonzeros, power 4.738630774932, own certificate P = 79501033 (4.7386308312). PT PDF re-read: Table 2, d=3, k=14 gives 4.7387. Own counts for k=4..12 match the project's (and PT to 4 decimals). |
| 4 | PT abstract 2.679192495 < mu(2,22) >= 2.6791925998 | SURVIVES (mine is float-level only) | Own (2,22) run: 11,778,632 orbits, 26,245,658 nonzeros, power iteration lo = hi = 2.679192649413, which exceeds 2.679192495 by 1.5e-7, far above double-precision error. I did not build my own certified lower bound; the project's certified lower bound stands. PT PDF confirmed: the abstract says "2.679192495", and Table 2 at k=22 gives 2.6792. Minor bibliographic point, unchanged. |
| 5 | no published rigorous Z^3 bound below 4.7387 exists | REFUTED | MacDonald et al. 2000 (above): rigorous mu < 4.7114. Found with a single web search for "upper bound connective constant simple cubic lattice". The abstract was confirmed through the Crossref and OpenAlex APIs. |

## Folder honesty
- The level-1 openness gate (F01) was wrong, so the GO decision and the level-3 signal were not justified by the
  evidence. The verification itself was careful; the literature audit missed a J. Phys. A abstract that states the
  number outright.
- "A second C++ implementation ... only checks the code" was correctly disclosed. This red team adds an independent
  canonicalisation and definition-level count checks beyond n = k+1.

## Corrections applied
- opportunity.json: status active -> parked; label CANDIDATE_CONSTRUCTION -> PRIOR_ART_COLLISION; ladder 3 -> 2;
  role secondary -> none; F01 and F03 labels -> PRIOR_ART_COLLISION with new summaries; next_gate rewritten.
- STATUS.md: header, prior-art banner, strongest prior art, signal withdrawn, next gate, level-history row 3 -> 2.
- README.md: status line, red-team note, F01/F03 rows.
- F01 and F03 FINDING.md: label changes and a red-team correction section (original text kept and marked).
- deep_dive.md §6 addendum (decision GO -> PARK); literature/sources.md S9; LOG.md entry.

## Not checked
- The rigour and method of MacDonald et al.'s 4.7114 (full text not read).
- Whether any bound after 2000 goes below 4.7114.
- The project's binary matrix files (outside the repo). I re-derived the matrix instead.
