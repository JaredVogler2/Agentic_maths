# PS-L073 baseline reproduction (2026-10-04)

Target: published feasible designs and costs of the Bragalli et al. instances as distributed by MINLPLib
(CC-BY 4.0), in particular shamir 419,000 and hanoi 6,109,620.9 (S1 Table 3: 419,000 and 6,109,620.90).

Head-loss law used (read from the MINLPLib .gms): h_i - h_j = q|q|^0.852 / (K_a D^4.87), K_a = C_a^1.852/(10.7 L_a)
(10.7 confirmed on shamir to all printed digits), D² = (4/π)·Area, velocity bound |q| ≤ v·Area, junction head
bounds, reservoir heads fixed. S1 uses D^4.8704 (Eq. 7), which S1 itself notes may explain a hanoi difference
(6,109,620.09 vs 6,109,620.90).

Result: `work/A1_oa_micp/check_minlplib_points.py` re-solves the hydraulics of each design from scratch and confirms
feasibility and cost for 8 reference designs on all eight instances (F02); 11 points checked, 3 rejected (F03).

Optimality of shamir via our own exact solver: see F04 (`work/A1_oa_micp/shamir_run.log`).

Re-run: `cd work/A1_oa_micp && python3 check_minlplib_points.py` (about 1 min, numpy/scipy/mpmath).
