# A1 — exact branch-and-bound for K-stage single-arm futility designs

Files: `kstage.c` (search; float candidate generation), `kstage_p4.c` (audit variant, see §4), `certify.py`
(exact rational decision), `run_batch.py` (Table S1/S2 points of Chen et al. 2026), `run_k3_grid.sh` (K = 3 grid),
`audit_p4.py` (re-runs recorded searches with `kstage_p4`), `summarize.py`.
Results: `results_C.jsonl` (class C, Table S1/S2 points), `timeouts_C.jsonl` (points NOT certified),
`results_K3_grid.jsonl` (K = 3, p1 − p0 = 0.2, classes C and U), `simon_check.jsonl` (K = 2), `audit_p4.jsonl`.

## 1. Problem and notation

Design d = (N_1 < ... < N_K; R_1 <= ... <= R_K), cumulative sizes and boundaries; n_k = N_k − N_{k−1} >= 1.
X_k = cumulative responses after N_k patients, X ~ Bernoulli(p) sequence. Running set after stage k:
S_k = {X_j > R_j for all j <= k}. rej(p) = P_p(S_K); EN(p0) = sum_k n_k P_{p0}(S_{k−1}) (S_0 = everything).
Feasible iff rej(p0) <= alpha and rej(p1) >= 1 − beta (exact rationals). Class C adds R_1 <= n_1,
R_k − R_{k−1} <= n_k (the JCGS parameterisation); class U drops this. Optimal: min EN(p0) over feasible designs with
N_K <= Nmax. Minimax: min N_K, then min EN(p0).

The search is a depth-first enumeration of (n_1, R_1, n_2, R_2, ...). At a node after stage k it holds the running
sub-distributions f0, f1 of X_k restricted to S_k (in double precision), c0 = P_{p0}(S_k), c1 = P_{p1}(S_k), and
en_k = sum_{j<=k} n_j P_{p0}(S_{j−1}).

## 2. Validity of every pruning rule (exact arithmetic; float slack in §3)

Let D be any feasible completion of the current partial design (same first k stages and boundaries).

- **P1 (power).** rej_D(p1) = P_{p1}(S_K) <= P_{p1}(S_k) = c1 since S_K ⊂ S_k. If c1 < 1 − beta no completion is
  feasible. For fixed n_k, S_k shrinks as R_k grows, so c1 is non-increasing in R_k: breaking the R_k loop is valid.
- **P2 (EN lower bound).** EN_D = en_k + sum_{j>k} n_j P_{p0}(S_{j−1}) >= en_k + n_{k+1} P_{p0}(S_k) >= en_k + c0
  (n_{k+1} >= 1, other terms >= 0). Any completion with EN_D > current incumbent bound cannot enter the top-M list,
  so that R_k is skipped; because c0 decreases as R_k grows, larger R_k may pass, so the code uses `continue`,
  not `break`. In the stage-size loop, en_k = en_{k−1} + n_k P_{p0}(S_{k−1})
  is strictly increasing in n_k, so `en_k > bound` justifies breaking the n_k loop.
  (An earlier draft used en_k + (K − k)·c0, which is INVALID because later stages are reached with probability
  < c0; it was replaced before any result was recorded — see `../SEARCH_LEDGER.md`.)
- **P3 (final stage).** EN = en_{K−1} + m·c0 with m = n_K, increasing in m: break.
- **P4 (final boundary).** For fixed N_K, rej(p0) and rej(p1) are both non-increasing in R_K and EN does not depend
  on R_K. Among the R_K with rej(p0) <= alpha, the smallest one has the largest power, so it is feasible iff any
  is; recording only it loses no optimal EN value (tie sets are complete only up to the choice of R_K). The float
  version of this rule has a tolerance gap, closed in §4.
