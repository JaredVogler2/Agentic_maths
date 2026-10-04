# PS-L064 reproduction (2026-10-04)

Baseline: Abouee-Mehrizi, Mirjalili, Sarhangian, IJOC doi:10.1287/ijoc.2023.0245 / arXiv:2307.09395v2 (S1), with the
authors' code and data at github.com/INFORMSJoC/2023.0245, commit b9c4b01ccfda3b0832c6741fe824b3c580edf3b1 (S2, MIT).
The code was not copied here. To re-run, clone it to `$REPO`:

```bash
git clone https://github.com/INFORMSJoC/2023.0245 $REPO && git -C $REPO checkout b9c4b01
pip install numpy scipy pandas numba
cd publication_scout/opportunities/PS-L064_platelet-inventory-mdp-exact/work/A1_exact_vi
python3 run_m3.py $REPO          # ~2 min, writes m3_results.csv (36 settings)
python3 run_m5.py $REPO          # ~40-70 s per setting, writes m5_results.jsonl (36 settings, checkpointed)
python3 analyze_m5.py            # m5_summary.csv + printed tables
python3 verify_bellman.py 3 200 1; python3 verify_bellman.py 5 30 2   # independent residual check
```

Our model is written from S1 eqs. (1)-(9), (25), (26). Two conventions come from the code: the action set
z ∈ {0, ..., 20 - Σx} (code `orders()`), and holding cost charged on units that expire in the same period.

## m = 3 (36 settings: κ ∈ {10,100} × θ ∈ {5,20,80} × 6 logit settings; data: Figure 6 CSV)
| quantity | published | ours | status |
|---|---|---|---|
| Fig. 6 column `Optimal` = V(τ=0, x=0) | e.g. 680.8407 ([10,1,20,5], logit [1,0.5,-0.4,-0.8]) | replica of authors' VI loop (Jacobi sweep, zero start, stop at max change < 0.1, returns previous iterate): 680.8407; max abs. difference over 36 settings 3.8e-11 | **exact reproduction** of the published numbers |
| true V*(0,0) | — | certified (weekly MacQueen bounds, width < 7e-10, float rounding margin < 3e-8): e.g. 682.4965 | published "optimal" values are **1.24 to 1.73 below V*** (0.07% to 0.49%), because VI stopped at tolerance 0.1 |
| Fig. 4 columns `Optimal`, `Cost` (simulation estimates) | e.g. 641.2589 / 641.4180 (iter. 0) | replica of authors' ExpCost (1000 reps × 100 periods, seeds 5/6): 675.0094 (optimal policy of authors' VI), 675.1768 (myopic) | published = **0.95 × replica** to 12 digits (24/24 optimal rows, 6/6 myopic rows checked): the Fig. 4 data carry an extra discount factor α relative to the code in S2; gaps (ratios) are unaffected |
| IR lower bound (Fig. 6 `InfoRelax`) vs V* | mean gap 4.9% vs published optimal (paper: "On average ... 4.9%") | vs certified V*: mean 5.13%, max 14.60%; LB < V* in 36/36 | consistent |

Files: `work/A1_exact_vi/m3_results.csv`, `m3_summary.txt`, `m3_myopic_check.txt`, `m3_log.txt`.

## m = 5 (36 settings in the Figure 7 CSV; Table 3 uses 30 of them, see F04)
See `work/A1_exact_vi/m5_summary.txt` and finding F03.
