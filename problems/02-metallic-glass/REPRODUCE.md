# Reproduce the pilot for metallic glass prediction

[Problem](README.md) · [Sources](SOURCES.md)

Use Python 3.12 with assertions enabled and NumPy 2.3.5. Run these commands from this problem folder. The output is compared with the saved results.

```bash
set -eu
d=$(mktemp -d)
python3 scripts/glass.py > "$d/glass.txt"
diff -u results/glass.txt "$d/glass.txt"
python3 scripts/glass_folds.py > "$d/folds.csv"
python3 scripts/glass_baseline.py < "$d/folds.csv" > "$d/nn.txt"
diff -u results/glass_baseline.txt "$d/nn.txt"
```

All three scripts also accept a local [CrabNet checkout](https://github.com/anthony-wang/CrabNet/tree/457b4d4835737ecbe4dd33e53174bd818bd82143) as their first argument. The deterministic outer split uses the labels for stratification only. The 1-nearest-neighbor classifier uses Euclidean distance on atomic fractions, pools the nearest ties within squared distance tolerance 1e-12 and breaks a tied vote toward positive. Training uses the other four partitions for both comparisons. Scoring pools predictions before averaging recall across classes. A second distance implementation reproduced TN/FP/FN/TP of 1086/554/280/3755 and 940/700/851/3184. This initial pilot only refit nearest neighbors. The [progress log](README.md#progress-log) adds neural and tree models.
