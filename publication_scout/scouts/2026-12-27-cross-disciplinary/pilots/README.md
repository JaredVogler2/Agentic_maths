# Reproduce the eight pilots

> **27 December 2026 snapshot.** [Open the working problem folders](../../../../problems/README.md) for current code, results and next steps. The original files here preserve the review and its links.

[Problem index](../README.md) · [Search record](../SOURCES.md)

Run in this directory with Python 3.12 and assertions enabled. Only the inventory and nearest-neighbor scripts need NumPy (2.3.5 used). Inputs come from pinned public repositories. No API keys, model weights, private records or paid services are required. Download only what you use. The examples use a scratch directory, Git and curl. Set `base` and `d` once in the same shell.

```bash
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com
```

## Inventory

[Source and parameters](https://github.com/INFORMSJoC/2023.0245/blob/b9c4b01ccfda3b0832c6741fe824b3c580edf3b1/src/m%20%3D%208/ADP.py#L114-L154). The zero-continuation objective needs only total stock, units about to expire and day. The evaluator still tracks all ages. The comparison reuses demand and supply draws across the two ordering rules. The first script also asserts agreement with the 36 published means. Keep the scripts together.

```bash
curl -fsSL "$base/INFORMSJoC/2023.0245/b9c4b01ccfda3b0832c6741fe824b3c580edf3b1/data/Figure%20EC.1/ADPerf_m8_RelGap.csv" -o "$d/ref.csv"
python3 inventory_m8.py "$d/ref.csv" > "$d/m8.csv"
diff -u inventory_m8.csv "$d/m8.csv"
python3 inventory_repeat.py > "$d/repeat.csv"
diff -u inventory_repeat.csv "$d/repeat.csv"
```

The repeat uses ten demand/supply seed pairs, (100,101) through (118,119), 100 paths of 100 periods per pair. Change = per-replication rule minus repeated-draw rule in discounted simulated cost. Standard errors are across paired paths conditional on these policies. The 36 settings share streams. Never treat them as independent replications. No training variation is captured.

## Glass

```bash
python3 glass.py > "$d/glass.txt"
diff -u glass.txt "$d/glass.txt"
python3 glass_folds.py > "$d/folds.csv"
python3 glass_baseline.py < "$d/folds.csv" > "$d/nn.txt"
diff -u glass_baseline.txt "$d/nn.txt"
```

All three scripts also accept a local [CrabNet checkout](https://github.com/anthony-wang/CrabNet/tree/457b4d4835737ecbe4dd33e53174bd818bd82143) as their first argument. The deterministic outer split uses the labels for stratification only. The 1-nearest-neighbor classifier uses Euclidean distance on atomic fractions, pools the nearest ties within squared distance tolerance 1e-12 and breaks a tied vote toward positive. Training uses the other four partitions for both comparisons. Scoring pools predictions before averaging recall across classes. A second distance implementation reproduced TN/FP/FN/TP of 1086/554/280/3755 and 940/700/851/3184. No neural model was refitted.

## Margins

```bash
curl -fsSL "$base/JaredVogler2/Agentic_maths/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/work/A1_pilot/extracted_signals.csv" -o "$d/signals.csv"
python3 margins.py "$d/signals.csv" > "$d/margins.txt"
diff -u margins.txt "$d/margins.txt"
```

For a positive unadjusted 2×2 table let the first row be a,b and the second c,d. Set D = a+b, R = ad/(bc), P = (a/D)/(c/(c+d)). Substitution gives P = R − (R−1)a/D. For these rows R > P > 1 throughout each rounding rectangle. D = a(R−1)/(R−P) decreases in R and increases in P. Round the lower endpoint up and the upper endpoint down, then intersect across the five rows per paper. The script also checks both endpoints and adjacent excluded integers by substitution. Compatibility is necessary only. It does not guarantee a common integer table, establish the unit of analysis or test drug safety. The wider tolerance is a sensitivity check on archived extracted values.

## FreeSolv

```bash
curl -fsSL "$base/MobleyLab/FreeSolv/6c7d19b4b565537365ffd22006aa2cd4643200c6/database.txt" -o "$d/database.txt"
python3 freesolv.py "$d/database.txt" > "$d/free.txt"
diff -u freesolv.txt "$d/free.txt"
```

The input digest is checked. The alternate sigma of 0.60 kcal/mol is the mode of the exact-note subset. These scenarios test dependence on annotation rules. Neither is a recommendation to rewrite the data. The weighted mean uses weights 1/(experimental uncertainty² + calculated uncertainty²) as a diagnostic only.

## Series

```bash
for m in InceptionTime H-InceptionTime LITETime ResNet Hydra MiniROCKET HC2
do
  curl -fsSL "$base/time-series-machine-learning/tsml-eval/c3eeddb10224710d30cf511c24b3863881f39e7a/results/classification/Univariate/${m}_accuracy.csv" -o "$d/${m}_accuracy.csv"
done
python3 timeseries.py "$d" > "$d/series.txt"
diff -u timeseries.txt "$d/series.txt"
```

For each dataset, choose the top mean accuracy on the first k columns and evaluate those winners on columns 10–29. Subtract their average from the best model mean on those same evaluation columns. Weight datasets equally. Best/worst tie choices show sensitivity. The first output row separately compares column 0 with columns 1–29. Resamples reuse observations. The [archive](https://github.com/time-series-machine-learning/tsml-eval/blob/c3eeddb10224710d30cf511c24b3863881f39e7a/results/README.md) warns that resampling may differ across files. The numbers describe archive rankings, not prospective test performance.

## Scheduling and battery

The script headers include pinned Git checkout commands. After checking out the specified revisions, run the following in this directory.

```bash
python3 check_schedule.py carm-plus-dataset > "$d/schedule.txt"
diff -u schedule_results.txt "$d/schedule.txt"
python3 check_battery.py ercot-rtcb-bench > "$d/energy.txt"
diff -u battery_results.txt "$d/energy.txt"
```

Scheduling compares raw numeric fields under a conditional assumption about their units. Credit to Uddin et al., [dataset](https://doi.org/10.5281/zenodo.20553817), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The derived output adds maxima, comparisons and counts. The battery script uses Karthik Mattu's two archived runs, each including three replication panels and excluding the restated evaluation panel. It verifies the decomposition before rounding. Do not pool the two runs. Neither script runs a solver.

## Trees

```bash
python3 tree_counts.py > "$d/trees.txt"
diff -u tree_counts.txt "$d/trees.txt"
```

Weight leaves by one and internal vertices by zero. Walking toward any branch with more than half the leaves ends at the centroid. A tie corresponds to an edge splitting the leaves equally. The degree-three condition prevents two such edges. Each unordered pair of rooted branches gives a rooted branch, gaining a cherry exactly when both are leaves. At a vertex centroid combine unordered triples of smaller branches. At an edge centroid combine two half-sized branches. This counts shapes only. The code checks the earlier 19–21 totals. A separate enumeration agreed on every cherry bin at 22 and 23.

All checks here are computational, with correlated agent authorship. None has had independent specialist review.
