# PS-L066 independent replication of F02/F03 (A3), 2026-10-03

Role: independent replicator (agent), writing only to `work/A3_independent/` and `red_team/`. All code new.
Same model family as the A1 author, so this is **correlated evidence** (different code, partly different bounds,
same reading of the conventions). It is not an independent human or third-party check.

## Blindness
Read: `README.md`, `STATUS.md`, `deep_dive.md` (§1 conventions; §3 contains a prose summary of A1's pruning
rules P1–P5, which I also read), `findings/F01`, `F02`, `F03` (+ `corrections_table.md`). Not opened:
`work/A1_exact_bnb/kstage*.c`, `certify.py`, `run_batch.py`, anything under `verification/`. Data files used:
`work/A2_published_check/published_designs.json` (published designs; I re-evaluated each exactly myself) and,
**after** all A3 runs, `work/A1_exact_bnb/results_C.jsonl`, `results_K3_grid.jsonl`, `simon_check.jsonl` for the
comparison only.

## Method (details and proofs: `work/A3_independent/README.md`)
- Conventions as in F02 (class C: 0 <= R_1 <= n_1, 0 <= R_k − R_{k−1} <= n_k, n_k >= 1; stop iff X_k <= R_k; alpha <=
  alpha and power >= 1 − beta inclusive; optimal over N_K <= published N + 25 (K = 4, 5), <= 100 (K = 3), <= 80 (K = 2);
  minimax = smallest N_K with an exactly feasible design, every N_K from K upward checked, then min EN0).
- Search: pruned depth-first enumeration in C (`a3search.c`). It is a branch-and-bound-type enumeration (I found no
  exact ILP/DP formulation fast enough for K = 5), so the paradigm is the same as A1; what differs is the code and the
  EN lower bound: L1 Neyman–Pearson power bound on the running set extended to Ntop (same idea as A1's P5),
  **L2** a q_min bound (every later continuation set needs P1 >= 1 − beta, so its P0-mass is >= the NP minimum
  q_min; EN0 >= en + Q0 + q_min (N_req − N − 1)), **L3** N_req = smallest total at which the NP bound reaches 1 − beta
  (also restricts the last stage). No "smallest R_K only" rule: every final boundary in the weak window is recorded.
- Exactness: floats only generate candidates and prune, with 1e-9 slack in the conservative direction; the incumbent
  is updated only by robustly feasible designs (margin 1e-9) or seeded with the exactly verified published design.
  Every accept/reject, the optimum, ties and the comparison with the published design are decided in `exact.py`
  with integer lattice-path counts and Fractions (p parsed from its decimal string).
- Self-tests (`selftest.out`): exact evaluator = explicit 2^N enumeration on 60 random designs; 7 literature
  operating characteristics (Simon 1989 x4, Chen 1997 x2 via PASS, JCGS S4); **negative controls**: 100 perturbed
  published designs (final boundary moved until alpha or power is violated) all rejected; unpruned exhaustive
  search (pure Python, exact) vs a3search on 7 small instances x {optimal, minimax}: identical optimum, minimax N,
  exact EN0 and full tie sets (tie sets of size 15, 6, 3 included); 209,059 designs enumerated.

## Points checked
52 points with a certified A1 result (all searches completed, no timeouts; 3709 s total on one core, max 717 s):
- all **35 F03 rows** (K = 5: 4 minimax + 3 optimal; K = 4: 24 minimax + 4 optimal);
- 8 rows where A1 says the published design is the certified optimum (K = 4: 6, K = 5: 2);
- the 2 class-C rows of A1's P4-unaudited list not already among the F03 rows (K = 4 minimax (0.7, 0.05, 0.1),
  K = 4 optimal (0.5, 0.05, 0.1)); with these, **all 8 rows that A1's P4 audit did not cover are now re-derived**;
- K = 3: Chen (1997) optimal 0/8, 1/13, 2/19 and minimax 0/12, 1/15, 2/16 at (0.05, 0.25, 0.05, 0.2); JCGS S4 example
  1/10, 6/26, 11/43 at (0.2, 0.4, 0.1, 0.1) (optimal, N <= 100);
- K = 2: Simon (1989) optimal and minimax at (0.05, 0.25, 0.05, 0.1) and (0.1, 0.3, 0.05, 0.1).

## Results
- **Agreement: 52/52** — same N_K, EN0 equal as exact Fractions, and identical design/tie sets (the 22-design tie
  set at K = 5, p0 = 0.05 optimal included). No A3 tie set contained an extra R_K variant, so A1's P4 rule did not
  hide any tie at these points. Table: `work/A3_independent/comparison_vs_A1.md`.
- **F03 confirmed: 35/35** published PSO designs are strictly beaten, in exact arithmetic, by an exactly feasible
  class-C design (optimal rows: smaller exact EN0; minimax rows: same N_K and smaller exact EN0, except K = 5,
  p0 = 0.8 where N_K = 30 < 31 with 1/3, 7/10, 12/15, 17/20, 26/30). In every row the improving design found by A3 is
  the same as F03's certified design.
- Controls: in 8/8 published-optimal rows and all 7 K = 2/3 literature designs, A3 returns exactly the published
  design as the unique optimum (K = 5 p0 = 0.05: published design is one of 22 exact ties).
- All published designs checked (52) are exactly feasible.
- Minimax infeasibility: for every minimax row each N_K below the reported minimum was proved infeasible by the
  search with no weakly feasible candidate at all (no near-boundary cases needing an exact decision).
- Discrepancies: **none**.
- Not part of the 52: the 4 K = 5 rows A1 could not certify (minimax p0 = 0.3, 0.5; optimal p0 = 0.4, 0.5) are being
  attempted with a 2700 s per-call limit (`run_extra.log`); see the addendum below if present.

## Caveats
1. Correlated evidence: same model family; the L1 bound has the same idea as A1's P5 (read in deep_dive.md prose).
   Independence lies in code, bookkeeping (path counts, no P4-type shortcut, different EN bound) and the exact
   decision layer.
2. Shared conventions: both searches implement my/A1's reading of class C and the Nmax = published N + 25 range for
   optimal rows. If the JCGS main text (unread) imposes other restrictions, both are equally affected (kill
   criterion 2 remains open).
3. Pruning correctness rests on the written proofs plus empirical agreement with unpruned brute force at small sizes.

## Verdict on level 4 → 5
The STATUS "next gate (b)" (independent second search reproducing the certified optima on >= 20 points incl. all F03
rows) is **met**: 52 points, all 35 F03 rows, exact agreement everywhere; kill criterion 3 not triggered. I support
moving F02/F03 to ladder level 5 *as computationally certified finite results*, with the explicit caveat that the
replication is agent-made and model-correlated, and that kill criterion 2 (JCGS main-text restrictions) is still open
and governs whether F03 is a correction or "optimal under unstated restrictions".
