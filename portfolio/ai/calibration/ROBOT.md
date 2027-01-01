# What can two robot judges tell an inspection supervisor?

A supervisor accepts attempts that one vision-language model calls successful. Should a second judge have veto power? On 1,472 real robot attempts a veto lowered the failure share but removed 142 genuine successes. For a budget of 39 reviews the first model's own confidence was more useful for triage than the second model's score. For a completed batch, the detailed outcome reports identify a list of 39 containing exactly 38 recorded failures, whatever the missing human links.

**Evidence status.** The first two sections implement a [plan posted before retrieval of the linked outcomes](https://github.com/JaredVogler2/Agentic_maths/blob/374fd34d6065f57bb516b93bb9592ad2a6de2277/portfolio/ai/calibration/ROBOT_PLAN.md). The data, human outcomes and baseline metrics were already public. We knew the published aggregates and task counts. This is a retrospective secondary analysis of recorded decisions. Optimizing review lists, their number and score coarsening are exploratory. A guarantee here ranges over completions of fixed counts in a past batch. It gives no safety or forecasting assurance.

## When both judges must accept

We used [Robot Rollout Judging at its locked revision](https://huggingface.co/datasets/vnmoorthy/robot-rollout-judging/tree/5588cd3d5b02f7b2b68f71275e5506cd9814ab18). The test split contains 362 human-rated successes and 1,110 failures from 82 runs over seven tasks. Each attempt has a Boolean verdict and a confidence from two judges. The reported calls date to November 2026. **A** is Claude Sonnet 5.5. **B** is GPT-5.4-mini-2026-03-17, with low reasoning effort and high image detail. Both saw images from the same attempts. We joined the two released prediction files to the test labels by ID with exact one-to-one coverage. We made no new model calls.

| Rule | Accepted | Human successes | Failures | Failure share | True successes retained |
|:--|--:|--:|--:|--:|--:|
| A | 389 | 325 | 64 | 16.45% | 89.78% |
| B | 263 | 191 | 72 | 27.38% | 52.76% |
| Both | 193 | 183 | 10 | 5.18% | 50.55% |

The published balanced accuracies, yields and failure shares round correctly for both judges. Requiring agreement removed 54 failures and 142 successes. A veto improves the simple additive loss exactly when a missed failure costs more than $142/54$ times as much as rejecting a success, ignoring all other costs.

### Which facts are recoverable from separate reports?

Suppose the human labels are unavailable at the attempt level. We know how both judges scored each attempt, so we know which 193 both accepted. Each judge separately reports human successes and failures within certain categories. How many failures can lie in the intersection? Preserve the margins exactly with binary human outcomes.

In the primary comparison a category is a task, verdict and exact success score. For confidence $c$ in the verdict the score is $c$ for a positive verdict and $1-c$ otherwise. All input decimals become rational numbers. This preserves ordinary within-task threshold tables and ties. The constraints omit duration-matched statistics and the benchmark's run-split calibration procedure.

| Reports retained for each judge | Both-positive failures | Failure share | Strictly better than A? |
|:--|--:|--:|:--|
| Verdict only | 2 to 39 | 1.04% to 20.21% | Unresolved |
| Task and verdict | 9 to 20 | 4.66% to 10.36% | Yes |
| **Task, verdict and score** | **10 to 11** | **5.18% to 5.70%** | **Yes** |
| Also keep run | 10 | 5.18% | Yes |

Every endpoint is attained. The primary answer is yes since $11/193<64/389$. Even the coarser task reports settle the sign. Global verdict tables allow either sign and straddle 20%. That number is a descriptive reference from the benchmark. These are raw verdicts with no fitted threshold.

### Why the bounds are sharp

Within each stratum make a bipartite graph with one vertex per category of A or B. An attempt is an edge. The number of failures reported at a vertex is its required degree in the selected failure edges. Parallel edges can be replaced by an integer capacity. Every human labeling gives a feasible selection, and every integral selection extends to a labeling by choosing that many entries per cell. For a fixed rule use its inclusion probabilities as costs. Minimum and maximum feasible costs are sharp bounds on expected catch. Compare two rules using the difference of their costs on the **same** flow.

The [integer solver](robot/bounds.py) starts from a feasible assignment and improves along residual cycles. It verifies full margins and equal primal and dual values. A [separate calculation](robot/crosscheck.py) used an expanded 1,472-variable linear program with independent scoring and grouping. It reproduced 14 endpoints and seven observed objectives. We constructed these score tables for the experiment. They are more detailed than the benchmark card.

## If a reviewer can override failures

Consider a hypothetical perfect reviewer who removes failures and leaves all genuine successes in place. Inspecting every A-positive, B-negative attempt takes 196 reviews. It catches 54 failures in the observed table and retains all 325 genuine successes originally accepted by A. The primary reports allow 53 or 54 catches, leaving a failure share between $10/335$ and $11/336$, about 2.99% to 3.27%. The cost of review matters.

### A budget of 39

Ten percent of A's 389 acceptances rounded up gives 39 reviews. The two score policies inspect the lowest success scores first among A positives. A partial tie is sampled uniformly without replacement. Expectations here are over the sampling rule conditional on a fixed assignment of human labels.

| Fixed ranking or sample | Worst mean | Observed mean | Best mean |
|:--|--:|--:|--:|
| Lowest score from A | 23.14 | 23.14 | 23.14 |
| Lowest score from B | 11.50 | 11.75 | 12.00 |
| Uniform sample | 6.42 | 6.42 | 6.42 |

The exact A value is $671/29$. A's reports themselves determine the result of an A-only threshold with uniformly resolved ties. The B-minus-A mean contrast lies in $[-675/58,-323/29]$ and is $-1321/116$ on the recorded labels. B's veto and B's ranking give different answers to different operational questions.

After catching $c$ failures the residual share is $(64-c)/(389-c)$. To reach the planned 10% stress threshold requires **28 actual catches**. None of the three fixed rules reaches 28 in expectation under any primary completion. A statement about the mean does not give the probability of reaching a target on a particular draw.

### Where the disagreement comes from

| Task | Both accept | Failures | A alone accepts | Failures |
|:--|--:|--:|--:|--:|
| Stack blocks | 21 | 6 | 7 | 4 |
| Unclip cable | 14 | 0 | 22 | 2 |
| Eye drops to basket | 10 | 0 | 87 | 9 |
| Eye drops to shelf | 55 | 1 | 5 | 5 |
| Insert ring | 64 | 3 | 3 | 2 |
| Insert tool | 5 | 0 | 61 | 31 |
| Remove tool | 24 | 0 | 11 | 1 |
| **Total** | **193** | **10** | **196** | **54** |

The substantial loss of genuine success on the basket task and concentration of failures on tool insertion argue against a universal veto policy. These counts describe selected attempts on one robot platform.

## Exploratory audit design

Consider a completed batch with separate outcome summaries, where the labels linking the two decisions have been lost or withheld. The reviewer sees both verdicts on each attempt and can use those summaries to design a list. What is the largest guaranteed expected catch against *any* compatible linkage? Lists are limited to A positives. Each contains 39 distinct entries. The actual draw is private and follows the choice of the unknown labels.

| Reports | Best fixed list | Best random list | Reviews for mean 28 | Reviews for sure 28 |
|:--|--:|--:|--:|--:|
| Verdict | 0 | 6.42 | 171 | 353 |
| Task and verdict | 17 | 22.27 | 52 | 62 |
| Add exact score | 38 | 38 | 28 | 28 |
| Also add run | 39 | 39 | 28 | 28 |

The last column requires at least 28 for every compatible assignment and every list used. A deterministic list suffices whenever this is possible. With detailed score reports, 34 A positives are certain to be failures. With run information the count is 61. A single [39-entry score rule](robot/plans/score_39.csv) includes exactly 38 failures for every compatible assignment. Its residual share is $26/351=7.41\%$. This requires the **outcome summaries for the batch being audited**. Using those summaries in an apparent prospective evaluation would leak outcomes.

### Does finer reporting always matter for the same decision?

For $b$ equal-width bands use $\min(b-1,\lfloor bp\rfloor)$ for a score $p$. Retain task and verdict separately. A singleton is a category with exactly one recorded attempt, counted across the two reports. The column marked certain counts individual A-positive failures determined by the reports and linked forecasts. It equals the largest budget for which every inspection can be guaranteed to catch a failure. An expectation of one per inspected attempt forces each selected attempt to be a failure under every completion.

| Bands | Singletons | Both-positive failures | Certain | Best mean at 39 | Reviews for mean 28 |
|--:|--:|:--|--:|--:|--:|
| 1 | 0 | 9 to 20 | 5 | 22.27 | 52 |
| 2 | 1 | 9 to 18 | 6 | 22.62 | 51 |
| 4 | 3 | 10 to 14 | 11 | 26.54 | 43 |
| 5 | 12 | 10 to 11 | 13 | 30.00 | 35 |
| 10 | 23 | 10 to 11 | 14 | 32.00 | 33 |
| 20 | 41 | 10 to 11 | 21 | 35.20 | 29 |
| 50 | 85 | 10 to 11 | 28 | 36.63 | 28 |
| 100 | 125 | 10 to 11 | 34 | 38.00 | 28 |
| Exact | 125 | 10 to 11 | 34 | 38.00 | 28 |

Five bands already give the primary interval of 10 to 11 failures. Going from five to exact scores changes the best mean from 30 to 38 with that interval unchanged. Refinements of a partition cannot lower the guarantee. Arbitrary pairs of band counts need not be nested. Detailed reporting can reveal individual outcomes through overlapping totals. The test labels are already public in this benchmark. Other applications would require a disclosure assessment before the reports were released.

### Why the number of random lists can matter

A short auditable menu might be implemented by drawing a uniform integer from 1 to $n$ and taking the corresponding list. Repeated lists are allowed. Use task-by-verdict counts here, before introducing scores. With arbitrary probabilities, the optimal guarantee at 39 inspections is $245/11$. Surprisingly the optimum with exactly $n$ equally likely tickets need not increase with $n$.

| Equal tickets | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Mean | 17 | 21 | 21.33 | 21 | 21.80 | 21.33 | 21.71 | 22.13 | 21.78 | 22 | 22.27 | 21.92 |

With task reports, **eleven tickets attain the unrestricted value**. Any multiple of eleven works. Twelve tickets do worse even though every list still has 39 entries. If arbitrary ticket probabilities are available, one can always keep the old rule. The decline concerns the equal-probability restriction alone.

The [mathematical note](ROSTERS.md) gives the proof, the limits with a third judge and the algorithm for other capacities. [Example lists](robot/plans/) index arbitrary anonymous positions within task and B verdict among A-positive attempts. Fix any such ordering independently of the outcomes. Within a row of the ticket file the position starts at one. There are separate files for 1, 2, 11 and 12 tickets.

## Interpretation and reproduction

The source for the arm tasks is [Selvaraj, Uttini and Kuosmanen, ArmnetBench v0.1](https://arxiv.org/abs/2607.24481). This is a single low-cost robot type, laboratory tasks, a selected success mix and a single human label per attempt. The sample excludes attempts labeled suboptimal. The benchmark warns that clip length can give the answer away, some images have camera faults, the judges saw images before privacy masks were added, and development and test share evaluation runs. The models could use cues correlated with duration. Our calculations never condition on duration. The selected success fraction differs between tasks, runs are clustered and human error is unmodeled. Do not extrapolate the rates to production equipment, fresh prompts or a later checkpoint.

[FailBench](https://arxiv.org/abs/2609.03611) examines how reliably vision-language models recognize task success and analyzes detector agreement. The present question is which *joint decisions* separate outcomes can certify and how many failures an inspector can catch under those constraints. Bounds with fixed margins have a long history in [statistical disclosure control](https://doi.org/10.3233/SJU-2001-18411). The [inspection game](ROSTERS.md) states what changes with a fixed number of equiprobable actions.

A useful next test would freeze a rule using past runs, reserve entirely new tasks or runs, have at least two reviewers adjudicate uncertain labels, and price inspection time, false rejection and undetected failure separately. Report results both with and without duration cues. Before a production trial the future batch's outcome counts would have to be estimated or replaced by uncertainty sets.

### Verification files

Run from the study folder. Only Python's standard library is needed for the recorded checks.

~~~bash
python -B robot/replay.py --quick
python -B robot/replay.py
~~~

The [quick verifier](robot/validate.py) checks 29 linear pieces of four inspection curves and four entire menus. Its lower-bound checks use feasible assignments and residual inequalities for each supporting list. Its upper-bound checks use fractional assignments with correct margins. The [full run](robot/replay.py) rebuilds the lists and bounds, checks direct enumeration, and reproduces the coarsening results. With SciPy installed use `python -B robot/crosscheck.py` for the expanded LP.

To rebuild the [grouped evidence](robot/pairs.csv), run `python -B robot/extract.py` to print the three pinned URLs. Save those files under their original base names in a single folder, then pass that folder to the same script with PyArrow installed. The [extractor](robot/extract.py) verifies file hashes and exact regeneration. It retains anonymous run codes, tasks, paired verdicts, rational scores, counts and failure counts. It omits images, explanations, durations, individual IDs and prompts. See [source notice](robot/NOTICE.txt) and [Apache license](robot/LICENSE.txt). The derived checks concern evaluation alone.
