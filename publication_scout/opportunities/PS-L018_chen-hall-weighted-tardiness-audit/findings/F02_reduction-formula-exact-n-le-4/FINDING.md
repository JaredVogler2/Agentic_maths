# F02 Chen-Hall Proposition 2 / (29) and Theorem 1's threshold equivalence hold exactly for every graph on at most 4 vertices and for 52 random coefficient arrays

Opportunity: PS-L018 · Date found: 2026-10-04 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Build the instance of arXiv:2609.28751v1 Sec. 3.1 literally: eqs. (2)-(10), Table 3, N = 2n^2 jobs.
1. **Graphs.** For every graph G on n vertices with 2 <= n <= 4 (all 17 graphs of the networkx atlas, including the
   empty, disconnected and isolated-vertex graphs), the exact optimum equals
   K - (P/2) max_x sum_{a<b} Delta_ab |x_a - x_b|. That is (29) of Proposition 2, and it also equals the (32) form.
2. **Threshold.** Consequently (31) holds for every kappa = 1..|F|, 40 (graph, kappa) pairs in total: OPT <= K* iff
   maxcut(G) >= kappa.
3. **General coefficients.** Proposition 2's general form also holds for 40 random positive integer coefficient arrays on
   K_3 (entries in [1,60]) and 12 on K_4 (entries in [1,30]). Both sets include the all-ones and all-maximum arrays.
4. **Structural claims.** The following hold exactly for all of these instances, and also for every graph with n <= 6:
   - Lemma 1 margins (12), (17), (18), (15), and (19)-(20);
   - d_j >= r_j + P;
   - P even;
   - the reference schedule has cost exactly K.

How certain each part is:
- Item 1 for n <= 4 graphs is **computationally certified**. A feasible canonical schedule has exactly the claimed cost
  (definition-level checker), and an exact integer DP with UB = claimed - 1 proves that no cheaper schedule exists.
- The 52 random arrays rest on the DP's exact optimum (UB = K).

## Evidence
- Tables: `work/A1_reduction_audit/results/table_graphs_n{2,3,4}.jsonl`, `table_delta_n{3,4}.jsonl` and `SUMMARY.txt`.
- One-command re-check: `verification/verify_all.py` (V2), output in `verification/verify_all_output.txt`.
- Exact optima for n = 4, from the empty graph to K_4: 19731225712, 26416225154, ..., 53738408160.

## Verification
- Exact DP `dp_exact3.cpp`:
  - generic for 1|r_j,p_j=p|sum w_jT_j and uses none of the paper's lemmas;
  - Pareto dominance per job set; lower bounds LB1 (each job at its earliest completion) and LB2 (rearrangement over
    slots t+ip); exact Hungarian closure once all remaining jobs are released; __int128 arithmetic;
  - validated against brute-force permutation enumeration on 300 random instances, and UB = OPT-1 gives NONE on 239
    instances (V1, NC4).
- SCIP time-indexed MIP on the candidate grid {r_i + kP}: agrees on 69/69 instances. It is floating point, so it is
  solver-reported only.
- Exact LP-dual lower bound (rational, dual-feasible by construction): never exceeds the claimed value.
- Negative controls:
  - NC1 mutated schedules are rejected;
  - NC2 removing the "+1" B-release offset makes the exact optimum (118927176) differ from the formula (119063928), so the
    pipeline does detect a broken construction;
  - NC3 a perturbed formula is rejected.
- **Correlated-verification caveat:** the construction transcription `construct.py` is shared by every method. A
  transcription error in it that the paper does not contain would go undetected. Two different checkers
  (`construct.cost`, `verification/check_schedule.py`) re-evaluate schedules, but neither re-reads the paper. All code was
  written by one agent.

## Novelty
Novelty class (§10): stronger or certified verification of a published (preprint) claim. It does not prove the
claim; it confirms finitely many instances.

## Caveats and open questions
- n <= 4 is tiny. The normalization (Proposition 1) is exercised only on these instances.
- The DP at n = 5 hit the memory/time cap (`results/dp_n5_path_ubclaimed.txt`); see F03 for solver-reported n = 5, 6.

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04. Reproduce with `cd work/A1_reduction_audit && g++ -O2 -std=c++17 -o dp_exact3 dp_exact3.cpp && python3 run_table.py 4 exact`.

## Promotion
Not promoted. It supports the paper and has no standalone value.

## Red-team update (integrated 2026-10-04 by salvage run claude/jolly-faraday-yp0iq0)
The q88f9i red team re-certified all 69 rows independently (decision search with UB = V-1 empty and positive control
UB = V found). Scope correction: this verifies identity (29) only; Lemma 1's margin parameters are not exercised at
n <= 4 (mutation panel: Q without +1 or guard weight K still give OPT = formula). The V2 check here lacks a positive
control on the reduction instances (UB = value must return the value). See F06.
