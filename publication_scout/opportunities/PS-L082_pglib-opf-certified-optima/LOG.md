# PS-L082 log

2026-10-04 (run claude/jolly-faraday-7vsbpx): folder created; novelty gate (PGLib BASELINE v19.05-v23.07, CHANGELOG,
case-file diffs, Iranpour-Narimani 2025, Gopinath et al. 2020, Wang-Magron-Lasserre, Oustry OJMO 2022, Oustry et al.
PSCC 2022 + repo table) -> F01 partial prior art; located the 3.89% source (F02); pilot A1: exact-rational SDP
Lagrangian lower bounds + Krawczyk/arb-verified incumbents for case14_ieee typ/api/sad and case5_pjm typ/sad (F03),
negative controls pass. case30_ieee attempt: see work/A1_pilot_case14/run_case30_ieee.log (exact 60x60 Fraction LDL is
slow). Decision PARK. Ladder 0 -> 2.
2026-10-04 (red team): independent re-derivation of F03 (SCS + interval-Cholesky LB, mpmath.iv Krawczyk UB, NCs) -> F01-F03 SURVIVE; no new collision (LAPSE:2026.0277 is robust OPF); ladder stays 2 (no level 3); PARK confirmed. red_team/RED_TEAM_2026-10-04.md
