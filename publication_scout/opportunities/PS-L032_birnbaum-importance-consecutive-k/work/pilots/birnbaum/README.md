# Birnbaum-importance pattern conjectures (PS-L032) — exact tests

* `bi.py` — exact BI polynomials (python-flint) and exact ≻c / ≻u tests (root counting on (0,1)).
* `bi_count.py` — independent BI at p = 1/2 by run-length counting (agreement test in `__main__`).
* `test_conjectures.py KMIN KMAX FACTOR [NCAP]` — tests (2.32)–(2.39) for n ≤ min(FACTOR·k+1, NCAP); failures are
  appended to `conj_k*.jsonl` and printed to the run log.
* Runs: `run_k3-8.log` (k 3–8, n ≤ 10k+1), `run_k9-20_f10.log` (k 9–20, n ≤ 10k+1): 0 failures.
  `run_k3-12_f30.log` (k 3–12, n ≤ min(30k+1, 400); 774,792 checks): 24,476 failures, all of (2.34).
* `verify_fail_strict.py conj_k3-12_f30.jsonl` — third implementation (rational recursion at p = 1/2): all failures are
  strict reversals; counting-DP cross-check on a random sample (`verify_fail_strict_output.txt`).
* `binet_sign.py` — mechanism probe: sign of the k-bonacci Binet relative error e(tk), which predicts the first failing t.
See `../../PS-L032_birnbaum_importance_patterns.md`.
