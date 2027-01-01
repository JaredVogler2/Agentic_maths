[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 13 · Machine learning systems

# Designing speculative trees from target-path rank marginals

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/trees/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

A tree can improve the guaranteed number of verified tokens while losing observed matches. Even a small local refit helped in a matched two-size experiment.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [Matched decisions](evidence/transfer.csv) · [Calibration sensitivity](evidence/refresh.txt) · [Second checkpoint](evidence/larger/) · [Pre-specified external workload](WORKLOAD_PLAN.md)

## First questions for review

Check the first-exit marginal argument and how leading siblings change the feasible trees. Would a small local recalibration still help on operational traffic and different model families?

## Study guide

[Read the paper](paper.md) · [Inspect sources and data](SOURCES.md) · [Run a small example](quickcheck.py)

Suppose you can estimate how often each draft rank matches the true greedy target at each depth. Which fixed tree should get the verification budget if the dependence between depths is unknown?

The paper gives a small linear program for the worst-case law, an exact search using ordered trees, and a total variation sensitivity rule. A 25-node example gives an independence-optimal tree a worst mean of 1/3 matched tokens. A five-chain alternative guarantees 11/3 under the same histograms. The ratio can grow linearly with the budget.

A matched probe uses **two 2026 Qwen3.5 checkpoints, 0.8B and 2B**, with each checkpoint’s own multi-token head. Of 512 synthetic operations prompts, 508 changed which six-position string of first choice, second choice and outside labels occurred. Within templates a nominal robust tree transferred from the other checkpoint lost 70 comparisons against refitting and tied ten. The product rule recovered 60.3% and 80.9% of its mean refit gain with one local prompt, averaging over every one-prompt choice within a template and split. The pooled robust choice raised the floor at both sizes while its observed mean fell. These are finite workload comparisons. No latency gain was measured.

Two implementation questions are separate. Theorem 6 bounds the price of requiring every earlier sibling during verification. Theorem 7 supplies a search for the resulting restricted problem. The [two-level tests](scripts/frontier.py) independently solve 107,440 integral flow problems and the [shape tests](scripts/siblings.py) check 84,926 trees.

## Run offline

Use Python 3.12 and run from this folder. The short check uses only the standard library. In an environment with the two pinned numerical libraries installed, replay uses no network and writes no files.

```sh
python -B quickcheck.py
python -m pip install -r requirements.txt
python -B replay.py
```

Allow about ten minutes for full enumeration and linear programs on one CPU. The final line should be `PASS: all offline replay results match.` Each numerical solution used as proof is checked by reconstructing rational primal and dual witnesses. A failed reconstruction stops the replay.

| Files | What to inspect |
|---|---|
| [design.py](scripts/design.py) | First exits, additive penalties, ordered shape search and total variation shift |
| [audit.py](scripts/audit.py), [check record](evidence/checks.txt) | Independent full-path programs, enumeration, product counterexamples, integer and randomization controls |
| [qwen_ranks.csv](evidence/qwen_ranks.csv), [model checks](evidence/qwen_checks.txt) | Raw ranks and cached versus full-prefix comparisons |
| [empirical.py](scripts/empirical.py), [histograms](evidence/histograms.csv) | Splits, training-only decisions, two selectable draft ranks and one pooled tail |
| [designs.csv](evidence/designs.csv), [summary](evidence/empirical.txt) | Every selected tree as one-based rank strings, exact fractional scores and aggregate results |
| [drift.py](scripts/drift.py), [drift record](evidence/drift.txt) | Which evaluation histograms actually remained within the variation budget |
| [figure.py](scripts/figure.py) | Optional redraw of [the coupling diagram](figures/coupling.pdf) using Matplotlib 3.10.8 |

The rows above point to the 0.8B data. See the [2B data](evidence/larger), the [matched transfer](evidence/transfer.txt), [all transfer decisions](evidence/transfer.csv) and [recalibration](evidence/refresh.txt). The [tie analysis](scripts/ties.py) bounds the sensitivity to alternative optima. [Refresh calculations](scripts/refresh.py) enumerate the equivalent of 10,199,296 subsets after grouping. The [direct check](scripts/recheck_refresh.py) covers every individual prompt and pair. The [figure](figures/refresh.pdf) can be regenerated with [plot_refresh.py](scripts/plot_refresh.py) and Matplotlib 3.10.8.

## Optional model regeneration

The following commands use an isolated Python 3.12 environment with at least 8 GB available RAM and several GB of free disk for the smaller model. Allow 20 GB free RAM for comfortable headroom and at least 10 GB of disk for both. Run one model at a time. They install the CPU dependencies, fetch about 6.3 GB of public checkpoint files outside the study, validate their digests and rerun the neural probe. The main runs took about 22 and 54 minutes on one CPU. The independent head checks add several minutes. Hardware and kernel choices can affect close ties.

```sh
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.10.0+cpu
python -m pip install -r scripts/requirements-model.txt
python -B scripts/fetch_qwen.py ../local-qwen35
python -B scripts/qwen.py ../local-qwen35
python -B scripts/retest_head.py ../local-qwen35
python -B scripts/fetch_2b.py ../local-qwen35-2b
python -B scripts/qwen.py ../local-qwen35-2b --2b
python -B scripts/retest_head.py ../local-qwen35-2b --2b
```

The [extraction code](scripts/qwen.py) supplies all prompts, seeds and deterministic decoding choices. It does not load third-party Python code from the model repository. The checkpoint licenses, revisions and experimental limits are in [SOURCES.md](SOURCES.md).

## Review priorities

Verify why an exit consumes its missing rank in the marginal program and why the variation shift must preserve the original center order. For a systems study, compare a current multi-head or diffusion drafter under complete and success-censored rank logging, measure costs by tree shape and test the same decisions across workloads.

## Cross-family extension

[Analysis plan for the December 2026 Dory release](CROSS_FAMILY_PLAN.md). Extraction began before this plan was written. The two-checkpoint results above use Qwen3.5 only.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
