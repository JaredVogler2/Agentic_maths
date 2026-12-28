# Time-series classifier selection

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Reproduce](REPRODUCE.md)

**Machine learning and algorithm selection** · Computational follow-up · 28 December 2026

## Research question

Can a cheap stopping rule pick a time-series classifier nearly as well as evaluating a large set of splits? [Bake off redux](https://scispace.com/papers/bake-off-redux-a-review-and-experimental-evaluation-of-x2n82tkl?utm_source=chatgpt&utm_medium=tool) compares algorithms. Our narrower target is the cost of deciding early on a given dataset.

**Current result.** At 336 evaluations of seven classifiers each, fixed three-split selection had the lowest average loss among the tested rules.

## Next test

Replicate on new tasks with separate evaluation samples and recorded runtimes. Compare cost-aware allocation with a fixed runtime budget.

## Progress log

### 2026-12-28 · Equal evaluation budgets across 112 tasks

Budget each experiment at 336 seven-model panels. Give every task two splits, then give the 56 tasks with the closest top two scores two more. Compare this **2/4** rule with a 1/5 rule, random allocation to half the tasks, and three evaluations for every task. Each repeat reserves the first five columns for selection, even on tasks that stop early. Score the selected classifier against the best held-out mean on the other columns. Lower loss in accuracy percentage points is better.

| Columns | Fixed 3 | Random 2/4 | Closest 2/4 | Random 1/5 | Closest 1/5 |
|---|---:|---:|---:|---:|---:|
| All 30 | 0.32531 | 0.33789 | 0.33057 | 0.39718 | 0.39971 |
| Exclude default split | 0.32670 | 0.34157 | 0.33873 | 0.39804 | 0.39911 |

On all columns the 2/4 gap rule won 255 of 500 paired reorderings yet had slightly higher mean loss. Excluding the default reduced wins to 213 of 500. Ties in selection and at the 56-task cutoff are averaged over uniform choices. The [code](scripts/equal_budget.py) verifies the budget and recomputes the expectation using the whole tied group. These permutations reuse archive data and do not give 500 independent trials. Equal panel counts can cost different amounts of time.

[Results and paired percentiles](results/equal_budget.csv). Use NumPy 2.3.5 and the seven pinned CSV files under `d` from [reproduction](REPRODUCE.md).

```bash
python3 -B scripts/equal_budget.py "$d" | diff -u results/equal_budget.csv -
```

### 2026-12-27 · Early stopping failed to match three fixed splits

We tested a rule that stops as soon as the leading classifier's mean accuracy exceeds the runner-up by a chosen margin, or after ten columns. For each of 77 name-based dataset groups, we selected the threshold on the other groups to minimize average excess error subject to an average budget of three columns. The rule saw only the current prefix for each held-out task. Uniform ties use the exact printed decimal scores.

| Ordering | Adaptive columns | Adaptive excess | Three-column excess | Adaptive wins |
|---|---:|---:|---:|---:|
| Original | 2.29 | 0.631 pp | 0.308 pp | 0 of 1 |
| 100 permutations | 2.67 | 0.471 pp | 0.340 pp | 5 of 100 |
| 100 permutations without the default split | 2.64 | 0.482 pp | 0.351 pp | 1 of 100 |

Excess is the accuracy shortfall in percentage points against the best of seven on the same remaining 20 columns (19 without the default). The permutations reuse the same archive. They measure order sensitivity and are not independent replications. Group names approximate family relationships, and trials may differ across classifiers. The adaptive rule saves some evaluations, so the accuracy comparison alone cannot settle value per unit of compute.

[Stopping experiment](scripts/stopping.py) · [Output](results/stopping.txt). Run `python3 scripts/stopping.py "$d"` with NumPy 2.3.5 after preparing the files in [the pilot](REPRODUCE.md). The next comparison should match average cost exactly, require evidence from at least two splits and use separately generated nested validation splits.

### 2026-12-27 · Initial pilot

On the 112 datasets shared by seven [archived classifiers](https://github.com/time-series-machine-learning/tsml-eval/tree/c3eeddb10224710d30cf511c24b3863881f39e7a/results/classification/Univariate), choose the winner on the first 1, 3, 5 or 10 result columns. Against the best mean score on fixed columns 10–29, the average shortfalls were **0.775, 0.308, 0.259 and 0.202 percentage points** with uniform tie breaking. [Tie sensitivity](results/timeseries.txt)

#### Original pilot files

- [Run instructions](REPRODUCE.md)
- Code — [timeseries.py](scripts/timeseries.py)
- Saved outputs — [timeseries.txt](results/timeseries.txt)
