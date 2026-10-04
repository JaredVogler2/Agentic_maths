# F03 Exhaustive: every integer O4 instance with β* ≤ 7 has C* ≤ ⌊4β*/3⌋ (so C*/β* ≤ 4/3), and the bound is attained

Opportunity: PS-L005 · Date found: 2026-10-04 · Label: `VERIFIED_FINITE_RESULT` (upgraded by red team 2026-10-04) · Track(s): P

## Claim
Let M(m, B) = max{C* : O_m‖Cmax instance with non-negative integer processing times, any number of jobs, β* = B}.
Computed: **M(4, B) = 1, 2, 4, 5, 6, 8, 9 for B = 1..7**, i.e. M(4, B) = ⌊4B/3⌋ for B ≤ 7. Hence no integer O4
instance with β* ≤ 7 has C*/β* > 4/3, and the ratio 4/3 is attained at B = 3 and 6 (3 and 8 extremal instances up to
machine permutation). The same computation for m = 3 gives M(3, B) = ⌊4B/3⌋ for B = 1..7, consistent with the
Sevastianov–Tchernykh theorem ρ(3) = 4/3. At B = 3 some extremal O4 instances use all four machines non-trivially,
e.g. P = [[0,0,1,2],[0,2,1,0],[1,1,0,1],[2,0,1,0]] (rows = machines, columns = jobs; every load and every job length
is 3; C* = 4).
Status: computationally certified for upper bounds instance by instance, but the completeness of the domain rests on
the reductions R1–R3 (short written proof in `work/A2_exhaustive/enumerate.py` docstring and `deep_dive.md` §3) and on
one enumeration implementation; hence `OBSERVED_PATTERN`, candidate for `VERIFIED_FINITE_RESULT` after an independent
re-implementation of the enumeration. This is a discretised statement: it says nothing about instances with
β* ≥ 8 or with non-integer data, and it does not bound ρ(4).

Counts (canonical instances, i.e. all loads = B, pairwise unmergeable jobs, up to machine permutation):
m = 4: B = 3: 58; B = 4: 641; B = 5: 8,326; B = 6: 63,825; B = 7: 548,440 (C* histogram 7: 506,936, 8: 41,460,
9: 44). m = 3: B = 3..7: 13, 55, 227, 743, 2,408.

## Evidence
`work/A2_exhaustive/enumerate.py`; results `work/A2_exhaustive/results/m{3,4}_B*.json` (each has counts, C*
histogram, the extremal instances and their CP-SAT re-verification). B = 7 run: 539 s, 27.5 M search nodes.

## Verification
* Every canonical instance: the DFS oracle's schedule is checked by the definition-level checker at the reported C*
  (548,440 schedules, 7,853,887 operations at B = 7), so C* ≤ reported value is certified for each instance.
* Every stored extremal instance: CP-SAT returns OPTIMAL with the same C* and INFEASIBLE at C* − 1 (two independent
  exact oracles agree on the lower bound); `all_maxima_verified: true` in every result file.
* Reduction cross-check without R1–R3 and without symmetry breaking (`work/A2_exhaustive/brute/brute.py`, CP-SAT
  oracle, all multisets of job vectors with loads ≤ B and β* = B): max C* agrees for (m, B) = (3, 2), (3, 3),
  (3, 4), (4, 2), (4, 3) (`brute/brute_output.txt`).
* Internal consistency: the canonical counts and histograms were identical across three versions of the
  enumerator (no symmetry pruning / first-vector pruning / sum-break pruning) for every (m, B) run with more than
  one version.
* m = 3 sanity: M(3, B) ≤ 4B/3 with equality at B = 3, 6, as the 1998 theorem requires.
* Correlated-verification caveat: one agent wrote the reductions, both oracles, the checker and the brute check.

## Novelty
Novelty class: new exact values (small, discretised). No published table of max C* over integer O4 instances was
found (F01 searches); the Novosibirsk group may have unpublished computations. Significance is low on its own
(an extra table, criterion-2 scale 1–3).

## Caveats and open questions
* The reductions R1–R3 need a red-team read (R2: merged-job split preserves feasibility; R3: adding a unit job can
  create mergeable pairs, handled by iterating; termination by total work ≤ mB).
* The integrality of optimal start times (semi-active schedules) is used by the DFS oracle.
* B ≥ 8 not computed (Python too slow; a C port should reach B = 8–9).

## Provenance
Agent run 2026-10-04, branch claude/jolly-faraday-7vsbpx. Reproduce:
`cd work/A2_exhaustive && python3 enumerate.py --m 4 --B 7 --out results/m4_B7.json` (≈ 9 min, 1 core).

## Promotion
Not promoted.

## Red team 2026-10-04
SURVIVES (`red_team/RED_TEAM_2026-10-04.md`). An independent C enumeration (`red_team/rt_enum.c`), which shares no
code with `work/`, reproduces every count and C* histogram for m = 3, 4 and B ≤ 7:
* different decomposition: big jobs plus at most one small job
* different canonical key: lexicographic max of the descending-sorted column codes
* different exact solver: time-indexed DFS
* its own checker
A reduction-free enumeration agrees on the maxima for (3,4), (3,5), (3,6), (4,3), (4,4). R1–R3 and the
first-job symmetry break were re-proved by hand. The label is upgraded to `VERIFIED_FINITE_RESULT` for the stated
domain (integer data, β* ≤ 7). Red-team extension, from my single implementation only: B = 8 gives 3,291,001
canonical instances with histogram {8: 3,044,380, 9: 245,955, 10: 666}, so M(4,8) = 10 = ⌊32/3⌋. B = 9 was not run.
