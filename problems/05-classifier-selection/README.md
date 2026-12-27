# Time-series classifier selection

[All problems](../README.md) · [Sources](SOURCES.md) · [Reproduce](REPRODUCE.md)

**Machine learning and algorithm selection** · Pilot · 27 December 2026

## Research question

Can a cheap stopping rule pick a time-series classifier nearly as well as evaluating a large set of splits? [Bake off redux](https://scispace.com/papers/bake-off-redux-a-review-and-experimental-evaluation-of-x2n82tkl?utm_source=chatgpt&utm_medium=tool) compares algorithms. Our narrower target is the cost of deciding early on a given dataset.

## Evidence and limits

On the 112 datasets shared by seven [archived classifiers](https://github.com/time-series-machine-learning/tsml-eval/tree/c3eeddb10224710d30cf511c24b3863881f39e7a/results/classification/Univariate), choose the winner on the first 1, 3, 5 or 10 result columns. Against the best mean score on fixed columns 10–29, the average shortfalls were **0.775, 0.308, 0.259 and 0.202 percentage points** with uniform tie breaking. [Tie sensitivity](results/timeseries.txt)

## Next test

Train a stopping rule on other dataset families, then compare to fixed budgets using matched validation resamples and an untouched test set. Require equal accuracy within a prespecified tolerance at lower compute. Archived resamples can overlap or differ across sources. These comparisons are descriptive. Use separate validation data to select models in practice.

## Files

- [Run instructions](REPRODUCE.md)
- Code — [timeseries.py](scripts/timeseries.py)
- Saved outputs — [timeseries.txt](results/timeseries.txt)
