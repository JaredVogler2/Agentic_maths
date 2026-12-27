# Reproduce the pilot for time-series classifier selection

[Problem](README.md) · [Sources](SOURCES.md)

Use Python 3.12 with assertions enabled. Run these commands from this problem folder. The output is compared with the saved results.

```bash
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com
for m in InceptionTime H-InceptionTime LITETime ResNet Hydra MiniROCKET HC2
do
  curl -fsSL "$base/time-series-machine-learning/tsml-eval/c3eeddb10224710d30cf511c24b3863881f39e7a/results/classification/Univariate/${m}_accuracy.csv" -o "$d/${m}_accuracy.csv"
done
python3 scripts/timeseries.py "$d" > "$d/series.txt"
diff -u results/timeseries.txt "$d/series.txt"
```

For each dataset, choose the top mean accuracy on the first k columns and evaluate those winners on columns 10–29. Subtract their average from the best model mean on those same evaluation columns. Weight datasets equally. Best/worst tie choices show sensitivity. The first output row separately compares column 0 with columns 1–29. Resamples reuse observations. The [archive](https://github.com/time-series-machine-learning/tsml-eval/blob/c3eeddb10224710d30cf511c24b3863881f39e7a/results/README.md) warns that resampling may differ across files. The numbers describe archive rankings, not prospective test performance.
