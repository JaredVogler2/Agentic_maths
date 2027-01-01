# A December checkpoint changes the tree comparison

## Why use a second family?

Can a static verification tree be carried over to a new model? We repeated the [Qwen3.5 experiment](paper.md) with [NVIDIA Nemotron Labs Dory 2.0 4B](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16/tree/ce8aed8438f7c3a6987c39e6fe1f75744dbc2d36), released on 22 December 2026. The primary transfer from Qwen3.5-2B lost **1.544 matched tokens per prompt** against a local fit. Yet a simple rule with no calibration came within **0.001** of the local mean. The two comparisons answer different questions.

The [analysis plan](CROSS_FAMILY_PLAN.md) was written after the two Qwen results and the first Dory diagnostics, during rank extraction and before analysis of the full panel. It appears in the initial public portfolio. Both the greedy-chain control and the detailed attribution of the loss below are follow-ups after inspecting the comparison. No response was graded. These experiments cannot rank model quality or tell us the fastest way to serve either checkpoint.

## 1. The same 512 user messages

Each of four short templates has 128 inputs. Within a template use one half to choose a tree and the other to test it, and then swap the halves. At each budget of 4, 6, 8, 10 and 12 nonroot nodes, fit the nominal worst-case objective in the working paper. The selected trees maximize the center-product score among the worst-case winners and then use fixed enumeration order. They can keep a second-ranked child without keeping the first. This is an important modeling choice.

For transfer, fit on one Qwen half. For local calibration, fit on the corresponding Dory half. Score **both** on the opposite Dory half. A draft receives one point for each consecutive verified match on the target path, at most six. Both decisions share a greedy anchor. Neither its token nor any subsequent bonus token counts. Average the differences equally over four templates, two training halves and five budgets. A positive difference favors transfer. Repeated measurements on the same prompt are dependent.

At each checkpoint we use the same user text, parsed from the two generators and compared before the analysis. Tokenizers, chat wrappers, target continuations and drafting mechanisms can all differ. For Dory, the target runs four loops and the draft runs one. The same frozen weights supply both. The Qwen draft instead uses a multi-token head. All scores in a single comparison use the destination tokenizer. There is no assumption of token-by-token alignment between checkpoints.

## 2. The primary result and its concentration

| Input | Transferred | Local | Difference | Wins / ties / losses |
|:--|--:|--:|--:|--:|
| Job times | 5.15625 | 5.53906 | $-0.38281$ | 3 / 4 / 3 |
| Shift totals | 0 | 5.39375 | $-5.39375$ | 0 / 0 / 10 |
| JSON order | 5.20000 | 5.60000 | $-0.40000$ | 0 / 6 / 4 |
| Dispatch alert | 1 | 1 | 0 | 0 / 10 / 0 |
| Equal weights | 2.83906 | 4.38320 | $-1.54414$ | 3 / 20 / 17 |

At least one of the six labels changed on 484 of 512 aligned prompts. Across all positions 1,262 of 3,072 changed. A label is first, second or outside. No sampled Dory trajectory hit either designated end marker in the anchor or the next six positions. No rows were omitted or missing.

On the shift-total task the first label after the Qwen anchor was second on 31 inputs and outside on 97. It was never first. Every selected Qwen tree on this task opened with the second child alone. For Dory, **all 128** first labels were first. The transferred trees therefore earned zero matches. The shift task accounts for 3,452 of the 3,953 missing matches across repeated prompt-budget combinations. Omitting that task gives a mean difference of $-501/1920$, about $-0.261$. This omission is a diagnostic chosen after observing the data.

Forcing earlier-ranked siblings would rule out this particular failure mechanism. This is why a comparison to a simple feasible control is essential.

### A control that requires no fitting

Take the single path of first-ranked children through depth $\min(B,6)$ for budget $B$. It leaves the remaining capacity unused. On Dory this gives $11219/2560$ matched tokens, while the selected local robust rule gives $11221/2560$. The chain ties 39 settings and loses one. It cannot exploit branches, but the first Dory choice matches its four-loop target on 511 of the 512 first positions.

On Qwen3.5-2B the same chain loses $333/640$ tokens on average to the local rule. On 0.8B it loses $2719/2560$. A static design evaluation should therefore report both the old fitted policy and a simple policy that needs no calibration. The [control calculation](scripts/chain_control.py) scores the raw ranks directly and records the [breakdown by task](evidence/chain.txt).

## 3. Sensitivity to the choice among optima

Could a different training optimum account for the loss? We allowed the *most favorable* source optimum and the *least favorable* local optimum to be chosen after observing the test panel, separately for every comparison. We also computed the opposite endpoints. The [compression result and exhaustive search](TIES.md) include trees outside the ordering used in the main solver. The table uses the nominal objective, exact budgets and all primary optima. The same mean endpoints hold with unused budget allowed.

