# F03 This from-scratch minimax solver hits a memory wall far below the open cells (negative; implementation-specific)

Opportunity: PS-L007 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` (relabelled from `INFEASIBLE_WITH_CURRENT_RESOURCES` on 2026-10-03 after the red team) · Track(s): P

## Claim
Observed: our exact solver (memoised states, DFS offline feasibility, GS1 pruning only) needs 0.47M states / 0.8 s for
m = 3 at g = 14, 1.3M / 3 s at g = 16, 8.1M / 35 s at g = 19, and was stopped at g = 22 after 1.7 CPU-min with 2.9 GB
resident and growing; m = 4 at 19/14 needs 9.5M states / 40 s; m = 5 at 19/14, m = 4 at 30/22 and m = 6 at 15/11 all ran out of memory (5 GB cap) within 300 s,
although published codes do them in 10–18 s (Böhm–Simon Table 4; Lhomme et al. Table 2; on a 16 GB desktop for Lhomme et al.). The open cells require g ≥ 33 (m = 4, 5), g ≥ 11 at m ≥ 9 with far
larger m, or g ≥ 120 (m = 3), where the published specialised codes needed 1 h on a desktop (m = 8, 15/11) and 3.4 h on 109 MPI workers (m = 3, 112/82).
Scope (rescoped after the red team): this is a wall of **this solver**, not of the hardware. Without the competitors'
pruning ("good situations", sparse DP, pruned-state propagation) this particular implementation does not reach the open
cells on 2 cores / ~13 GB. The competitors' 15/11 results for m = 6, 7, 8 ran in 14 s, 1 min 52 s and 1 h on an Intel
Core i5-4690 desktop with 16 GB RAM (S2 §5; S14 §2.2), a machine comparable to this container; the 126 GB server is
Lieskovský's upper-bound machine (S3) and the 109-MPI-worker run is Böhm–Simon's m = 3 bound (S1). The competitors'
advantage is software (a decade of pruning/DP engineering), not hardware. State counts are implementation-specific: the
red team's independent solver needed 55k states for G(3, 14, 19) versus our 466k. Growth of our solver: 0.466M → 1.31M
(g 14 → 16) and 1.31M → 8.15M (g 16 → 19), i.e. about 1.7–1.8× per unit of granularity. Our 0.83 s for 19/14 at m = 3
is faster than Böhm–Simon's reported 2 s; it is slower only than Lhomme et al.'s code (< 0.1 s), and only that
comparison is meaningful. Observed, not proved.

## Evidence
`work/A1_minimax/runs.out`, `work/A1_minimax/runs2.out`, `work/SEARCH_LEDGER.md`.

## Verification
Timings are single runs on a shared container (no repetition); the scaling factor (~6–8× states per granularity step)
is an observation only (about 1.7–1.8× per unit of g; the earlier "6–8× per granularity step" referred to the uneven
14 → 16 → 19 steps). Red-team review: `red_team/RED_TEAM_2026-10-03.md` (issue F03, minor/major), applied.

## Novelty
Novelty class (§10): none (negative feasibility observation).

## Caveats and open questions
A re-implementation of the published prunings could close much of the gap, but would only re-create the competitors'
tools; it is not a comparative advantage. The label `INFEASIBLE_WITH_CURRENT_RESOURCES` was dropped because the
evidence shows the hardware is adequate in principle.

## Provenance
PS-L007 deep-dive agent, run claude/jolly-faraday-rc4neg, 2026-10-03. Disclosure status: private.

## Promotion
Not promoted.
