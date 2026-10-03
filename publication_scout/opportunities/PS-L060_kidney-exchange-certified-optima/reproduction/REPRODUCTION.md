# PS-L060 reproduction (§9.1)

* **Source:** S1, Barkel, Colley, Delorme, Manlove, Pettersson, arXiv:2504.04091v2 / EJOR 331 (2026) 325-350,
  DOI 10.1016/j.ejor.2025.08.059; instances DOI 10.5525/gla.researchdata.1878 (zip sha256 in
  `work/A0_benchmark_data/downloads.sha256`); results app https://www.optimalmatching.com/kep-survey-2025/ (queried
  2026-10-03).
* **Reproduced:** mean optimal value of 4 fully-solved 10-instance groups (LP value minus LP gap of PIEF+PIEF, as
  displayed by the app) and the mean LP value of a fifth group; details and numbers in
  `findings/F02_reproduced-published-optima/`.
* **Implementation:** `work/A1_cf_pief_highs/kep_solve.py` (independent of S3's C++/Gurobi code; only S1's
  definitions and S3's instance reader semantics were used: weight = JSON `score`, arcs to tau weight 0).
* **Hardware / software:** container with 4 CPUs (1 used), Python 3, highspy 1.15.1 (threads = 1, mip_rel_gap = 0),
  OR-Tools 9.15 CP-SAT (num_workers = 1), numpy/scipy. No seeds (deterministic solvers at default settings).
* **Exact-arithmetic policy:** objectives are integers recomputed by the checker; LP bounds are re-derived from
  HiGHS row duals rounded to multiples of 2^-24 and evaluated in Python integers (weak duality with clipped reduced
  costs), so the certified bound is valid regardless of floating-point error in the duals.
* **Runtime:** < 25 s per instance for these groups.
* **Discrepancies:** none in optima; LP of our PIEF-CHAIN slightly tighter on one unweighted group (explained by
  variable reduction). Documentation discrepancies in S1/S2 (weight range {1..91} in text vs 1..90 in files;
  README key "patients" vs file key "recipients") are recorded in `deep_dive.md` §1.
* **Trust:** strong enough to trust extensions built on the model semantics (K/L convention, weights, NDD handling);
  per-instance agreement with S1 cannot be tested because S1 does not publish per-instance values.