| Direction | Minimum gap | Selected gap | Maximum gap |
|:--|--:|--:|--:|
| 2B to Dory | $-4219/2560$ | $-3953/2560$ | $-317/512$ |
| 0.8B to Dory | $-497/256$ | $-31/16$ | $-101/80$ |
| Dory to 2B | $-1843/2560$ | $-187/512$ | $-59/2560$ |
| Dory to 0.8B | $-1351/1280$ | $-269/256$ | $-51/128$ |

Only the first row is primary. Even the most favorable mean difference there is negative. Eleven of the 40 settings have a negative gap for every pair of primary winners. Requiring both training objectives narrows the range of mean differences in that first row to $[-3963/2560,-3951/2560]$. In the other direction, the most favorable mean gap from Dory to 2B is close to zero.

Only 4 of 32 cross-family comparisons of training and evaluation histograms met the original variation allowance of $1/16$ at every position. Changing checkpoints can invalidate an uncertainty radius calibrated on the earlier deployment. See [all training ties](evidence/all_ties.txt), [individual comparisons](evidence/cross.csv) and [all four decision rules](evidence/cross.txt).

## 4. Re-estimating the product rule

For this secondary comparison, replace both primary fits by the rule maximizing the expected number of matches under independent positions. Consider all subsets of $m$ local training prompts with $m$ equal to 1, 2 or 4. Grouping identical strings avoids enumerating redundant fits. There are eight training halves per model, representing 5,099,648 subsets at these three sizes. Every individual prompt and pair was separately checked. The evaluation half was fixed for every fit within a setting.

With 2B as source and Dory as destination, mean matches are $3699/1280$ for the transferred policy and $1403/320$ for the full local fit. Divide the improvement over transfer by the improvement of the full fit over transfer. This ratio is computed **after** averaging the matches. A subset loses when its test score is below the corresponding transferred score.

| Local sample | Mean matches | Gain recovered | Chance of losing |
|:--|--:|--:|--:|
| 1 | 4.33281 | 96.55% | 7.89% |
| 2 | 4.36790 | 98.90% | 7.81% |
| 4 | 4.38388 | 99.97% | 7.50% |

The high average recovery can be misleading if only one of the templates matters. For example, a single prompt loses on 7 of 40 cell means. The chance column instead gives equal weight to each setting, and then to each possible subset in it. The [complete subset report](evidence/cross_refresh.txt) and [setting-level results](evidence/cross_refresh.csv) also include the empirical joint rule, both Qwen systems and both directions.

## 5. Implementation and independent calculations

The [primary extraction](scripts/dory.py) reads the pinned BF16 tensors. Each weight is converted to float32 for CPU evaluation. It applies the 14 initial layers once, then the shared 24-layer block with loop and budget embeddings, followed by the last 14 layers. Attention and gated delta product state are indexed separately by layer and loop. There is no state reuse between prompts. Each step feeds the four-loop greedy token back to both branches even if the one-loop proposal differs. This gives the target-path ranks that the first-exit calculation requires. It need not match a runtime that stops logging at the first disagreement.

We use the thinking-disabled chat wrapper, without an extra beginning token. A logit tie favors the smaller vocabulary index. Marker IDs 2 and 11 end an active path. Positions after the marker are coded outside. The smallest observed gap between the best and second target logits was about 0.00735. The smallest draft gap from a scored target logit to any competitor was about 0.00551. Neither margin is an error bound for implementations using another precision.

A second implementation in [NumPy](scripts/dory_retest.py) used independently specified input tokens, a separate tensor reader and full-prefix calculations for example zero of each task. All four lengths, stop positions and 24 scored ranks agree with the primary CSV. The [second record](evidence/dory/dory_retest.json) also gives the anchor ranks and numerical diagnostics.

As a further check after the main result, we took cases 0 and 64 of every task. We used the published BF16 GGUF with a [C++ implementation](scripts/native_check.cpp) built against the development version of llama.cpp listed in the [source record](SOURCES.md). The native tokenizer reproduced all eight inputs. On the original forced trajectory the highest four-loop logit agreed at all 56 choices and every one of the 48 post-anchor draft ranks agreed. See the [raw comparison](evidence/dory/native.csv) and the [driver](scripts/native_check.py). This controls implementation risk on a small nonrandom selection. Both implementations read weights from the same model publisher.

The offline replay checks the stored [ranks](evidence/dory/dory_ranks.csv), [training decisions](evidence/dory/designs.csv), [paired summary](evidence/cross.txt) and [ties](evidence/all_ties.csv). It verifies the small comparison records without loading a checkpoint. Regenerating model outputs is a separate, much larger test described in the [study guide](README.md).

## 6. What remains to be established

The tasks are highly templated, the horizons short, and the selected controls make use of what we saw. The loss is concentrated on one template, and calibrating an elaborate tree gave almost no improvement over a simple chain on this Dory panel. A production decision would require the costs of building and evaluating the draft, a real verification implementation, longer histories, prespecified alternatives, and a check on a separate workload. Neither the nominal score nor the computed worst case is a throughput estimate.
