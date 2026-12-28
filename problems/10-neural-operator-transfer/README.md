# Neural operators on real systems

[Manuscript](selection.pdf) · [LaTeX](selection.tex) · [Verification guide](REVIEW.md) · [External review](external/START.md) · [All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Original lead SC-06](../../publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L105)

**Neural operators and physical simulation** · External review draft · 28 December 2026

## Research question

Can a score computed in simulation select a model that performs well on real measurements from a previously unseen system? This would reduce the need for expensive calibration measurements.

**Current result.** After fine-tuning, a single randomized choice guarantees 2.83 percentage points of improvement in worst expected relative RMSE over the best fixed model on every table within ±0.00005 of the archive. A 1.5% relative uncertainty box eliminates the guarantee. An endpoint-only test misses the failure.

## Next test

Check the [shorter game and row-polytope extension](selection.pdf) against prior work on randomized regret. Use paired runs to constrain joint score errors. Freeze the rule and obtain both simulation-test and real-test RMSE for additional systems. Compare against deterministic selection and prediction averaging separately.

## Progress log

### 2026-12-28 UTC · Independent test of joint score constraints

The [external review draft](selection.pdf) adds a direct check of the joint-score theorem. A [new program](scripts/polytope_audit.py) implements both stages of the LP and separately solves small instances by cutting whole score tables at ties. All **40 two-system tests** agreed with exact arithmetic within 10⁻⁹ for both value and policy guarantee. The LP also reproduced all 16 full-box benchmark values and signs. [Proof of the check](POLYTOPES.md) · [Log](results/polytope_audit.txt).

The [offline replay](external/replay.sh) now runs the 1,270 adversary programs from the integer extract. Running them from the pinned source JSON gave the same results. The [review questions](external/START.md) and [report](external/REPORT.pdf) ask specialists to check the theorem, priority and scope. Generalization to new systems and validation of the joint error assumptions remain open.

### 2026-12-28 UTC · When do interval endpoints suffice?

The [eight-page draft](selection.pdf) proves that two extreme tables suffice for two models. With just two systems and three models, testing every endpoint can predict a strict advantage that vanishes inside a single arbitrarily narrow interval. Each system's ranking stays fixed throughout. The result isolates the smallest dimensions where this failure is possible.

The new bound of **nm(3m−1)/2 payoff rows** improves the earlier 4nm² bound. In the fine-tuned 1.5% test the number of distinct rows falls from 166 to 96 with the same exact value. We also give a linear program for joint score constraints within each system. In one example a common scale factor gives an advantage of 7/15. Allowing the scores to vary separately over the same ranges changes the value to −5/46.

All [100 scores](results/panel.csv) agreed with Table 1 of RealPDEBench and the pinned JSON. The [new implementation](scripts/reduced.py) checked all 17 certificates and 1,200 synthetic examples. See the [log](results/reduced.txt) and [review guide](REVIEW.md). Human review, novelty and generalization to unseen systems remain open.

### 2026-12-28 UTC · How much score error can the advantage withstand?

An [exact finite game](UNCERTAINTY.md) compares a lottery against the best fixed model **on the same perturbed panel**. For n systems and m models it suffices to test at most 4nm² payoff rows. A two-system example proves that checking the corners of an uncertainty box can give a false guarantee even when the width is arbitrarily small.

After real fine-tuning the maximum relative radius supporting a strict advantage lies between 1.48164% and 1.48165%. For simulation training it lies between 4.60854% and 4.60855%. At 1.5% after fine-tuning the endpoint test gives +0.161 points while the full box gives −0.044. In a [three-model subpanel](UNCERTAINTY.md#a-three-system-witness-without-a-solver), one draw wins on all 512 corners but two admissible tables suffice to defeat every draw. The [exact certificates](results/uncertain.json) and [independent optimization](results/check_uncertain.txt) agreed. These bounds concern five measured systems. They do not establish the size of real measurement errors or transfer to new systems.

[Method and replay](UNCERTAINTY.md#independent-checks-and-replay) · [Stress tests](results/uncertain.txt) · [Literature comparison](SOURCES.md)

### 2026-12-28 · Minimax selection over five measured systems

For each system divide each model’s RMSE by the smallest RMSE of the ten eligible models, subtract one and multiply by 100. Exclude DMD as in the earlier comparison. Choose probabilities to minimize the largest expected loss across the five systems. This means drawing **one model** independently of the system. The scores cannot evaluate averaging predictions.

| Training regime | Best fixed worst loss | Randomized worst expected loss | Optimal draw on the known panel |
|---|---:|---:|---|
| Simulated training | 39.521% | 23.534% | CNO 1021/2524, DPOT-S-FT 1503/2524 |
| Real fine-tuning | 15.957% | 12.623% | DPOT-L-FT 11186/14141, U-Net 2955/14141 |

The [solver](scripts/robust.py) uses linear programming to find candidate supports. Exact rational probabilities then bound every system from above. A second distribution over systems bounds every model from below at exactly the same value, proving the finite game optimum for the archived numbers.

After fine-tuning, learning on four systems and testing on the fifth yields mean loss **17.18%** for randomization and **19.89%** for either deterministic rule. The maximum falls from 60.41% to 49.80%. Learning on three systems leaves the maximum unchanged at 60.41% after fine-tuning. Before fine-tuning, the randomized rule actually trails deterministic minimax on the three-system training rotations. These small overlapping comparisons do not guarantee generalization. All test scores are measured on real systems, including the simulated-training rows.

[Probabilities, dual witnesses and held-out scores](results/robust.txt). Use SciPy 1.17 and the pinned JSON download below, SHA-256 `22c12e235d7335668787055757e287cf5137e3021c0220e0c8721c7a3fbc5811`.

```bash
python3 -B scripts/robust.py "$d/bench.json" | diff -u results/robust.txt -
```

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
