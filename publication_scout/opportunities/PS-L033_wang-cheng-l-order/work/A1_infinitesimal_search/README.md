A1 — infinitesimal reformulation + adversarial search (float64; search side, not a verifier).

* `lib.py`: basic l-vectors, h(t) = d_v log f_lam(t), analytic a_i = d/dt d/dlam_i log f, exact greedy worst basic vector.
* `check_phi_identity.py`: mpmath check that a_i(lam,t) = d_i Phi(lam t), Phi(x) = 1 + f_x'(1)/f_x(1).
* `search3.py n seed secs`: random starts + Nelder–Mead maximising Omega = max_v (v.a)/D_v over (lam, t);
  lam_1 = 1, consecutive gaps in [1e-3, e^5]. Omega > 0 would be an infinitesimal counterexample candidate.
* `run_all.sh` → `run_all.log`, `results_n*.jsonl`.
