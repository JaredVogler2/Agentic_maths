# PS-L021 baseline reproduction (2026-10-02)

1. **Counterexample to Lemma 5 in the 2022 correction** (Chen & Whitt, QUESTA 102:553–556, Sect. 2): reproduced
   exactly by `lemma5_counterexample.py` (output `lemma5_counterexample.out`): with m = 1, M = 5, c² = 1,
   F_0 = {0: 1/2, 2: 1/2}, F_u = {3/4: 16/17, 5: 1/17}, both in P_2; E[(X_0 − 3/4)^+] = 5/8 > 1/4 = E[(X_u − 3/4)^+],
   and E[(Y_0+t)^2] − E[(Y_u+t)^2] = 15/32, 231/32, 2391/32 at t = 1, 10, 100 (negative, −9/32, at t = 0). This also
   confirms our reading of the F_0, F_u definitions (the correction's numbers match the formulas of preprint Sect. 2.2).
2. **n = 1 case of display (1)**: consistent with a proof (F03) and all computations.
3. Not reproduced: the numerical tables of Chen–Whitt (2021b, 2022) for k = 1 (the 2021b working paper was not
   accessible). The pilot `DEEP_DIVES/pilots/chen_whitt/cw.py` (to be moved to `work/A0_pilot/` by the orchestrator)
   ran 76 random exact comparisons without violation; its sampling (generic 3-point F, generic G) rarely hits the
   small-c², ρ ≈ 1, G-atom-near-1 region where the violations live.
