# F04 Pilot outer-approximation exact solver (HiGHS): slow, weak first relaxation

Opportunity: PS-L073 · Date found: 2026-10-04 · Label: `EXPERIMENTAL_SIGNAL` · Track(s): P

## Claim
Formulation (`work/A1_oa_micp/oa_solve.py`): per pipe a and option p, disaggregated flow q_ap and head-loss dh_ap,
|q_ap| ≤ v·Area_p·x_ap, |dh_ap| ≤ M·x_ap, and the single aggregate constraint
  Σ_ap [R_ap|q_ap|^2.852/2.852 + |dh_ap|^1.54/(1.54·R_ap^{1/1.852})] ≤ Σ_s H_s netout_s(q) + Σ_j c_j h_j.
Why it is exact: by Fenchel-Young each bracket is ≥ q_ap·dh_ap with equality iff dh = R q|q|^0.852; under flow
conservation Σ_a q_a(h_i - h_j) equals the linear right-hand side, so the inequality forces equality arc by arc.
Why the MILP is a valid relaxation: each convex univariate term is replaced by a maximum of tangent lines (an
underestimator; each tangent's right-hand side is loosened by 1e-9·(1+|f0|)), so every feasible design remains
feasible; no-good cuts are added only for designs the independent checker rejected.
Results (floating-point MILP, one thread, NOT certified):
- shamir: dual bound 383,000 (first MILP, 8 tangents per side, 44 s), 396,000, 406,000, 408,000, 410,000, ...,
  417,000, 418,000 after 16 MILPs and 1,283 s; the known optimum 419,000 was not reached within the 20-minute budget.
  Every MILP design was checked (16 designs, all infeasible, head margins -0.49 to -2.8 m).
- fosspoly1: one OA relaxation, 43,384 tangent rows, 1,200 s time limit, HiGHS dual bound 25,670.64 (2,214 nodes),
  below S1's 27,269.65 and MINLPLib's SCIP 26,582.04: no improvement.

## Evidence
`work/A1_oa_micp/shamir_run.log`, `shamir_run.json`, `fp1_root_bound.log`, `fp1_root_bound_ntan8.json`.

## Verification
The designs were checked by `checker.py` (independent of the MILP). The bounds are HiGHS floating-point dual
bounds: uncertified, hence EXPERIMENTAL_SIGNAL. No second solver.

## Novelty
The formulation is essentially S1's exact MICP (content/co-content duality); nothing new. Novelty class (§10):
rediscovery (method), negative pilot result.

## Caveats and open questions
The aggregate constraint makes the LP relaxation weak (the slack can be shared across arcs); S1's per-arc
formulation and Gurobi are much stronger. Better tangent placement or per-arc perspective cuts were not tried.

## Provenance
claude/jolly-faraday-yp0iq0, 2026-10-04. Re-run (each ~20 min, 1 thread):
`cd work/A1_oa_micp && python3 -u oa_solve.py ../data/waternd_shamir.gms shamir_run.json` and
`python3 -u fp1_root_bound.py 8 1200`.

## Promotion
Not promoted.
