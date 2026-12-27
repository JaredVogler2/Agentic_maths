# Time-series classifier selection

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Reproduce](REPRODUCE.md)

**Machine learning and algorithm selection** · Computational follow-up · 27 December 2026

## Research question

Can a cheap stopping rule pick a time-series classifier nearly as well as evaluating a large set of splits? [Bake off redux](https://scispace.com/papers/bake-off-redux-a-review-and-experimental-evaluation-of-x2n82tkl?utm_source=chatgpt&utm_medium=tool) compares algorithms. Our narrower target is the cost of deciding early on a given dataset.

**Current result.** Three fixed splits beat adaptive stopping in 95 of 100 reorderings.

## Next test

Compare at equal average cost on new nested validation splits and verify whether requiring two initial observations helps.

## Progress log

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
