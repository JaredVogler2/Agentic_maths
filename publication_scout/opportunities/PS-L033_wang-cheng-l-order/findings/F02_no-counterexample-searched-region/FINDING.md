# F02 No counterexample to the Wang–Cheng l-order conjecture in the adversarially searched region (n = 2..10)

Opportunity: PS-L033 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Empirical (float64 search, with ball-arithmetic disposal of every float positive), not a proof. In the infinitesimal
form of F01 (conjecture(n) iff W(lam, t) = max over basic l-vectors v of sum_i v_i a_i(lam, t) <= 0, with
a_i = d/dt d/dlam_i log f_lam(t), lam sorted, lam_1 = 1 by scaling), adversarial Nelder–Mead search found no point with
W > 0 that survives ball arithmetic, in the following region:
* A1 (search3.py): n = 2..10, consecutive gaps in [1e-3, e^5], t in [e^-9, e^5]; 2 seeds for n = 6..10, plus a run
  restricted to balanced basic vectors (n = 3..10); about 1.2–2.0 million objective evaluations per (n, seed).
* A1-wide (search4.py, continuation): n = 6, 7, 8, 10 (all basic vectors) and n = 6, 8 (balanced), gaps in
  [1e-7, e^8], t in [e^-12, e^8] with lam_1 t <= 300.
* A1b: multiple-outlier families lam = (1^k1, c^k2, (cd)^k3), n = 3..14, 18 x 18 x 40 grid in (c, d, t).
* A2: finite pairs (lam, mu = lam + sum of 1–3 random positive multiples of basic l-vectors), n = 6, 7, 8, 375,555
  pairs in total, d(t) = log f_lam(t) - log f_mu(t) on 3000-point grids.
The supremum of the scale-free ratio Omega found is negative and reproducible across seeds and boxes:
n = 6: -0.0686, 7: -0.0568, 8: -0.0480, 9: -0.0400, 10: -0.0339, always approached at a tie boundary (lam_2 = ... = lam_n
with v = (1,...,1), or lam_1 = lam_2 with v = (1,-1,0,...)). The 1/n-like decay of these values comes from the
|sum v| |a_1| term in the normaliser, not from W approaching 0 from below (the raw W at the optimum is about -0.97).

## Evidence
* Search logs and JSON results: `work/A1_infinitesimal_search/{run_all,run_bal,run_wide,cluster_scan}.log`,
  `results_*.jsonl`, `cluster_scan_results.json`; `work/A2_global_pairs/global_scan.log`, `results_n*.jsonl`.
* Region and dead ends: `work/SEARCH_LEDGER.md`.
* Four float positives appeared and were each disposed of (kill criterion 3): A1b +5.6e-17 / +6.6e-17 (n = 10..14;
  ties make v.a = 0 exactly), A2 relative drops 1.0e-6 / 1.4e-7 / 1.3e-7 (n = 6, 7, 8), A1-wide n = 10 Omega = +1.0
  (lam_2 - lam_1 = 3.8e-6, t = 1e-5; float cancellation), and a smoke-test value in the float64 underflow regime
  (lam_1 t = 372; that regime is excluded from scoring).

## Verification
* `verification/arb_certify_candidates.py` (python-flint arb, 256 bits; shares no code with work/: a_i from sympy
  differentiation of log f, basic l-vectors by brute force from the definition, exact tie handling): run log
  `verification/arb_certify_run.log`, report `verification/arb_certify_report.json`. Objects checked: 27 points (all
  A1b maxima n = 3..14, all A1/A1-wide best points for n = 6..8, the n = 10 float positive), each certified
  max over basic v (nonzero net coefficient) < 0, the rest exactly 0 by symmetry; 3 A2 worst pairs on both search
  grids: 2999/2999 increments of d certified positive on each grid, 0 negative.
* Negative controls (all pass): non-basic direction (1,-1,-1) at lam = (2,4,6), t = 1/8 gives certified v.a > 0;
  reversed direction (-1,1) at lam = (1,2), t = 1/8 gives v.a > 0; non-lr pairs (2,4,6)/(3,3,5) and (2,2)/(1,3) show
  certified decreases of d; positive control (Theorem 2.1 case) (2,4,6,8,10)/(3,5,7,7,9) shows none.
* `verification/verify_lr_pair.py cases_published.json`: 11/11 published and negative-control cases as expected
  (exact integer Wronskian, re-run 2026-10-03).
* Agent-only verification; the arb verifier and the search were written by agents in the same program (correlated).
  The arb checks certify only the listed points, not the region.

## Novelty
The source states (p.3) "Our computer simulations show that the conjecture should hold for n <= 10", method and region
undescribed. This finding is the same kind of evidence, documented and adversarial, for n <= 10 (and clustered
n <= 14). Novelty class (§10): stronger or certified verification of a known claim — but only as search evidence; it
is not a minimum publishable unit.

## Caveats and open questions
* A finite float search proves nothing about the region; the deep right tail lam_1 t > 300, gaps outside
  [1e-7, e^8], n = 9 in the wide run, and n > 10 outside clustered families were not searched.
* The optimum always sits on a tie boundary; a computer-assisted proof for n = 6 (A3) would need asymptotic lemmas at
  ties, t -> 0, t -> inf and widely separated gaps, where W -> 0 or the ratio degenerates.

## Provenance
Searches A1, A1b, A2: PS-L033 discovery agent, 2026-10-03 (branch claude/jolly-faraday-jywcwv). A1-wide and the arb
verifier: continuation agent, 2026-10-03. Reproduce the certification: `cd verification && python3
arb_certify_candidates.py` (about 100 s). Disclosure: private.

## Promotion
Not promoted (negative evidence; not a publishable unit on its own).
