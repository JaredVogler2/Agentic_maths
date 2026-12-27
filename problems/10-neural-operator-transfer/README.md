# Neural operators on real systems

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Original lead SC-06](../../publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L105)

**Neural operators and physical simulation** · Computational follow-up · 27 December 2026

## Research question

Can a score computed in simulation select a model that performs well on real measurements from a previously unseen system? This would reduce the need for expensive calibration measurements.

**Current result.** Real-test data identified in all training regimes. Five-system comparison complete.

## Next test

Obtain matched simulation-test predictions for the ten-model panel. Freeze metric choice before looking at real outcomes and compare against the cross-system baseline.

## Progress log

### 2026-12-27 · A benchmark limitation and a five-system test

The [official leaderboard](https://github.com/realpdebench/realpdebench.github.io/blob/0e0e8e0dc01876cef7a284b7e734d5e5615cb791/docs/leaderboard.md) explicitly evaluates on **real-world test data**, including rows labelled `simulated_training`. Treating those scores as simulation-only predictors would expose real outcomes during selection. The [165-row archive](https://github.com/realpdebench/realpdebench.github.io/blob/0e0e8e0dc01876cef7a284b7e734d5e5615cb791/docs/assets/data/benchmark_results.json) supports a narrower test.

We took the ten models with complete scores for six common metrics before fine-tuning and RMSE after it. DMD lacks the necessary scores. For each held-out system, we chose the model with lowest mean relative excess RMSE on the other four, then measured its relative shortfall against the best on the held-out system. Each training paradigm was evaluated separately. This rule uses no scores from the target system to make the choice.

| System | Simulated training, excess RMSE | Real fine-tuning, excess RMSE |
|---|---:|---:|
| Cylinder | 50.00% | 60.41% |
| Controlled cylinder | 48.50% | 7.59% |
| Fluid–structure interaction | 16.59% | 15.48% |
| Foil | 2.71% | 15.96% |
| Combustion | 12.01% | 0.00% |
| Mean | **25.96%** | **19.89%** |

As a separate retrospective diagnostic, 42 of 225 model pairs reversed order from before to after fine-tuning, with four ties. Choosing a pre-fine-tuning metric on four systems selected the same model as pre-fine-tuning RMSE on the fifth in all five rotations. That diagnostic uses real target data and cannot answer the simulation-only question. Five related datasets provide limited evidence, and no models were retrained here.

[Script](scripts/transfer.py) · [Per-system log](results/transfer.txt). Run from this folder with Python 3.12.

```bash
set -eu
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/realpdebench/realpdebench.github.io/0e0e8e0dc01876cef7a284b7e734d5e5615cb791/docs/assets/data/benchmark_results.json -o "$d/bench.json"
python3 scripts/transfer.py "$d/bench.json" > "$d/transfer.txt"
diff -u results/transfer.txt "$d/transfer.txt"
```

### 2026-12-27 · Initial review

[SC-06](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L105-L119) identified [RealPDEBench](https://scispace.com/papers/realpdebench-a-benchmark-for-complex-physical-systems-with-sws6icl9s40o?utm_source=chatgpt&utm_medium=tool), with five paired datasets. [Retain-and-Repair](https://scispace.com/papers/beyond-simulation-retain-and-repair-neural-operators-for-xlhmhgmlbg3n?utm_source=chatgpt&utm_medium=tool) addresses adaptation and [shared physics responses](https://scispace.com/papers/shared-physics-responses-recover-hidden-rankings-in-neural-2kdjgznlfjqg?utm_source=chatgpt&utm_medium=tool) address model ranking. The narrower test concerns transferring a metric-selection rule across physical systems before observing the held-out measurements. This is a competitive area with significant overlap risk.
