# Metallic glass prediction

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Reproduce](REPRODUCE.md)

**Materials and neural networks** · Computational follow-up · 28 December 2026

## Research question

Do model rankings survive when every composition containing the same set of elements stays in one partition? This matters when screening an unfamiliar alloy family. [Imbalance is known](https://scispace.com/papers/efficient-learning-strategy-for-predicting-glass-forming-3xb35g2d21?utm_source=chatgpt&utm_medium=tool). The narrow question is whether the [CrabNet archive](https://github.com/anthony-wang/CrabNet/tree/457b4d4835737ecbe4dd33e53174bd818bd82143/publication_predictions) supports that transfer claim. [Wang et al.](https://scispace.com/papers/compositionally-restricted-attention-based-network-for-1gvm5fy83f?utm_source=chatgpt&utm_medium=tool)

**Current result.** ExtraTrees led the neural network under all three threshold rules on all three partitions, even with equal weight per system within class.

## Next test

Repeat the same nested selection for CrabNet with a fixed training budget. Estimate variation across independent system samples.

## Progress log

### 2026-12-28 · Tuning thresholds without using the outer test folds

Many alloys can share one set of elements. To reduce the influence of the most studied systems, average accuracy separately within each class of each represented system, then across systems in that class, then across the two classes. The 5,675 alloys represent 393 systems, with 166 contributing negative examples and 367 contributing positive examples.

| Threshold rule | ExtraTrees row score | MLP row score | ExtraTrees system score | MLP system score |
|---|---:|---:|---:|---:|
| Fixed 0.50 | 0.7241 | 0.6829 | 0.6905 | 0.6586 |
| Tune for row balanced accuracy | 0.7459 | 0.6999 | 0.7238 | 0.6607 |
| Tune for system balanced accuracy | 0.7411 | 0.7025 | 0.7209 | 0.6627 |

Entries are means over the three existing element-set partitions. For each of five test folds, train on the other four. Use inner predictions from three training folds to choose a threshold on 0.05–0.95 in steps of 0.01. Scores strictly above it predict positive. Break ties by proximity to 0.50 then lower threshold. Reusing learners that exclude the same pair of folds gives 90 fits across models and partitions. The 100-tree and 64/32-unit neural baselines both use seed 23. We held the network at 40 passes.

All six fixed-threshold row scores reproduced the [earlier values](results/glass_models.txt) to six decimals. An explicit average of within-system scores agrees with the sample-weight implementation. Partitions use label counts for stratification and reuse the same data. These comparisons do not estimate uncertainty across new materials programs or test CrabNet.

[Script](scripts/system_weight.py) · [Thresholds and scores](results/system_weight.csv). Use the [pinned CrabNet files](REPRODUCE.md) with NumPy 2.3.5 and scikit-learn 1.8.0. Set `root` to the directory containing `data/matbench_cv/glass`, or omit both path arguments to download the files.

```bash
python3 -B scripts/glass_folds.py "$root" | python3 -B scripts/system_weight.py "$root" | diff -u results/system_weight.csv -
```

### 2026-12-27 — Matched neural and tree baselines

**The tree model kept its lead, but the margin more than halved.** For the same 5,675 alloys, we trained a multilayer perceptron (MLP) and an ExtraTrees classifier on atomic fractions. ExtraTrees won all nine comparisons across three element-set-disjoint partitions and three model seeds. Balanced accuracy is the average of the two class recalls.

| Model | Partition | Negative recall | Positive recall | Balanced accuracy |
|---|---|---:|---:|---:|
| MLP | Archived | 60.81% | 91.69% | 76.25% |
| MLP | Disjoint | 47.26% | 89.55% | 68.40% |
| ExtraTrees | Archived | 75.45% | 93.99% | 84.72% |
| ExtraTrees | Disjoint | 59.60% | 85.03% | 72.31% |

The ExtraTrees lead fell from **8.47 to 3.91 percentage points**. The central 95% range for the disjoint lead was 2.18 to 5.81 points across 5,000 paired bootstrap draws of 393 entire element sets. This measures sensitivity to the systems sampled, conditional on fixed predictions. It omits uncertainty from refitting and correlations between systems sharing individual elements.

Each model used one fixed configuration and no validation or tuning. Each of 120 fits used four of five folds. The MLP used 64 and 32 hidden units and 40 epochs. ExtraTrees used 100 trees. Each disjoint fold retained 807 positives and 328 negatives. These are new baseline fits. The published CrabNet model remains untested on this split.

[Model comparison script](scripts/glass_models.py) · [Full results by seed](results/glass_models.txt)

Use Python 3.12, NumPy 2.3.5, scikit-learn 1.8.0 and threadpoolctl 3.6.0. From this folder run the following after installing dependencies. Both scripts accept the same optional checkout path as the earlier pilot.

```bash
python3 scripts/glass_folds.py > folds.csv
python3 scripts/glass_models.py < folds.csv
```

Next, repeat with the original attention model, keeping all validation and tuning within the outer training systems. Compare its grouped advantage against ExtraTrees before choosing a model for unfamiliar alloy families.

### 2026-12-27 · Initial pilot

Four prediction archives cover 5,675 alloys, omitting five single elements. Just 101 scored rows had element sets absent from both training and validation. Of those 101, 96 were positive. Always predicting positive beat all four on raw accuracy at an analyst-chosen 0.5 threshold. With only five negatives the comparison is fragile. [Counts](results/glass.txt)

A [deterministic split](scripts/glass_folds.py) keeps all 393 element sets disjoint across five folds, each with 807 positives and 328 negatives. With the same alloys, a simple nearest-neighbor model fell from **79.64% to 68.11% balanced accuracy**. [Baseline](results/glass_baseline.txt)

#### Original pilot files

- [Run instructions](REPRODUCE.md)
- Code — [glass.py](scripts/glass.py) · [glass_baseline.py](scripts/glass_baseline.py) · [glass_folds.py](scripts/glass_folds.py)
- Saved outputs — [glass.txt](results/glass.txt) · [glass_baseline.txt](results/glass_baseline.txt)
