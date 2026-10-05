# F02 Certified optimal and minimax four- and five-stage designs at 108 of the 112 JCGS Table S1/S2 points

Opportunity: PS-L066 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Design class C (Chen et al. 2026 JCGS parameterisation): cumulative sizes N_1 < ... < N_K, stage sizes n_k >= 1,
cumulative futility boundaries with 0 <= R_1 <= n_1 and 0 <= R_k − R_{k−1} <= n_k; stop after stage k if
cumulative responses <= R_k; reject H0 iff never stopped; constraints alpha(design) <= alpha and power >= 1 − beta
(inclusive, exact binomial). Points: Table S1 (K = 4; p0 = 0.05, 0.10, ..., 0.80, p1 = p0 + 0.15;
(alpha, beta) in {(0.1, 0.1), (0.05, 0.2), (0.05, 0.1)}) and Table S2 (K = 5; p0 in {0.05, 0.1, 0.2, 0.3, 0.4, 0.5,
0.7, 0.8}; (0.1, 0.1)); optimal and minimax: 112 searches.

Computationally certified (exact rational decision on a branch-and-bound candidate superset):
- **K = 4: all 96 searches certified.** Optimal = min EN0 over N_4 <= (published N_4) + 25; minimax = min N_4
  (no range restriction; every smaller N proved infeasible), then min EN0. The published PSO design is a certified
  optimum in 68/96 (44/48 optimal, 24/48 minimax) and strictly improvable in 28/96 (F03).
- **K = 5: 12 of 16 certified** (same conventions, five-stage). Published design certified optimal in 5/12, strictly
  improvable in 7/12 (F03). NOT certified (600 s per kstage call exceeded, `timeouts_C.jsonl`): minimax at
  p0 = 0.3 and 0.5, optimal at p0 = 0.4 and 0.5. (The two uncertified minimax entries are nevertheless shown
  non-minimax by F04.)
- No transcribed published design (112/112) violates alpha or power in exact arithmetic (no feasibility errata).

Per-row certified designs, exact EN0 (as reduced fractions), alpha, power, searched N range, node counts and run
times: `work/A1_exact_bnb/results_C.jsonl`; readable table `work/A1_exact_bnb/summary_C.md`.

## Evidence
`work/A1_exact_bnb/` (kstage.c, certify.py, run_batch.py; total search time 3911 s on one core, max 523 s per point);
validity argument for every pruning rule in `work/A1_exact_bnb/README.md` §2–§4; P4-tolerance audit
`audit_p4.jsonl`: 100/108 rows re-run with the gap-free variant, all identical (14 near-boundary events, none
consequential); the 8 slow rows not audited are certified modulo that gap (list in STATUS.md).

## Verification
- `verification/verify_results.py C`: integer-arithmetic evaluator sharing no code with the search re-checks all 108
  rows (278 design objects: certified designs incl. tie sets and published designs), exact EN0 equality with the
  recorded fraction, class membership, published EN0 >= certified EN0 (minimax: N first), and 2150 one-step mutants
  (none feasible and better); 5 negative controls must fail and do.
- `verification/compare_bruteforce.py`: unpruned exhaustive search agrees with the B&B (optimum, minimax, tie sets)
  on 6 small instances including K = 4 in both classes.
- Optimality itself rests on the B&B (no second independent search at these sizes yet): agent-written, correlated
  evidence. Level-5 gate: an independently written search (e.g. ILP or a second B&B) on a sample of points.

## Novelty
No published certified (exhaustive or bounded) K = 4 or 5 Simon-class optima found (`literature/LITERATURE_NOTES.md`,
searches 2026-10-03); the JCGS paper states exhaustive search is infeasible for three or more stages.
Novelty class (§10): new result (certified optima) / stronger or certified verification of a published claim (the 73
confirmed entries).

## Caveats and open questions
Optimal designs are certified only within N_K <= published N + 25 (per row `Nmax_searched`); minimax certificates
have no range caveat. The JCGS main text is now read. It formulates the unconstrained objective over all possible K-stage designs, treats stage-size/increment restrictions as optional, and explicitly permits degenerate designs; see `literature/MAIN_TEXT_AUDIT_2026-10-05.md`. Finite PSO search-window choices should still be distinguished from the global design class when discussing two F03 optimal rows with larger N than the printed design. Class U (no increment cap) not yet run for K >= 4. Biostatistical design
computation only; no clinical recommendation.

## Provenance
Agent runs 2026-10-03 (search code and first batch: first session; completion of the K = 4 batch, P4 audit,
verification: second session). Reproduce: see `README.md` "Reproduce". Disclosure status: private.

## Promotion
Not promoted.
