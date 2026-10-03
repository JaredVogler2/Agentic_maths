# PS-L060 verification

* `check_solution.py INSTANCE RESULT...` / `check_all.py RESULT...`: definition-level feasibility + objective checker
  (own JSON parser; fails on empty input).
* `negative_controls.py INSTANCE RESULT`: 9 mutations must be rejected.
* `independent_optimum_cpsat.py RESULT...`: second exact optimum (own DFS enumeration + CP-SAT); small instances only.
* `logs/`: outputs of the runs cited in the findings.
Commands used (instances unzipped from DOI 10.5525/gla.researchdata.1878 to /tmp/kep/inst):
  python3 verification/check_all.py work/A1_cf_pief_highs/runs/*.json work/A2_open_group_attempt/runs/*.json
  python3 verification/negative_controls.py /tmp/kep/inst/uk_2019_splitpra_bandxmatch_pra0_pdd_0.20_200_0.json work/A1_cf_pief_highs/runs/200_0.20_0_K5_L10_w_pief.json
  python3 verification/independent_optimum_cpsat.py work/A1_cf_pief_highs/runs/50_0.05_*_w_pief.json work/A1_cf_pief_highs/runs/100_0.10_*_w_pief.json
  python3 reproduction/compare_published.py
