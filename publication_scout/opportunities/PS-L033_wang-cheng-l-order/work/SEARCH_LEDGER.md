# PS-L033 search ledger

All searches are float64 search-side screens (they can only find candidates; they prove nothing). Any candidate must
pass `verification/verify_lr_pair.py` (exact, finite pairs) or `verification/arb_certify_candidates.py` (ball
arithmetic, infinitesimal form) before it is reported. Normalisation everywhere: lam_1 = 1 (scale invariance).

## Objective used by A1
F01: conjecture(n) iff W(lam, t) = max_{basic v} sum_i v_i a_i(lam, t) <= 0 for all sorted lam > 0, t > 0, where
a_i = d/dt d/dlam_i log f_lam(t). Search objective Omega = max_v (v.a) / D_v with
D_v = sum_{v_i != 0} |a_i - a_1| + |sum v| |a_1| (scale-free, Omega > 0 iff W > 0).

## Runs (all 2026-10-03, single core, sequential)

| id | script | n | box | budget | result |
|---|---|---|---|---|---|
| A1-s11 | `A1_infinitesimal_search/search3.py n 11 150` | 2..10 | gaps [1e-3, e^5], t in [e^-9, e^5] | 150 s each | best Omega < 0 for every n (n=6: -0.0686, n=10: -0.0339); 0 positive grid hits |
| A1-s12 | `search3.py n 12 150` | 6..10 | same | 150 s each | identical optima to 4 digits (reproducible across seeds) |
| A1-bal | `search3.py n 21 100 balanced` (only basic vectors with sum v = 0) | 3..10 | same | 100 s each | best Omega <= -0.086; 0 positive |
| A1b | `cluster_scan.py 14` (multiple-outlier lam = (1^k1, c^k2, (cd)^k3), 18x18 grid c, d in [1.01, 60], 40 t in [1e-2, 30]) | 3..14 | grid | 900 s cap | max W/sum|a| = 0 (n=4..9) and +5.6e-17 / +6.6e-17 (n=10..14): see "float positives" below |
| A2 | `A2_global_pairs/global_scan.py n 31 100` (random sorted lam, mu = lam + sum c_k v_k, 1..3 random basic vectors; d(t) = log f_lam - log f_mu on 3000-pt grid) | 6, 7, 8 | lognormal lam (sigma 0.3/1/2) | 100 s each | 142038 / 120371 / 113146 pairs; worst relative drop 1.0e-6 / 1.4e-7 / 1.3e-7: see "float positives" below |
| A1-wide | `search4.py n 41 200 all 1e-7 8` (continuation run; wider gap box, t in [e^-12, e^8], points with lam_1 t > 300 not scored because S^2 underflows in float64) | 6, 7, 8, 10 | gaps [1e-7, e^8] | 200 s each | best Omega n=6: -0.06858, n=7: -0.05680, n=8: -0.04797 (all at the 1e-7 tie boundary, same limits as A1-s11); n=10: one float positive Omega = +1.0 (lam_1, lam_2 gap 3.8e-6, t = 1e-5, v = (1,-1,0,...)): cancellation artefact, arb gives v.a <= -7.7e-12 at that point and every basic v negative (see below) |
| A1-wide-bal | `search4.py n 42 200 balanced 1e-7 8` | 6, 8 | same | 200 s each | best Omega n=6: -0.16596, n=8: -0.11395; 0 positive |

Total A1/A2 compute: about 75 min (earlier agent) + about 20 min (continuation), one core.

## Float positives and how they were disposed of
* A1b values +5.6e-17, +6.6e-17 (n = 10..14): the argmax configurations have k1 >= 8 equal rates and a balanced
  vector supported on them, so v.a = 0 exactly by symmetry; the positive value is rounding.
  `verification/arb_certify_candidates.py` re-evaluates every A1b maximum in arb with exact tie handling: see F02.
* A2 relative drops 1e-6..1e-7: d(t) is computed as a difference of two nearly equal float64 logs; the arb re-check
  of the same pairs on the same two grids: see F02.
* A1-wide n = 10 Omega = +1.0: at lam_2 - lam_1 = 3.8e-6 and t = 1e-5 the float64 a_1 - a_2 = +1.5e-11 is below the
  rounding level of a_i ~ 0.55 (Omega = +-1 exactly whenever only a_1 - a_2 enters); at t = 1.01e-5 the float value is
  already negative. arb (256 bits) at the recorded rational point: max over all basic v with nonzero net coefficient
  <= -7.70e-12 (`verification/arb_certify_run.log`). Float artefact, kill criterion 3.
* Smoke test of the continuation script (before the underflow guard) produced Omega = +0.0588, W = 0.5 at
  lam_1 t = 372 (float64 S^2 underflow to 0, i.e. division by zero). Not a candidate: the region lam_1 t > 300 is
  excluded from float scoring in `search4.py`; asymptotically a_1 -> -1 and a_i -> 0 (i >= 2) there when lam_1 < lam_2.

## Regions NOT searched (honest gaps)
* lam_1 t > 300 (deep right tail) in float64; covered only by the asymptotic heuristic above, not by a proof.
* Gaps below 1e-7 or above e^8 relative to lam_1; n = 9 in the wide run; n > 10 outside the clustered A1b family.
* No exhaustive/certified coverage of any region: every statement here is "no candidate found", not "W <= 0".

## Dead ends
* Random finite pairs (A2) are much weaker than A1: the worst relative drops are pure float noise.
* The optimiser is always driven to the boundary min-gap (near-ties of lam_2..lam_n with v = all-ones, or of
  lam_1, lam_2 with v = (1,-1,0,...)), where Omega tends to a negative limit (n = 6: -0.0686); widening the box
  (A1-wide) moves the optimiser further into the same tie boundary without changing the limit.
