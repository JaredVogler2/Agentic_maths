# F02 Certified grid: every tested optimum is dome-shaped (no counterexample found)

Opportunity: PS-L026 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` (scope below; one primary code base
for n >= 6) · Track(s): P

## Claim
For each of the following 584 instances, the objective F (model in `verification/SPEC.md`; weights and T are the exact
binary64 values stored in the JSON rows) has a unique global minimiser over x >= 0. That minimiser lies within about 5e-30 of the stored
(30-digit) midpoint (it was certified in a ball of radius 1e-40 around the unsaved 240-bit midpoint; red-team
correction 2026-10-03), and it is **dome-shaped**: there is no i < j with x_{i+1} < x_i and
x_{j+1} > x_j. The sign of every difference that matters is certified.

* V1 (waiting + idle; Pegden-Rosenshine / Hassin-Mendel p = 1 / Kuiper et al.): n = 3..15 and
  omega in {0.01, 0.02, 0.05, 0.1, 0.2, ..., 0.9, 0.95, 0.98, 0.99}: 195 instances
  (`work/A3_certify/cert_V1.jsonl`).
* V2 (waiting + idle + overtime): n = 3..10, wW = 1, wI in {0, 0.2, 1}, wO in {0.2, 1, 5, 25},
  T = tau n with tau in {0.6, 0.8, 1.0, 1.2}: 384 instances (`work/A3_certify/cert_V2.jsonl`). These include
  optima with t_n > T. On every certified box the sign of T - t_n is fixed.
* V1, large n: (n, omega) = (20, 0.5), (20, 0.05), (25, 0.5), (30, 0.9), (30, 0.02): 5 instances
  (`work/A4_large_n_plateau/plateau.jsonl`).

No zero gaps were active in any optimum. The smallest certified |x_{i+1} - x_i| is 1.6e-9 on the n <= 15 grid (omega = 0.01, in the plateau) and 1.5e-13
at (n, omega) = (30, 0.02). In every large-n instance the plateau is approached monotonically: the
differences are positive and decreasing, then negative, with no oscillation.

Status: computer-certified (arb ball arithmetic), finite. This is **not** a statement for all omega, all weights or all n.

## Evidence
* Certificate procedure: `work/A3_certify/certify.py`. Newton refinement at 240 bits gives the midpoint. Exact
  gradient and Hessian enclosures come from hyper-dual numbers over arb. The Krawczyk operator over the box lies in
  the box interior, which proves a unique stationary point. KKT holds on active coordinates (vacuous here). Pathwise
  convexity then makes that point the unique global minimiser. The dome test works on the ball enclosures, and every
  pair (i, j) is checked: 10,807 pairs in total.
* Float starting points: `work/A2_float_sweep/sweep_V1.jsonl`, `sweep_V2.jsonl` (L-BFGS-B, complex-step gradients).
  The float dome test agrees: 0 violations.

## Verification
* `verification/check_optima.py`: an independent symbolic closed form (sympy Lindley convolution) is used for every
  certified optimum with n <= 5 (V1) and n <= 4 (V2 with t_n < T). It checks a KKT residual < 1e-20, a
  positive-definite Hessian, and runs its own dome test. Negative controls: a 1e-6 perturbation and a wrong omega must
  fail KKT. Result: 120 optima checked, 0 failures, 165/165 negative controls rejected (`verification/check_optima.out`).
* `verification/negative_controls_certify.py`: 20 stored certificates re-certify; 20 midpoints perturbed by 1e-6 (no
  Newton) are rejected by the Krawczyk test.
* `verification/summarize_certs.py`: verdict counts, pairs checked, assertions.
* Limitation: for n >= 6 the certificate rests on one code base (chain.py + certify.py). Its objective is
  cross-checked against the symbolic form only for n <= 5. All checks were written by one AI agent in one session,
  so the evidence is correlated.

## Novelty
Searched: see `literature/SOURCES.md` and deep_dive.md Sec. 2. No source states a certified, or even KKT-checked,
optimum table for the dome question; the sources describe SQP or local-search optima (Hassin-Mendel "believed to be
optimal"). Kuiper-Kemper-Mandjes 2015 and Wang 1997 were not read in full.
Novelty class (§10): stronger or certified verification of a known claim (a folklore observation). This is a
**negative pilot** for the counterexample hunt.

## Caveats and open questions
* The weight grid is finite. A statement for all omega in [a, b] needs a parametric certificate (Krawczyk with omega
  as an interval and a Taylor model in omega). Plateau differences of order 1e-9 make naive interval subdivision
  impractical for n >= 10.
* The model is restricted to exponential services with no no-shows. Other service laws (scv != 1) and no-shows are
  not tested.

## Provenance
Discovery agent, run claude/jolly-faraday-hmxakl, 2026-10-03. Reproduce: `bash verification/run_all.sh` (checks
only). To regenerate: `python3 work/A2_float_sweep/sweep.py V1|V2`, then
`python3 work/A3_certify/certify.py work/A2_float_sweep/sweep_V1.jsonl out.jsonl`. Disclosure status: private.

## Promotion
Not promoted. On its own this is an extra table at most (significance 1).

## Red-team note (2026-10-03)
Independent re-verification (`red_team/RED_TEAM_REPORT_2026-10-03.md`, `red_team/rt_check_certs.py`). All 584 stored optima are
stationary for an independently coded objective (Lindley recursion on the waiting-time law), have a positive-definite Hessian
and are dome-shaped, with signs robust; the label stays. Wording corrections:
(a) "lies in a ball of radius 1e-40 around the stored midpoint" is false for the JSON-stored midpoints, which are rounded to about
30 digits. The minimiser is about 5e-30 from them. The 1e-40 ball refers to the unsaved 240-bit midpoint.
(b) "Dome" means weak unimodality. Under a strict "increasing then decreasing" reading, the F03 rows are not domes.
(c) The V2 grid has 283 distinct optima. In 151 rows t_n > T, the overtime term is affine and T does not matter. The field
`t_n_lt_T` is misnamed: it means that the sign of T - t_n is fixed on the box.
