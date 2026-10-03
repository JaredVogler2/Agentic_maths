# F01 Exact evaluator and branch-and-bound reproduce Simon (1989), Chen (1997) and the JCGS K = 3 example; certified K = 3 grid

Opportunity: PS-L066 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
(a) The exact rational evaluator (`verification/exact_eval.py`, two implementations) reproduces the published
operating characteristics of Simon's (1989) optimal/minimax two-stage designs 0/9, 3/30; 0/15, 3/25 (p0 = 0.05,
p1 = 0.25) and 2/18, 6/35; 2/22, 6/33 (p0 = 0.10, p1 = 0.30), alpha = 0.05, beta = 0.10 (EN to 1 dp and PET1 to 3 dp
as tabulated in Qin et al. 2020, Table 1); Chen's (1997) three-stage optimum 0/8, 1/13, 2/19 (EN0 = 10.41) and minimax
0/12, 1/15, 2/16 (EN0 = 13.55) at (p0, p1, alpha, beta) = (0.05, 0.25, 0.05, 0.20) as quoted in NCSS PASS ch. 130;
and the JCGS (Chen et al. 2026, supplement S4) PSO example 1/10, 6/26, 11/43 at (0.2, 0.4, 0.1, 0.1),
EN0 = 23.8604 (exact 23.86038...).
(b) The branch-and-bound + exact decision (`work/A1_exact_bnb/`) returns exactly these designs as the certified
optimum / minimax: the four Simon designs (N_K <= 80) and, on the K = 3 grid p0 in {0.05, 0.1, ..., 0.7},
p1 = p0 + 0.2, (alpha, beta) in {(0.1, 0.1), (0.05, 0.2), (0.05, 0.1)}, both classes C and U (48 points x 2 types x
2 classes = 96 searches, all `certified`; optimal over N_3 <= 100, minimax over all N_3), Chen's two designs and the
JCGS S4 example (which is therefore the certified K = 3 optimum for N <= 100). Classes C and U gave identical answers
at all 48 K = 3 points. Computationally certified (finite search, exact arithmetic), agent-verified.

## Evidence
`verification/test_exact_eval.py` (+ `.out`), `work/A1_exact_bnb/simon_check.jsonl`, `results_K3_grid.jsonl`,
`run_k3_grid.sh`, `audit_p4.jsonl` (all 96 K = 3 and 4 Simon searches re-run with the P4-gap-free variant
`kstage_p4`: identical results, 0 near-boundary events).

## Verification
DP and path-enumeration evaluators agree exactly on 300 random designs; the unpruned integer brute force
(`verification/brute_force.py`) agrees with the B&B on optimum, minimax and tie sets in 6 small instances;
`verification/verify_results.py K3` re-evaluates all 96 certified K = 3 designs with an integer evaluator sharing no
code with the search, checks 1112 one-step mutants (none feasible and better), matches the published designs, and runs
5 negative controls (infeasible mutants, a tampered EN, an out-of-class design are rejected). All checks agent-written:
correlated evidence.

## Novelty
Reproduction of known results (Simon 1989, Chen 1997 via a secondary source). Novelty class (§10): rediscovery /
baseline reproduction (not counted). The K = 3 grid values other than the three published designs could not be
compared with Chen (1997) because the paper's tables were not accessible (Wiley paywall).

## Caveats and open questions
Chen (1997) values were seen only through PASS (two designs). The JCGS article reportedly found K = 3 designs better
than "traditional exhaustive search" results; the K = 3 certified grid here can adjudicate those once the main text or
Chen's tables are obtained.

## Provenance
Agent runs, 2026-10-03 (first session wrote the code; second session ran the P4 audit and the extended verifier).
Reproduce: `cd work/A1_exact_bnb && gcc -O2 -o kstage kstage.c -lm && ./run_k3_grid.sh &&
python3 ../../verification/verify_results.py K3`. Disclosure status: private.

## Promotion
Not promoted (baseline).
