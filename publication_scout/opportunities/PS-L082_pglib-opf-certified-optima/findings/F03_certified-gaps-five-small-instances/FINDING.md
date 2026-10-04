# F03 Certified LB/UB enclosures for five small v23.07 instances (reproduces known values)

Opportunity: PS-L082 · Date found: 2026-10-04 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P, O

## Claim
For the PGLib-OPF v23.07 files below (sha256 in `../../work/SEARCH_LEDGER.md`), with the standard MATPOWER/PowerModels
AC-OPF model (pi-model branches with taps, bus shunts, |V| bounds, Pg/Qg boxes, thermal |S| <= rateA at both ends,
angle-difference limits, polynomial cost), computationally certified:

| instance | certified LB ($/h) | verified feasible cost UB ($/h) | certified rel. gap | PGLib BASELINE AC | published global status |
|---|---|---|---|---|---|
| case14_ieee | 2178.0804280 | 2178.0821864 | 8.1e-7 | 2.1781e+03 | GOPT (Oustry 2022, v21.07) |
| case14_ieee__api | 5999.3633133 | 5999.4012991 | 6.3e-6 | 5.9994e+03 | GOPT (v21.07 data differ slightly) |
| case14_ieee__sad | 2774.2849228 | 2776.8398021 | 9.2e-4 | 2.7768e+03 | GOPT (Oustry 2022; QC-OBBT) |
| case5_pjm | 16635.7814942 | 17551.9064792 | 5.2e-2 | 1.7552e+04 | GOPT via MILP (Oustry 2022) |
| case5_pjm__sad | 26108.8460116 | 26109.1560600 | 1.2e-5 | 2.6109e+04 | GOPT |

LB: exact rational number (full fraction stored as `exact_LB` in `lb_*.json`), a Lagrangian bound built from Clarabel's
SDP multipliers; valid for the AC-OPF whatever the solver accuracy. UB: upper end of an arb ball enclosing the cost of a
power-flow solution whose existence and uniqueness in a box of radius 1e-9 is proved by a Krawczyk test, with every
limit checked on the enclosure (64 checks for case14, 26 for case5; 0 failures). So LB <= OPT <= UB for each instance.
Every value is consistent with published floating-point results; this is **stronger verification of known claims**,
not a new optimum. For case14_ieee__sad the certified gap (0.092%) is larger than the 0.01% closure reported by Oustry
2022: closing it rigorously needs certified OBBT/branching, not done here.

## Evidence
`../../work/A1_pilot_case14/sdp_lb.py` (relaxation + exact certificate), `incumbent.py` (local SLSQP solve with 1e-6
margins + Krawczyk/arb verification), `mpc.py` (exact parser); outputs `lb_*.json`, `inc_*.json`, `run_*.log`.

## Verification
* Certificate arithmetic: Python `fractions.Fraction` throughout; tan(angle limits) bounded with mpmath interval
  arithmetic and rounded outward; ||u|| replaced by a rational upper bound checked exactly; lambda_min(M) >= sigma
  proved by an exact LDL^T of M - sigma I (all pivots > 0); trace bounded by sum Vmax^2 (sigma < 0).
* Incumbent: python-flint arb (200-bit), Krawczyk inclusion K(X) subset int(X); controls fixed as exact rationals.
* Negative controls (`negative_controls.log`): tightening angle limits to 8.5 deg -> 1 failed check detected;
  Vmax 1.04 -> 2 failed checks detected; 1% noise on multipliers -> LB drops to 2459.76 and stays <= UB.
* Cross-check: SDP gaps match Oustry 2022 Table 2 (case5_pjm SDP 5.21% vs ours 5.22%; case14 sad 0.09% vs 0.092%).
* Red team 2026-10-04 (`../../red_team/RED_TEAM_2026-10-04.md`): independent re-implementation (own parser and model, SCS,
  interval-Cholesky Lagrangian certificate in mpmath.iv, own Krawczyk in mpmath.iv) reproduces all 5 enclosures. The LBs agree
  to <= 3e-9 relative, and its own verified UBs are slightly lower (case14_ieee__sad 2776.7934). Verdict: SURVIVES.
* Not done: PowerModels/Ipopt cross-check. Agent-only evidence (same model family) is correlated.

## Novelty
Searched 2026-10-04 (see F01, `../../literature/SOURCES.md`): no combined interval-verified UB + exact LB table for
v23.07 found; certified LBs for TYP exist (Oustry et al. PSCC 2022).
Novelty class (§10): stronger or certified verification of a known claim.

## Caveats and open questions
Model conventions must match PowerModels exactly (e.g. thermal limit on |S| at both ends, angle limits on
theta_f - theta_t, no phase shifters in these files); a convention mismatch would certify a slightly different problem.
Clarabel reported "optimal_inaccurate" for case14_ieee__api; this does not affect validity (the certificate only uses the multipliers as proposals).
The incumbent cost is ~0.06 $/h above Iranpour-Narimani's 2776.78 for case14 sad because of the 1e-6 safety margins.

## Provenance
Run claude/jolly-faraday-7vsbpx, 2026-10-04, agent-only. Reproduce: `cd work/A1_pilot_case14 && python3 sdp_lb.py
../data/pglib_opf_case14_ieee__sad.m lb.json && python3 incumbent.py ../data/pglib_opf_case14_ieee__sad.m lb.json`.
Private.

## Promotion
Not promoted.
