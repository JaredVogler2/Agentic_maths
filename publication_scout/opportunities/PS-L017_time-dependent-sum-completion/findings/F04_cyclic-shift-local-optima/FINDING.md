# F04 The cyclic-shift descent suggested in S1 Sec. 7 has non-optimal local optima

Opportunity: PS-L017 · Date found: 2026-10-04 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
S1 Sec. 7 suggests "sub-optimal algorithms for (P), which start with an initial V-shaped schedule a and applying
alternately the cyclic shifts a(q ← r) or a(q → r) generate new V-shaped schedules with lower and lower total
completion times". S1 makes no claim that such a descent is exact. We show exactly that it is not.

- **Example 1** (a = (10, ..., 2)). The schedule (10, 9, 8, 4, 2, 3, 5, 6, 7) has value 481,810, against the optimum
  473,945 (+1.66 %). No cyclic shift improves it: not the V-shape-preserving ones, and not any move of one job to
  another position. Example 1 has 10 such non-optimal local optima, all of them local for insertion moves; 2 are
  local even for all transpositions.
- **Example 4.** There are 82 non-optimal local optima (worst +2.18e-6), all of them insertion-local.
- **Random instances.** 297 of 300 uniform {2..99} instances (N = 6..18) have at least one non-optimal flip-local
  optimum, and so does every regular instance with N = 6..23.

## Evidence
- `verification/check_local_opt.py` → `check_local_opt_output.txt` (Python, exact, pdef only).
- `work/A1_exact_enum/venum.c`, fields nflip / nflip_bad. Outputs: `examples_out.txt`,
  `work/A2_structure/regular_flip.txt`, `s_u99.txt`.

## Verification
- The two implementations agree on the counts: Example 1 has 12 flip-local V-shapes, of which 2 are optimal; Example 4
  has 84, of which 2 are optimal. They also agree on the worst gaps.
- Negative controls: global optima are accepted as local in all three neighbourhoods; the monotone order is rejected.
- Agent-only check.

## Novelty
Novelty class (§10): new result (minor). We know of no published statement about this heuristic's exactness. It answers
an implicit question raised by S1's future-work paragraph. Atsmony-Mosheiov 2022 and the 2023 CIE note (unread) might
already report heuristic gaps.

## Caveats and open questions
- A descent with restarts, or one with larger neighbourhoods (double shifts), might still be exact on small n. That was
  not tested.
- The gaps are small on random instances (around 1e-6 relative). That is consistent with Atsmony-Mosheiov's report
  that a simple heuristic is "extremely accurate".

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04. Reproduce: `cd verification && python3 check_local_opt.py`.

## Promotion
Not promoted.
