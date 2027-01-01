# Does a small refit travel to less repetitive operations problems?

**Study 13 · Second extension plan · 1 January 2027**

We have already seen matched Qwen3.5 results on four synthetic templates. Extraction on Dory 2.0 for those templates is in progress. We have examined the input text, tokenization and lengths for this new workload, with **no rank extraction, generation or tree decisions on it** at the time of writing. We will put this plan and its sample identifiers on GitHub before running any of these new inputs. This is a public protocol by the research team. There is no external registration or blind evaluation service.

## Workload

Use the November 2026 [OptiBench-Separate release](https://huggingface.co/datasets/CullenZhao/OptiBench-Separate/tree/f059088a71a2d42db1948a49b5e6cf4e4e03cbf3) described in the dataset card for [Zhao et al., MiniOpt](https://arxiv.org/abs/2606.25832), derived from [OptiBench](https://arxiv.org/abs/2407.09887). The card gives the MIT license. We select text from the problem statements only. There is no use of solution labels, original parameters or solver code. This test concerns decoding and does not measure optimization skill.

In Python 3.12 shuffle the list of problem IDs 0 through 604 in ascending order with a fresh instance of random.Random(20270101). Take the first 128 in order. We retrieved a larger candidate set to check lengths. No swap or ranking based on content is intended. See the [frozen sample](evidence/excerpts.csv). Its SHA-256 is

    27c0447a7dd5e24d722d228337121680f7b9a507d6b362e7d990fdfef7862e85

Read the corresponding question.txt in UTF-8 and strip leading and trailing whitespace. Extract exactly the first 40 Dory tokens, encoding without added special tokens and decoding without dropping special tokens. Check each is an exact text prefix. Use **identical excerpt text** with both tokenizers. The table records lengths in Unicode code points, source-file and excerpt digests and the Qwen token count. There are two contexts for each excerpt.

1. **Variable.** In each checkpoint's thinking-disabled chat wrapper used for the earlier probe, make the user message the sentence “Suggest one decision variable for this optimization problem excerpt.” followed by two newlines and the excerpt.
2. **Continue.** Supply the raw excerpt alone with no chat formatting or extra beginning token. This probes continuation in a different context. It does not represent the recommended chat use of either model.

## Systems

Keep the [cross-family plan](CROSS_FAMILY_PLAN.md) checkpoints and ranks. Q is Qwen3.5-2B with its multi-token head. D1 is a one-loop Dory draft and D2 a two-loop Dory draft, each type with its own budget conditioning and state. Use the same four-loop Dory 2.0 4B greedy target for both. The two Dory comparisons therefore hold target path and tokenizer fixed. Cross-family comparisons change the target model, tokenizer, proposal method and wrapper together. Use deterministic float32 CPU calculations on the published weights and retain no text generations in the public package.

Score six target-path positions after a greedy anchor. Use one-based ranks with ascending token ID to break ties, pooling all ranks after two as outside. Subsequent positions after a stop are outside. Preserve all six raw ranks and the first stop index for checks. Report failed and missing cases. Do not replace or drop hard prompts. Check examples from each context by a second computation, including the two-loop condition.

## Primary calculation

The primary direction is **Q to D1 on Variable** with the nominal robust tree, as in the earlier cross-family plan. Split examples 0–63 and 64–127. Train on the first half, test on the second, then reverse. For budgets 4, 6, 8, 10 and 12, fit the transferred tree on Q and the local one on D1 using the corresponding training half. Score **both on the same D1 test half**. Keep the existing center-product then enumeration tie convention from [the design code](scripts/design.py).

Report the arithmetic mean of transferred minus local mean matches across these ten settings and the numbers of wins, ties and losses for transfer. The unit is matched tokens per prompt. Count no bonus token. A negative difference favors a local refit. Report a null or reversed sign with the same prominence as a loss. Repeated evaluations on shared examples are dependent. We will not use a significance test treating the ten settings as independent observations.

## Secondary calculations

- Repeat in both contexts for all six directed system pairs. Report nominal, row-wise total variation radius 1/16, center-product and empirical-joint decisions. Compare the number of changed strings and what survives even if primary training ties for the two robust objectives are resolved in hindsight.
- For the product rule on each destination, refit on **every** one-, two- and four-element calibration subset and average the test value uniformly at each size. Compare the means and the frequency of losing against the transferred full fit. Average settings equally. Express recovery as the difference from the transferred mean divided by the difference of the full local mean from the transferred mean, only if that denominator is positive. Do not clip or pool the two contexts.
- Compare switching context alone within each system, using the same half assignment. Evaluate on the destination context. Preserve all point results even if a pooled result changes sign.
- Report the two Dory settings on the same prompts, without treating the number of loops as a time measurement. Altering the draft can change its rank sequence even when the target is unchanged. There is no claim about serving speed, generation quality or a universal calibration budget.

Any additional analysis or departure from this plan will be identified in the results. The three systems and the two prompt contexts are deliberate choices. Sampling from the 605-problem corpus gives no independent sample of model families, task formats or customers.
