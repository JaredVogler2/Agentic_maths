# PS-L023 verification

* `verify_independent.py`: the definition-level verifier. It uses a different algorithm from the search code
  (`work/A1_exact_dp/clearing_dp.py`): SP1 policy evaluation with the paper's own service-period transition law
  P_{nn'}(u) (inclusion–exclusion closed form, Python `Fraction`), plus the one-step deviation test
  D(n) = V_SP1(n) − [w2 + E V_SP1(after a type-2 service)]. D(n) < 0 certifies that SP1 is strictly suboptimal from n;
  D ≥ 0 on a downward-closed box certifies that SP1 is optimal there. Every transition row is asserted to sum to
  exactly 1. It prints the number of certificates and states checked and fails if 0 were checked.
  * `python3 verify_independent.py --selftest`: closed forms plus negative controls (a false violation claim is
    rejected; a Theorem-1 instance passes); 7 checks.
  * `python3 verify_independent.py table1_certificates.json`: CGL Table 1 (4 certificates, 84 states).
  * `python3 verify_independent.py grid_spot_certificates.json`: 60 certificates from the three exact grids
    (2,328 states; output `grid_spot_verification_output.txt`). Regenerate the file with
    `make_spot_certificates.py ../work/A1_exact_dp/results/{G_N80_L800,W_N60_L300,O_N60_L300}.jsonl`.
  * `python3 verify_independent.py f04_witness_certificates.json`: F04 necessity witnesses (4 certificates, ~40 s).
* `cross_check.py [n] [box] [seed]`: compares the search DP and the verifier on seeded random rational points (default
  120 points, box 6: 1,870 exact comparisons, 0 mismatches).

All checks were written by the same model family as the search code (correlated verification). The two algorithms
differ (competing-exponentials recursion vs. service-period transition matrix; gmpy2 vs. `fractions`).
