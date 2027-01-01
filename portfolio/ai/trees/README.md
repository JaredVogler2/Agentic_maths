[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 13 · Machine learning systems

# Designing speculative trees from target-path rank marginals

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/trees/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

Moving a verification tree from Qwen3.5-2B to Dory 2.0 4B lost 1.544 matches per prompt against refitting. A first-choice chain came within 0.001 of the local mean on these four templates.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [Measured times on RWKV](speed.pdf) · [Timing protocol](SPEED_PLAN.md) · [Protecting the chain](protection.pdf) · [Dory comparison](dory.pdf) · [All ties](ties.pdf) · [Chain control](evidence/chain.txt) · [Calibration subsets](evidence/cross_refresh.txt) · [Within Qwen](evidence/transfer.csv) · [External workload plan](WORKLOAD_PLAN.md)

## First questions for review

Check the use of the missing rank at first exit. Repeat the comparison when earlier numerical siblings are mandatory and on separate operating workloads.

## Study guide

[Read the paper](paper.md) · [Inspect sources and data](SOURCES.md) · [Run a small example](quickcheck.py)

Suppose you can estimate how often each draft rank matches the true greedy target at each depth. Which fixed tree should get the verification budget if the dependence between depths is unknown?

The paper gives a small linear program for the worst-case law, an exact search using ordered trees, and a total variation sensitivity rule. A 25-node example gives an independence-optimal tree a worst mean of 1/3 matched tokens. A five-chain alternative guarantees 11/3 under the same histograms. The ratio can grow linearly with the budget.

A matched probe uses **two 2026 Qwen3.5 checkpoints, 0.8B and 2B**, with each checkpoint’s own multi-token head. Of 512 synthetic operations prompts, 508 changed which six-position string of first choice, second choice and outside labels occurred. Within templates a nominal robust tree transferred from the other checkpoint lost 70 comparisons against refitting and tied ten. The product rule recovered 60.3% and 80.9% of its mean refit gain with one local prompt, averaging over every one-prompt choice within a template and split. The pooled robust choice raised the floor at both sizes while its observed mean fell. These are finite workload comparisons. No latency gain was measured.

**December 2026 checkpoint check.** On the same user messages, moving a static robust tree from Qwen3.5-2B to Dory 2.0 4B lost 1.544 matched tokens per prompt against refitting. One template drove 87% of that loss. An unfitted chain that always tries the first choice came within 0.001 of the local Dory mean. See the [results and limitations](DORY.md) and [analysis of all ties](TIES.md).

**Protecting the old rule.** [Theorem 9](PROTECTION.md) asks what guarantee remains if the new tree may lose at most a specified amount to a first-choice chain on *each* possible joint law. At uniform ranks it gives the exact answer for deterministic and randomized choices, with or without mandatory earlier siblings. See the [construction](scripts/protection.py), [independent program](scripts/protection_test.py), [equal-list solver](scripts/tickets.py) and [finite checks](evidence/tickets.json).

Two implementation questions are separate. Theorem 6 bounds the price of requiring every earlier sibling during verification. Theorem 7 supplies a search for the resulting restricted problem. The [two-level tests](scripts/frontier.py) independently solve 107,440 integral flow problems and the [shape tests](scripts/siblings.py) check 84,926 trees.

**Timing control on a separate architecture.** The [planned speed comparison](SPEED_PLAN.md) gave no exceptions in 94 observed adaptive pass savings at the same output. The static setting cut pass count 15 times and lost time in 11. See [paired measurements](SPEED.md) for the RWKV-7 results and timing-error bounds. These observations cannot determine Qwen or Dory latency. Run the offline check with `python -B speed/check.py`. The optional `python -B speed/source.py` verifies the original public files with network access.

## Run offline

Use Python 3.12 and run from this folder. The short check uses only the standard library. In an environment with the two pinned numerical libraries installed, replay uses no network and writes no files.

```sh
python -B quickcheck.py
python -m pip install -r requirements.txt
python -B replay.py
```

Allow roughly 10–30 minutes for full enumeration and linear programs on one CPU. The final line should be `PASS: all offline replay results match.` Each numerical solution used as proof is checked by reconstructing rational primal and dual witnesses. A failed reconstruction stops the replay.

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

See [the Dory comparison](DORY.md), [all training optima](TIES.md), [rank labels](evidence/dory/dory_ranks.csv), [results by template](evidence/chain.txt), [subset comparisons](evidence/cross_refresh.txt) and [the additional workload plan](WORKLOAD_PLAN.md). The main cross-family result concerns one change in a decoding decision. The two models use different input wrappers, designs and tokenizers.

### Optional Dory model checks

Use the environment above. The following checks need about 8.3 GB of additional model files and a suitable CPU. The primary run used a three-thread float32 configuration on Linux and took about five hours. The independent four-case check uses NumPy. An archived-rank comparison alone needs no model data.

~~~sh
python -B scripts/dory_retest.py --check-archive
python -B scripts/fetch_dory.py ../local-dory
python -B scripts/dory.py ../local-dory
python -B scripts/dory_retest.py ../local-dory
~~~

The separate C++ check needs the [BF16 GGUF file](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-GGUF/tree/6bdd132240c02cf2ba0c922079eb65a6532bf627) from NVIDIA and the pinned source in the [source record](SOURCES.md). This adds about 8.3 GB plus a build directory. Our run used Linux, CMake 3.31.6 and GCC 14.2. The example assumes the pinned source has been unpacked into a sibling directory called llama-dory and the model saved as dory.gguf beside this study. The GitHub archive at commit 98738892f86939ae07284cf42bee617f5e3fa748 used here had SHA-256 b19c0f3d6f7f466382596654166744fe620e036d5e1865413168d865f9c0d00e.

~~~sh
cmake -S ../llama-dory -B ../build-dory \
  -DCMAKE_BUILD_TYPE=Release -DLLAMA_BUILD_COMMON=OFF -DLLAMA_BUILD_TESTS=OFF \
  -DLLAMA_BUILD_SERVER=OFF -DLLAMA_BUILD_TOOLS=OFF -DLLAMA_BUILD_EXAMPLES=OFF \
  -DLLAMA_BUILD_APP=OFF -DLLAMA_OPENSSL=OFF -DBUILD_SHARED_LIBS=ON \
  -DGGML_NATIVE=ON -DGGML_CUDA=OFF -DGGML_OPENMP=ON -DGGML_CCACHE=OFF \
  -DGGML_CPU_ALL_VARIANTS=OFF
cmake --build ../build-dory --target llama --parallel 2
g++ -O2 -std=c++17 -I../llama-dory/include -I../llama-dory/ggml/include \
  scripts/native_check.cpp -L../build-dory/bin \
  -Wl,-rpath,"$PWD/../build-dory/bin" -lllama -lggml -lggml-base \
  -o ../check-dory
python -B scripts/native_check.py ../local-dory ../dory.gguf ../check-dory
~~~

The C++ test retokenizes each message, checks all seven target choices, then scores the draft on the original target path. It uses float32 attention caches and disables flash attention. The build and checkpoint have separate upstream licensing terms.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
