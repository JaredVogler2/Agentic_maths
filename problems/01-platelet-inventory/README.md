# Platelet inventory decisions

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Parent project PS-L064](../../publication_scout/opportunities/PS-L064_platelet-inventory-mdp-exact/README.md) · [Reproduce](REPRODUCE.md)

**Operations research and learning** · Computational follow-up · 28 December 2026

## Research question

Does correcting shelf-life sampling change which policy is best after training? Hospitals care about waste and shortages, but this question concerns a published simulation only.

**Current result.** The repair lowered average cost in 30 of 36 settings. Nine improved in all six new comparisons.

## Next test

Compare both versions with a common external policy under independent paths. Identify the settings where retraining reverses the result.

## Progress log

### 2026-12-28 · Three new training streams and two held-out batches

Repeat five training updates at offsets 600, 800 and 1000 for all 36 parameter settings. Evaluate each fitted pair on two new batches of 100 paths of 100 days each, sharing demand and shelf-life draws across rules. Demand seeds were 29001 and 39001, and shelf-life seeds were 29002 and 39002. Only the shelf-life sampling rule changes within each pair. The archived evaluator still uses its original streams by default.

| Expiry cost | Lower / tied / higher across fits after averaging batches | Mean cost change |
|---|---:|---:|
| 5 | 26 / 0 / 10 | −9.37 |
| 20 | 23 / 2 / 11 | −16.22 |
| 80 | 25 / 3 / 8 | −36.63 |
| All | 74 / 5 / 29 | −20.74 |

Cost is repaired minus original. The first batch favored the repair in 77 of 108 pairs and the second in 73. Only 63 pairs improved in both. Averaging all six comparisons per setting gave 30 improvements, one tie and five increases. The higher expiry cost gives the largest average reduction, but only nine settings across the grid improved in every comparison. Ties use archived precision. Repeated use of the same evaluation paths makes these counts dependent. Results concern this simulator and provide no basis for clinical decisions.

[Training and evaluation](scripts/new_batches.py) · [216 rows](results/new_batches.csv) · [Arithmetic and grid checks](scripts/check_batches.py) · [Summary](results/batch_check.txt). The second script checks completeness and recomputes differences from rounded means. Use NumPy 2.3.5 and g++ with C++17. Last digits can vary across linear algebra implementations.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B scripts/new_batches.py | diff -u results/new_batches.csv -
python3 -B scripts/check_batches.py < results/new_batches.csv | diff -u results/batch_check.txt -
```

### 2026-12-27 · Full grid after the six-setting pilot

We expanded to **all 36 settings at three training offsets**, keeping the same held-out evaluation paths across the two rules. The original code path at offset zero reproduced all 216 archived setting-by-iteration means, including iteration zero. The final comparison after five updates is below. Counts refer to simulated cost, with ties at the precision of the CSV.

| Expiry cost | Corrected lower | Tied | Corrected higher | Settings lower at all three offsets |
|---|---:|---:|---:|---:|
| 5 | 27 | 0 | 9 | 6 of 12 |
| 20 | 27 | 2 | 7 | 6 of 12 |
| 80 | 32 | 2 | 2 | 10 of 12 |
| **Total** | **86** | **4** | **18** | **22 of 36** |

One setting favored the original rule at all three offsets. For 13 the sign or tie status varied. The six-setting pilot below is included in these counts. Every overlapping output row matched. These are dependent comparisons on a shared holdout, with no independent estimate of generalization to new evaluation batches. No clinical recommendation follows.

[Summary](results/summary.txt) · [Original seeds](results/grid_0.csv) · [Offset 200](results/grid_200.csv) · [Offset 400](results/grid_400.csv) · [Full grid](scripts/full_grid.py) · [Summary code](scripts/summarize_grid.py)

After fetching the reference file as in [the initial replay](REPRODUCE.md), use Python 3.12, NumPy 2.3.5 and G++ with C++17.

```bash
export OPENBLAS_NUM_THREADS=1
for offset in 0 200 400
do
  python3 scripts/full_grid.py "$offset" "$d/ref.csv" > "$d/grid_$offset.csv"
