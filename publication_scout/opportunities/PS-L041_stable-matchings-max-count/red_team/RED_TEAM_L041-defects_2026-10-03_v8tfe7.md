# RED TEAM report: L041-defects (F09 swap-schedule search), 2026-10-03, run v8tfe7

Target: `findings/F09_swap-schedule-search/` (M(9) >= 420, M(11) >= 1855, M(13) >= 9936, M(15) >= 37622; the boundary-gadget negative; the realisation pattern).
Stance: assume the claim is false and try to break it.

## Verdict: SURVIVES_WITH_FIXES
I found no error in the four counts or in the comparison with published values, and no prior work that already has these counts. The fixes below are about documentation and wording. None of them changes a number.

## Independent checks (new code, in `red_team/L041defects_v8tfe7/`)
1. **`rt_sat_count.py` / `.out`: SAT enumeration.** I encoded the problem as SAT: one partner per man and per woman, plus one stability clause per pair (m,w). I then listed every stable matching by adding blocking clauses one at a time, using two solvers (CaDiCaL 1.5.3 and Glucose 4). This approach shares no code or method with the lattice, rotation, DFS or brute-force counters. Each model was re-checked with a direct blocking-pair test, and the code asserts that no model appears twice.
   Results: n=9: **420**, n=11: **1855**, n=13: **9936**, n=15: **37622**. The two solvers gave the same sets. Each set is exactly the set in the matching `*_stable_matchings.txt` file. In total 49833 models were checked. The input check confirmed that every preference row is a permutation of 1..n and that each file has 2n rows.
2. **`rt_calib_ong.py` / `.out`: calibration against published instances.** I ran the same SAT counter on the published Ong et al. 2025 pair tables (OEIS A357271 linked file, saved in `literature/`). It gives 81, 365, 1690 and 7123 for n = 7, 9, 11, 13, matching the published values (4 instances). The parser did not handle the n=15 block, so that one was not calibrated.
3. **`rt_schedule.py` / `.out`: rebuilding instances from schedules.** I re-implemented the schedule-to-instance rule from FINDING.md. For all 4 schedules:
   - no couple is formed twice;
   - the rebuilt instance is identical to the instance file;
   - rotation counts are 33, 53, 73 and 91;
   - man-moves are 67/72, 106/110, 147/156 and 182/210, matching the stated figures.
   Because the abstract "ideal count" stored in each schedule equals the SAT count, all 4 instances also agree with the unproved realisation pattern. That pattern is still unproved.
4. **Published bests.** I re-read the saved Ong et al. file: lb(9)=365, lb(11)=1690, lb(13)=7123, lb(15)=27059 are as quoted. A357271 (rev. 23) gives 330, 1231, 6720, 25011.
   Sanity check against composition: products M(a)M(b) with a+b=n are well below the new values. For n=15 the largest product is 85*268 = 22780 < 37622, so the new counts are not trivial consequences of known smaller results.
5. **Run-log audit.** "420 in 16 of 24 runs" is confirmed: 14 of the 20 runs in `ALL_RUNS.log` (p3a/p3b), plus 2 of the 4 files `n9_p3_{5..8}.s3` (412, 420, 420, 400). "416 in 21/22 random runs" is confirmed from the `.sch` trailers. All 11 freeze runs end at 388 (n=9) or 1790 (n=11), as claimed.
6. **Literature.** I searched the web (2 searches) and the OEIS keyword search "stable matchings maximum". No source shows values above Ong et al. 2025 for n = 9, 11, 13 or 15. A357269 (exact values) stops at n=5. This search was short and does not settle novelty. I did not read Thurber 2002 or any Eilers unpublished material.

## Issues (itemised)
1. **(minor, documentation) The direction of 3-rotations is not stated.** In `schedule_*.txt`, the line "a b c" means a gets b's partner, b gets c's, and c gets a's. Read the other way round, the n=9 and n=13 schedules form a couple twice and do not rebuild the instance files. The direction should be written down in FINDING.md. This does not affect the instances, which are self-contained.
2. **(minor, provenance) `runs/ALL_RUNS.log` is incomplete.** It leaves out the n9_p3_5..8 runs and the n9_rand_1,2 runs, so 16/24 and 21/22 cannot be checked from the log alone. The `.s3`/`.sch` trailers cover the gap. The missing lines should be added to the log.
3. **(wording) The boundary-gadget negative is stated too strongly.** "Freezing as little as the middle third already blocks every improvement found" rests on 2-3 short annealing runs per setting, at n = 9 and 11 only. It shows only that this heuristic found nothing. It does not show that no helix-plus-gadget instance beats the helix. The `OBSERVED_PATTERN` label fits, but the sentence should say "in our runs". n = 13 and 15 were not tested.
4. **(wording) The "previous best of ours" comparisons are internal.** The +8% to +23% figures are against our own unpublished results (F04/F06). The comparison that matters for publication is against Ong et al. 2025: +15%, +9.8%, +39.5% and +39.0%. The summary's "+10%" for n=11 is really 9.8%.
5. **(caveat, kept) The realisation/DP rule is unproved.** It is only checked on 600 random cases plus these instances. The certified counts correctly do not depend on it.
6. **(caveat, kept) The checks are correlated.** All counters, mine included, come from one model family. The SAT check is independent in method (a generic solver, no stable-matching structure assumed), which is the most decorrelated check available here. A count by a human or with an outside tool such as the MiniZinc stable-marriage model would close this gap.
7. **(scope) Lower bounds only.** No optimality is claimed, and none should be. The n >= 11 results vary between runs.

## Bottom line
I counted all four instances with my own SAT enumerator, and the counts match exactly. The same counter reproduces the published Ong et al. values on 4 of their instances. On this evidence M(9) >= 420, M(11) >= 1855, M(13) >= 9936 and M(15) >= 37622 hold as computational lower bounds, and each improves the published bests in the OEIS A357271 linked file. The fixes are items 1 to 4.
