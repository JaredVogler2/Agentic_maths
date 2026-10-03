# PS-L024 reproduction (§9.1)

* **Source and version.** Zayas-Cabán & Cochran, PEIS 37(3):833–851, doi:10.1017/S0269964822000213, version of record
  (PDF sha256 in `literature/SOURCES.md`).
* **Result reproduced.** Theorem 4.5 (condition 2) and Theorem 4.6 (condition 2): static priority to station 2,
  respectively station 1, is optimal (discounted; average under the stated stability conditions). The paper has no
  numerical optimal-policy table for the single-server Markov model (its numerical study simulates heuristics), so
  the static-priority theorems are the only reproducible baseline.
* **Implementation.** Float: `work/A1_float_policy_iteration/mdp.py` (scipy sparse policy iteration). Exact:
  `work/A2_exact_certification/exact_pi.py` (python-flint fmpq_mat solve). Checker:
  `verification/verify_certificates.py` (stdlib Fractions, substitution only).
* **Parameters.** B45 and B46 in `work/A2_exact_certification/cases.json`; criteria average, α = 1/10, α = 1/100;
  truncation box L = 14, 20 (exact), 30 (float), block boundary rule.
* **Outcome.** Exact agreement: all interior states of the L = 14 box take the theorem's action, under all three
  criteria (finding F01).
* **Environment.** Python 3.11, numpy/scipy (pip, 2026-10-03), python-flint 0.9.0; 1 core; seconds per case.
* **Exact-arithmetic policy.** Every sign that a claim depends on is computed in exact rationals; floating point is
  used only to find candidates and for the L ≥ 40 robustness runs.
* **Discrepancies.** None.
* **Trust.** Adequate for the truncated MDP. The infinite-state model is not covered (see `verification/SPEC.md`).
