# A tool-call limit tied on held-out robot simulations

**Primary result.** A common four-call limit selected on half of a November 2026 VLA-Arena simulation panel gave a fine-tuned Qwen system seven credited successes against one for GPT-6 Astra. On the other 850 matched slots it gave **three against three**. Without this limit GPT-6 Astra led 599 to 487 in that half. The planned test found no strict reversal.

A secondary rule counting simulator steps did reverse the comparison in both directions of the split. An exploratory audit asked how many GPT-6 Astra successes could keep their credit in a reversal on the entire panel. A fixed call limit can retain only four of 1,201. Even with an arbitrary fractional scoring rule that gives no more credit for consuming more calls and more simulator steps, the maximum is about 315 if the fine-tune must lead by at least one in expectation.

[Posted plan before episode extraction](https://github.com/JaredVogler2/Agentic_maths/blob/2a2ec7bf72349e174ab92cbe98009ac7883e1296/portfolio/ai/gates/MOTION_PLAN.md) · [Derived panel](motion/panel.csv) · [All planned results](motion/observed.json) · [Retention proofs](COVERAGE.md)

## The question and the evidence

The [main study](paper.md) considers many possible ways of awarding credit to successful agent attempts. This extension limits attention first to one integer burden shared by both systems. The question is whether a cutoff selected before scoring new starting states still changes the result. We already knew all three systems' pooled success counts from the authors' table before posting the [plan](MOTION_PLAN.md). No evaluation episode had been extracted for this analysis at that point.

We used the VLA-Arena evaluation split of the November 19 snapshot of [Agent as Policy](https://huggingface.co/datasets/Agent-as-Policy/agent-as-policy-sim/tree/0286d531c69037c3a23f25784cc010a58eb20375). There are 170 task configurations, each evaluated from initial states numbered 10 through 19. The three complete panels give 5,100 recorded episodes on 1,700 common slots. They add a new source to the earlier text and voice comparisons.

| Label | Package as described by the source | Starts in UTC | Successes |
|:--|:--|:--|--:|
| A | AGP_Qwen3.6 (SFT), thinking off | Nov 15 | 977 |
| B | gpt-6-astra, high reasoning effort | Nov 16–17 | 1,201 |
| C | Qwen3.8-Flash-Next, medium effort | Nov 16 | 573 |

Dates are in 2026, from the [recorded start times](motion/dates.json). These are systems with different settings and representations. The fine-tune uses successful collection episodes from GPT-6 Astra. The source reports normalized image coordinates for C and pixel coordinates for the other two. All three use task notes and the same named evaluation protocol. The test concerns recorded **simulation** outcomes. These data do not establish the ordering of current products or physical robot performance.

We excluded the partial 895-episode base-model panel as specified. We used all counted slots of the other arms, including failures. We checked that corresponding slots shared the episode key, configuration, suite, level and step limit. Every retained row has a nonnegative call count equal to the sum of its tool categories. Each step count equals the official action count and is at most the budget. Each successful row stops at its first recorded successful step. Reported wall times agree across two stored fields. There were no missing primary outcomes.

## What transferred?

The credit rule requires a recorded success **and** a resource count at or below the cap. The cap maximizes left minus right credit in training. We use the smallest maximizing nonnegative cap, including zero. We then apply it to the complementary starting states. The same configuration appears on both sides of this split. Different initial states can change task difficulty.

| Pair and resource | Fit states | Cap | Fit credit | Test credit | Test wins / ties / losses |
|:--|:--|--:|--:|--:|--:|
| **A vs B, calls** | **10–14** | **4** | **7 / 1** | **3 / 3** | **3 / 844 / 3** |
| A vs B, calls | 15–19 | 0 | 0 / 0 | 0 / 0 | 0 / 850 / 0 |
| C vs B, calls | 10–14 | 4 | 4 / 1 | 6 / 3 | 6 / 841 / 3 |
| C vs B, calls | 15–19 | 4 | 6 / 3 | 4 / 1 | 4 / 845 / 1 |
| C vs A, calls | 10–14 | 0 | 0 / 0 | 0 / 0 | 0 / 850 / 0 |
| C vs A, calls | 15–19 | 5 | 10 / 4 | 7 / 9 | 7 / 834 / 9 |
| A vs B, steps | 10–14 | 153 | 36 / 27 | 33 / 26 | 20 / 817 / 13 |
| A vs B, steps | 15–19 | 152 | 30 / 22 | 29 / 26 | 22 / 809 / 19 |
| A vs B, seconds | 10–14 | 75.783 | 419 / 22 | 290 / 4 | 286 / 564 / 0 |
| A vs B, seconds | 15–19 | 83.505 | 341 / 24 | 438 / 46 | 400 / 442 / 8 |

The unrestricted scores on states 10–14 were 490, 602 and 257 for A, B and C. On states 15–19 they were 487, 599 and 316. A zero cutoff implies no credit in these data. This is a consequence of optimizing a difference without a minimum service requirement. Ties include two failures and any other case with equal credit. The three primary test wins and three losses involve six distinct paired slots. The wall-time results confound deployment and machine conditions, so they cannot establish an intrinsic speed difference.

### Withholding a task configuration instead

The [pooled curves](motion/curves.csv) show that A led B and C led B only at integer call caps three and four. C led A only at three and five. An interval past the last displayed count adds no observations. Withholding each entire configuration in turn before choosing a cap produced the following results. The last column chooses a distinct cap after seeing the ten scored slots in each configuration.

| Pair | Best pooled cap | Pooled credit | Withheld credit | Hindsight credit |
|:--|--:|--:|--:|--:|
| A vs B | 4 | 10 / 4 | 10 / 4 | 423 / 243 |
| C vs B | 4 | 10 / 4 | 10 / 4 | 89 / 27 |
| C vs A | 5 | 17 / 13 | 13 / 13 | 110 / 19 |

For A against B, every one of the 170 withheld fits chose four. That includes fits using other configurations at all ten starting states. It can coexist with the primary tie. The two tests condition on different information. Hindsight credit is an upper benchmark for the **difference** under configuration-specific cutoffs. No claim is made about learning those differences before a new configuration arrives.

## What would the ranking cost in successful work?

This analysis was added **after** the planned result. Use all 1,700 paired slots and require that A finish at least one credit ahead of B. A shared rule gives equal credit to the same resource vector in either system. Greater resource use cannot increase credit. Maximize B's retained successes under that requirement. For fractional rules both comparisons are in expectation.

![GPT-6 Astra credit retained when AGP_Qwen3.6 leads by one expected credit](figures/retained.svg)

**Reading the chart.** A fixed rule is deterministic. A randomized rule uses a common private draw for both arms. “Both limits” requires passing both a call limit and a step limit. “Monotone on both” allows every downward-closed region in these two costs. Time stands alone and is specific to the original deployment. The chart records maxima from this panel, including the rule choice. These are upper bounds on what retrospective reweighting can accomplish with those inputs.

A concrete witness explains the jump from four to 34.04 on calls. A cap of four gives 10 versus 4. A cap of eleven gives 581 versus 689. Draw the former with probability $109/114$ and the latter with probability $5/114$. The mean lead is exactly one. The mean credit of B is $3881/114$, or about 2.83% of its unrestricted total. The line through these two score pairs supports the entire empirical curve. The [calculation](motion/retain.py) checks all other cutoffs.

With two resources, a fixed rectangular rule at 13 calls and 162 steps can retain 132 B successes. The best unrestricted common deterministic lower set retains 312. With arbitrary fractional monotone credit the maximum is $16066/51$, about 26.23%. Consequently any shared monotone rule on calls and steps retaining at least 316 B successes **cannot** put A ahead by a full expected credit here. Adding the recorded time coordinate would change the feasible set. We make no such inference in that setting.

[All policies and weights](motion/rules.json) · [Attainable score tables](motion/retained.csv) · [Exact bounds at every lottery size](COVERAGE.md) · [Computational proof](COVERAGE_COST.md)

## Retests and qualifications

The source documentation says interrupted attempts that were run again are omitted. The attempt field still reads two for nine A records, 32 B records and 25 C records. We retain all counted outcomes. As a later check, removing the 41 slots where A or B has a second-attempt record leaves 1,659 slots. The refitted primary cap remains four with a held-out 3–3 tie in 841 slots. The steps result remains 33–26 at 153. One C failure carries 50 reported errors on 38 tool calls. Its named tool categories sum to 38. We keep the row and do not use the error count as a resource or an error rate.

- Two source reads using different Parquet batch boundaries agreed on all 18 files, hashes and extracted scalar records. This checks extraction, without rerunning the simulator. The reported UTC starts cover November 15 through 17.
- A [second program](motion/review.py) checks the splits and 1,020 configuration fits directly, reconstructs the whole two-dimensional score table by a separate bit-vector calculation and checks every inequality for the supporting segments. The two programs agree on 10,373 entries across the three comparisons and five rule families.
- Run the following from the study folder to verify the numerical results offline. The second command, optional, reads about 835 MB from the original public snapshot, using PyArrow 23.0.1. It recomputes the panel and checks source hashes.

~~~text
python -B motion/review.py
python -B motion/source.py
~~~

The lead changes when the service unit changes. A call may bundle several actions, and disabled thinking, serving stack and clock conditions differ. There is no clean counterfactual about how a system would act under an announced cap. A next experiment could require a minimum fraction of unconstrained successful work and use matched hardware, fixed tool definitions and previously unseen configurations.

## Source credit

Mengzhao Jia, Yang Lin, Xixin Zhang, Zhihan Zhang and Meng Jiang, [Agent as Policy for Robotic Manipulation](https://arxiv.org/abs/2609.12541v4), Section 4.5 and Table 4, report the three complete VLA-Arena success rates. The [source card](https://huggingface.co/datasets/Agent-as-Policy/agent-as-policy-sim/blob/0286d531c69037c3a23f25784cc010a58eb20375/README.md) describes the counted episodes and evaluation protocol. We use its [pinned shards and hashes](motion/sources.json). The authors' annotations and tables are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The derived scalar panel uses numbered configuration and suite identifiers and integer milliseconds. The original model messages, task descriptions, simulator images and recordings are excluded. The choice of caps and subsequent optimization are our reanalysis. No endorsement is implied.
