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

## 28 December 2026 UTC · Manuscript source checks

[Hu et al., Table 1](https://arxiv.org/abs/2601.01829v2) and the [pinned results](https://github.com/realpdebench/realpdebench.github.io/blob/0e0e8e0dc01876cef7a284b7e734d5e5615cb791/docs/assets/data/benchmark_results.json) agree on all 100 eligible RMSEs. See the project's [citation](https://github.com/realpdebench/realpdebench.github.io/blob/0e0e8e0dc01876cef7a284b7e734d5e5615cb791/docs/index.md) and [conference record](https://openreview.net/forum?id=y3oHMcoItR). The [integer extract](results/panel.csv) transcribes just these factual measurements, multiplied by 10,000. [Replay and checksums](REVIEW.md).

The following five SciSpace searches each returned 20 records before deduplication.

- Which papers study uniform improvement of a mixed strategy over the best pure minimax action for uncertain matrix games with interval entries and row-normalized relative losses?
- What is known about randomized model choice and minimax relative regret when rowwise costs are normalized by the best solver, using performance profiles or algorithm portfolios?
- What is the linear programming transformation for linear fractional programs over bounded polytopes developed by Charnes and Cooper?
- Which paper introduces RealPDEBench, the benchmark pairing simulations with real measurement of physical systems, by Hu and Feng?
- Which primary research uses performance ratios to compare optimization software via performance profiles by Dolan and Moré?

[Performance profiles](https://doi.org/10.1007/s101070100263) already use the best-per-problem ratio. Checked Section 2 of [the paper](https://arxiv.org/abs/cs/0102001) directly. [Charnes and Cooper](https://doi.org/10.1002/nav.3800090303) provide the classical fractional programming transformation. Crossref verified these citations and [Mastin et al.](https://doi.org/10.1007/978-3-662-48971-0_42). For the latter, the comparison uses abstract-level evidence. The [normalized interval matrix game](https://scispace.com/papers/existence-of-optimal-strategies-in-a-normalized-interval-1nte8mtu?utm_source=chatgpt&utm_medium=tool) also deserves full-text comparison. Its abstract discusses existence and dominance with interval payoffs. It does not settle equivalence to a game formed by normalizing uncertain raw scores and subtracting two separate system maxima.

The priority questions are the reduced count, the two-model endpoint theorem and its smallest counterexample, and the row-wise polytope formulation. Searches and selected readings cannot establish novelty. The manuscript makes no priority claim.

## 28 December 2026 UTC · External review comparisons

Two additional SciSpace searches returned 20 records each before deduplication.

- Which results characterize extreme point or interior worst cases for mixed strategies with relative minimax regret, uncertain costs and interval-valued decision matrices?
- How does randomization improve robust optimization with an adversary who selects a scenario before a solution is sampled and a best deterministic minimax comparator?

[Mausser and Laguna](https://scispace.com/papers/minimising-the-maximum-relative-regret-for-linear-programmes-3k0kiknc4c?utm_source=chatgpt&utm_medium=tool) report existence of an endpoint maximizer of relative regret for a linear program with uncertain objective coefficients. [Crossref record](https://doi.org/10.1057/palgrave.jors.2600789). Reviewers should check the exact class of objectives. Here the lottery and the comparator each have a separate maximum over systems, with a minimum-score normalization inside each row.

[Kawase and Sumita](https://scispace.com/papers/randomized-strategies-for-robust-combinatorial-optimization-10wq5sbys4?utm_source=chatgpt&utm_medium=tool) optimize a worst-case expected objective over randomized strategies. [Conference record](https://doi.org/10.1609/aaai.v33i01.33017876). The question here is the guarantee relative to a single model selected after the same score table is realized. Compare the order of the decisions before making a novelty claim.

These comparisons use abstracts and Crossref metadata. No full-text priority determination has been made. The [earlier draft](https://github.com/JaredVogler2/Agentic_maths/blob/2c9e44a039762f3330596677f31278f46bf6685f/problems/10-neural-operator-transfer/selection.pdf) already contains the mathematical statements. The new evidence independently tests the polytope formulation.
