# PS-L018 reproduction (§9.1)

The audited paper reports no computations ("it does not include supplementary implementation code or recorded
computational outputs", S1 p. 34). The baseline to reproduce is therefore the paper's explicit, checkable objects:

| paper object | what we reproduced | result | artifact |
|---|---|---|---|
| Sec. 3.1 construction (2)-(10), Table 3 | literal transcription `work/A1_reduction_audit/construct.py` | N = 2n^2 jobs; all parameters integral; P even | `construct.py` |
| Sec. 3.2 reference schedule, cost K | built and evaluated with two independent definition-level checkers | cost exactly K for every graph n <= 6 (and all random Deltas) | `results/canonical_sweep.txt`, `table_*.jsonl` (`ref_cost_eq_K`) |
| Lemma 1 margins (12), (17), (18), (15); (19), (20); d_j >= r_j + P | exact integer identities | hold for every graph n <= 6 and every random Delta | `structural` field in tables |
| Table 4 / (29) for canonical schedules | every x for every graph n <= 6 | identity holds (11 288 schedules) | `results/canonical_sweep.txt` |
| Prop. 3 tight family | p = N, r_i = i(2N+1), d_i = r_i + N | F* = 0, F_alg = N(N-1)/2, ratio = 3/2 - 1/(2N) for N = 1..9 | `work/A2_phase_grid_audit/results/python_reference.txt` |

Label: `REPRODUCED_BASELINE` (the paper's explicit objects behave as stated).
One-command re-check: `cd verification && python3 verify_all.py` (about 2.5 min; needs `work/A1_reduction_audit/dp_exact3`,
built by `g++ -O2 -std=c++17 -o dp_exact3 dp_exact3.cpp`).
