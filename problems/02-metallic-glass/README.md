# Metallic glass prediction

[All problems](../README.md) · [Sources](SOURCES.md) · [Reproduce](REPRODUCE.md)

**Materials and neural networks** · Pilot · 27 December 2026

## Research question

Do model rankings survive when every composition containing the same set of elements stays in one partition? This matters when screening an unfamiliar alloy family. [Imbalance is known](https://scispace.com/papers/efficient-learning-strategy-for-predicting-glass-forming-3xb35g2d21?utm_source=chatgpt&utm_medium=tool). The narrow question is whether the [CrabNet archive](https://github.com/anthony-wang/CrabNet/tree/457b4d4835737ecbe4dd33e53174bd818bd82143/publication_predictions) supports that transfer claim. [Wang et al.](https://scispace.com/papers/compositionally-restricted-attention-based-network-for-1gvm5fy83f?utm_source=chatgpt&utm_medium=tool)

## Evidence and limits

Four prediction archives cover 5,675 alloys, omitting five single elements. Just 101 scored rows had element sets absent from both training and validation. Of those 101, 96 were positive. Always predicting positive beat all four on raw accuracy at an analyst-chosen 0.5 threshold. With only five negatives the comparison is fragile. [Counts](results/glass.txt)

A [deterministic split](scripts/glass_folds.py) keeps all 393 element sets disjoint across five folds, each with 807 positives and 328 negatives. With the same alloys, a simple nearest-neighbor model fell from **79.64% to 68.11% balanced accuracy**. [Baseline](results/glass_baseline.txt)

## Next test

Refit neural and tree baselines with disjoint validation groups, several group assignments and matched tuning budgets. Report both class recalls and resample whole systems for intervals. Withhold a model ranking if it changes across assignments. The measured drop belongs to the simple baseline.

## Files

- [Run instructions](REPRODUCE.md)
- Code — [glass.py](scripts/glass.py) · [glass_baseline.py](scripts/glass_baseline.py) · [glass_folds.py](scripts/glass_folds.py)
- Saved outputs — [glass.txt](results/glass.txt) · [glass_baseline.txt](results/glass_baseline.txt)