done
python3 scripts/summarize_grid.py "$d"
```

### 2026-12-27 · Retraining the eight-day model

**The ranking changed after training.** At setup cost 100, expiry cost 80 and logit slope multiplier 4, using a fresh shelf-life sample per replication raised held-out cost by 62.73 units before training. After five updates it **lowered cost by 32.67** (paired standard error 9.96) with the original training seeds. An initial comparison alone would have predicted the wrong final direction.

We chose two large, opposite initial effects from the [earlier replay](results/inventory_m8.csv) and four low-expiry-cost controls. At offset zero, the independently implemented original algorithm matched the [archived Figure EC.1 means](https://github.com/INFORMSJoC/2023.0245/blob/b9c4b01ccfda3b0832c6741fe824b3c580edf3b1/data/Figure%20EC.1/ADPerf_m8_RelGap.csv) at all six iterations for the six checked settings. Negative changes below favor the corrected estimator.

| Setup, expiry, slope multiplier | Updated cost minus original on held-out paths at iteration 5 | Paired standard errors |
|---|---|---|
| 10, 80, 8 | −95.88, −286.71, −48.81 | 13.17, 18.68, 10.54 |
| 100, 80, 4 | −32.67, −88.24, −43.52 | 9.96, 15.82, 10.19 |

Each triple uses training seed offsets 0, 200 and 400 in order. The two selected settings favored the repair across all six runs. The [low-expiry-cost controls](results/controls.csv) gave lower held-out costs in 7 runs and higher costs in 5. Selection on initial results and shared evaluation paths limit generalization. This is a simulation study only.

**Independent first-day benchmark.** At zero starting stock we summed directly over all 21 capped negative-binomial demand outcomes and all possible counts of one-day arrivals. Conditional on order size, that count is binomial. With the original decision seeds the one-day minimizer was chosen in **20/36** settings by the original estimator and **28/36** by the corrected one. All 15 changed actions reduced expected one-day cost. Mean excess over the one-day minimum fell from 0.898 to 0.174 units. These are finite sums in floating point, with no future value term. [One-day results](results/one_day.csv) · [One-day script](scripts/one_day.py)

#### Reproduction and scope

The [training script](scripts/train_m8.py) and [C++ simulator](scripts/rollout.cpp) implement the [published algorithm](https://github.com/INFORMSJoC/2023.0245/blob/b9c4b01ccfda3b0832c6741fe824b3c580edf3b1/src/m%20%3D%208/ADP.py#L114-L405). Both versions start at zero continuation value. Each update uses 30 exploration trajectories, 30 rollouts per distinct state and weekday, and weekday-specific least squares. Each greedy cost uses 100 draws. Only the shelf-life row selection changes between the two versions. Both are retrained from scratch.

The [selected cases](results/trained.csv) and controls report 100 discounted 100-period paths per evaluation stream. The original evaluation stream uses seeds 5 and 6. The held-out stream uses 9001 and 9002. Training offsets apply to seeds 1–5. Paired standard errors are across held-out trajectories conditional on the trained policies. They do not measure training uncertainty.

Run from this folder with Python 3, NumPy and a Linux C++17 compiler. Supply the original CSV as `--reference` to check the archived costs and populate the error column. Omitting that option runs the same experiment with that column blank.

```sh
python3 scripts/one_day.py
python3 scripts/train_m8.py --reference /path/to/ADPerf_m8_RelGap.csv
python3 scripts/train_m8.py --controls --reference /path/to/ADPerf_m8_RelGap.csv
```

**Remaining question.** Does the direction persist across all 36 settings, independent training streams and additional held-out batches? Compare the full five-update policies against a common fixed benchmark before attributing published performance gaps to this sampling issue.

### 2026-12-27 · Initial pilot

[PS-L064](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L064_platelet-inventory-mdp-exact/STATUS.md) identified the estimator issue. In the [eight-period shelf-life implementation](https://github.com/INFORMSJoC/2023.0245/blob/b9c4b01ccfda3b0832c6741fe824b3c580edf3b1/src/m%20%3D%208/ADP.py#L114-L154), the inner loop reuses the replication variable. The resulting decision rule uses row 7 of the random array each time. The [paper](https://scispace.com/papers/platelet-inventory-management-with-approximate-dynamic-uea089yb1wzi?utm_source=chatgpt&utm_medium=tool) studies policy performance. I found no separate evaluation of this exact change.

**Pilot.** A separate zero-continuation implementation matched all 36 published iteration-zero mean costs. Using each replication's own shelf-life row changed 15 initial actions. On the original evaluation paths cost fell in 24 settings, rose in 7 and tied in 5. On 1,000 fresh paired paths per setting the counts were **23, 8 and 5**. Only 16 settings improved in every new batch. [Original comparison](results/inventory_m8.csv) · [Fresh paths](results/inventory_repeat.csv)

#### Original pilot files

- [Run instructions](REPRODUCE.md)
- Code — [inventory_m8.py](scripts/inventory_m8.py) · [inventory_repeat.py](scripts/inventory_repeat.py)
- Saved outputs — [inventory_m8.csv](results/inventory_m8.csv) · [inventory_repeat.csv](results/inventory_repeat.csv)
