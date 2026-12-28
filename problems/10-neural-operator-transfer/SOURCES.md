# Sources for Neural operators on real systems

[Problem](README.md) · [Screening method](../../publication_scout/scouts/2026-12-27-cross-disciplinary/SOURCES.md)

## Research and data links

- [SC-06](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/LITERATURE/CODEX_SCOUT_2026-10-03.md#L105-L119)
- [RealPDEBench](https://scispace.com/papers/realpdebench-a-benchmark-for-complex-physical-systems-with-sws6icl9s40o?utm_source=chatgpt&utm_medium=tool)
- [Retain-and-Repair](https://scispace.com/papers/beyond-simulation-retain-and-repair-neural-operators-for-xlhmhgmlbg3n?utm_source=chatgpt&utm_medium=tool)
- [shared physics responses](https://scispace.com/papers/shared-physics-responses-recover-hidden-rankings-in-neural-2kdjgznlfjqg?utm_source=chatgpt&utm_medium=tool)

## Literature search

SciSpace, 27 December 2026. Each query returned 20 records. Screening used titles and selected abstract excerpts. Publication status and priority need confirmation.

- What independent studies compare RealPDEBench metrics for predicting real-world transfer of neural PDE solvers?
- Has RealPDEBench been evaluated for cross-system prediction of held-out model ranks using only simulation metrics?

### Selected records

- [RealPDEBench: A Benchmark for Complex Physical Systems with Real-World Data](https://scispace.com/papers/realpdebench-a-benchmark-for-complex-physical-systems-with-sws6icl9s40o?utm_source=chatgpt&utm_medium=tool) — 2026 · Peiyan Hu, Haodong Feng, Hongyuan Liu · Journal Article
- [Beyond Simulation: Retain-and-Repair Neural Operators for Real-World Adaptation](https://scispace.com/papers/beyond-simulation-retain-and-repair-neural-operators-for-xlhmhgmlbg3n?utm_source=chatgpt&utm_medium=tool) — 2026 · Woojin Cho, Junghwan Park · Journal Article
- [Shared Physics Responses Recover Hidden Rankings in Neural Operator Libraries](https://scispace.com/papers/shared-physics-responses-recover-hidden-rankings-in-neural-2kdjgznlfjqg?utm_source=chatgpt&utm_medium=tool) — 2026 · Hanbing Liang, Fujun Liu · Journal Article

## 27 December 2026 · Follow-up evidence

- [official leaderboard](https://github.com/realpdebench/realpdebench.github.io/blob/0e0e8e0dc01876cef7a284b7e734d5e5615cb791/docs/leaderboard.md)
- [165-row archive](https://github.com/realpdebench/realpdebench.github.io/blob/0e0e8e0dc01876cef7a284b7e734d5e5615cb791/docs/assets/data/benchmark_results.json)

## 28 December 2026 · Randomized regret and benchmark uncertainty

Two SciSpace questions returned 20 results each, with duplicates. The comparison below uses the accessible abstracts and metadata.

- How does randomized minimax regret compare to the best deterministic choice under interval uncertainty in costs or payoff matrices?
- How can robustness certificates for algorithm selection compare randomized portfolios against a hindsight optimal single model under uncertain benchmark performance ratios?

[Mastin, Jaillet and Chin](https://scispace.com/papers/randomized-minmax-regret-for-combinatorial-optimization-34u0qvejxi?utm_source=chatgpt&utm_medium=tool) describe randomized minimax regret with a cost adversary that knows the distribution but cannot see the draw. The strategic timing is established work. [Cameron, Hoos and Leyton-Brown](https://scispace.com/papers/bias-in-algorithm-portfolio-performance-evaluation-3npyxd57oj?utm_source=chatgpt&utm_medium=tool) discuss bias when a virtual best solver is scored using random runs. [Engelen, Junges and Pérez](https://scispace.com/papers/adaptive-policy-portfolios-for-robust-markov-decision-6t93s0p08he8?utm_source=chatgpt&utm_medium=tool) consider adaptive policy portfolios under uncertain dynamics. The [current question](UNCERTAINTY.md) uses a single draw with no online selector and a comparator that minimizes the maximum normalized loss across systems. Its cost table is also the one used to score the lottery.

The specific claims requiring prior-art review are the 4nm² reduction for independent positive score intervals and the interior failure for this comparator. Neither the general use of games nor the phenomenon of uncertainty in a model ranking is claimed as new. No exhaustive literature or patent search has been performed.