- **P5 (Neyman–Pearson bound on reachable power).** Fix the partial design through stage k and Nhi (= Nmax, or the
  fixed N in a minimax scan). Every completion D with N_K <= Nhi rejects H0 on an event A_D ⊂ S_k that is a
  function of the first Nhi Bernoulli outcomes (outcomes beyond N_K are ignored, so A_D is also such an event).
  Thus rej_D(p) = E_p[φ_D] for a test φ_D supported on S_k with E_{p0} φ_D <= alpha. The likelihood ratio of a
  full outcome sequence of length Nhi is (p1/p0)^T ((1−p1)/(1−p0))^{Nhi−T}, increasing in the total T. By the
  Neyman–Pearson lemma, the most powerful (randomised) test of size <= alpha among tests vanishing off S_k rejects
  for the largest T within S_k; its power, computed from the sub-distributions g0, g1 of T on S_k (g1/g0 equals the
  likelihood ratio at each T because every sequence with total T has the same ratio), is an upper bound on
  rej_D(p1) for every D. If this bound < 1 − beta, no completion is feasible. As R_k increases S_k shrinks, the
  class of admissible tests shrinks, and the bound cannot increase: breaking the R_k loop is valid.
- **Bound / incumbent.** The search keeps the M best (by float EN) float-feasible designs. A subtree is pruned only
  when its lower bound exceeds the current M-th best EN + 1e-9, or a supplied UB (the exact EN of the published
  design + 1e-6; the published design is exactly feasible, in class C ⊂ U, and has N_K <= Nmax, so the optimum is
  <= UB). The M-th best value only decreases over time, so every pruned design has EN above the final M-th value.
- **Exact decision (`certify.py`).** Candidates are scanned in float-EN order; the first exactly feasible one fixes
  `first`; all candidates with float EN <= first + 1e-7 are evaluated exactly and the minimum exact EN wins. The
  answer is certified iff the list was not truncated at that level (fewer than M candidates, or the M-th float EN
  > first + 1e-7); otherwise M is multiplied by 4 and the search repeated. Any exactly feasible design not in the
  list was pruned or evicted with float EN > the final M-th value > first + 1e-7, hence exact EN > the winner's.
  Minimax: N is scanned upward; "infeasible at N" is concluded only when the list is not full (then the incumbent
  bound was never active and only feasibility-valid rules P1, P5 pruned).

## 3. Floating-point slack

All constraint tests are permissive: alpha <= a + 1e-9, power >= 1 − b − 1e-9, NP bound inflated by
(1 + 1e-12) + 1e-12, EN bounds compared with +1e-9. Double-precision errors in these quantities are below 1e-12 for
N <= 400 (sums of at most a few hundred non-negative terms <= 1), so no exactly feasible design is discarded by a
feasibility rule and no exact optimum is pruned by a bound rule. Exact rational re-evaluation decides everything
that is reported.

## 4. The P4 tolerance gap and its audit (found 2026-10-03)

Because the float rule records the smallest R_K with float alpha <= a + 1e-9, a design whose exact alpha lies in
(a, a + 1e-9] would be recorded instead of the exactly feasible design R_K + 1 with the same EN; `certify.py` would
then reject it and could miss the R_K + 1 design. `kstage_p4.c` (identical otherwise) also records R_K + 1, R_K + 2,
... while the float alpha stays above a − 1e-10, and counts such events (`near=`). `audit_p4.py` re-runs recorded
searches with it and asserts identical status, exact EN, N and design set. Results (`audit_p4.jsonl`, `audit_p4_C.log`): all 4
Simon rows, all 96 K = 3 rows and 100/108 class-C rows audited, all identical; 14 near-boundary events in 7 rows, none
changed a result. The 8 unaudited class-C rows are listed in `../../STATUS.md`. Rows not audited remain certified only modulo this (very unlikely: it needs an exact
alpha within 1e-9 above the level) gap and are flagged as such.

## 5. Cross-checks

- `simon_check.jsonl`: Simon (1989) optimal and minimax designs at (0.05, 0.25) and (0.10, 0.30), alpha 0.05,
  beta 0.1, reproduced as certified optima.
- `results_K3_grid.jsonl`: reproduces Chen (1997) via PASS (0/8, 1/13, 2/19 and 0/12, 1/15, 2/16) and the JCGS S4
  PSO example (1/10, 6/26, 11/43, which is the certified optimum for N <= 100).
- `../../verification/compare_bruteforce.py`: unpruned exhaustive integer-arithmetic search agrees on optimum,
  minimax and full tie sets in 6 small instances (K = 2, 3, 4; both classes).
- `../../verification/verify_results.py C` / `K3`: independent integer re-evaluation of every certified design and
  local-mutation negative controls.
