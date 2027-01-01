# A cross-family check on the December 2026 Dory release

**Study 13 · Analysis plan · 1 January 2027**

This is a dated extension to the two Qwen3.5 experiments, written after those results and after extraction of the new panel began. The main Dory panel had not yet been analyzed. A smoke prompt and first-token checks on the first prompt of each template had been inspected. An internal plan is weaker evidence than a prospective external registration. In particular the workload was developed for the earlier study.

## Primary comparison

Can a tree selected on Qwen3.5-2B be carried across to [NVIDIA Nemotron Labs Dory 2.0 4B](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16/tree/ce8aed8438f7c3a6987c39e6fe1f75744dbc2d36), released on 22 December 2026? The unit of study is a fixed verification tree. We use a one-loop Dory draft and a four-loop Dory greedy target on CPU, with a separate cache per recurrent layer and loop. Tokenization, architecture, prompting wrapper and drafting scheme change together. The two distributions are linked only by identical user tasks and example numbers.

1. Retain the four synthetic operations templates, example IDs 0 through 127, the two training directions using disjoint halves of 64 examples, budgets 4, 6, 8, 10 and 12, six positions after a greedy anchor, and the rank alphabet first, second and other from the [current protocol](paper.md). Evaluate all four tasks even when many answers appear repetitive. Do not inspect answer quality to choose rows.
2. Fit the nominal robust tree on a Qwen3.5-2B half. Fit another with the same solver on the corresponding Dory half. Use the existing order and selection conventions. Evaluate both on the opposite half of Dory. Reverse training and testing. No Dory testing prompt enters either fitted decision for that split.
3. Give the arithmetic mean of **transferred minus locally fitted** empirical matched-token counts, equally weighting the 40 template, direction and budget comparisons. A negative number favors refitting. Report all three counts of wins, ties and losses and preserve the detailed rows. The cells share observations. No test of independent trials is intended. A zero or reversed effect is a reportable result.

## Secondary checks

- Repeat from 0.8B to Dory and in both reverse directions. Include the product, empirical joint and total variation robust decisions. Compare the nominal worst-completion values under the destination test histograms and the number of aligned prompts with changed six-symbol strings. The worst completion refers to a hypothetical dependence structure.
- On Dory compare product-rule decisions fitted to every one-, two- and four-prompt subset of each calibration half with the transferred decisions and the full fit. Report the mean held-out matches. Compute the fraction of the full-refit gain only if that gain is positive. Do not clip this fraction. Include how often a local fit loses against transfer. Investigate whether favorable selection among tied optima changes the primary interpretation.
- Record rank labels on the target prefix beyond a hypothetical mismatch. Ties in token scores use ascending token ID. The positions after a stop token are classified as outside. Preserve the first stop position and all six ranks, without distributing model tensors, text generations or token sequences.
- Check the pinned weights and the prompt texts. Compare a second implementation on example zero of each task. Flag differences, including ties close enough for numerical effects to change a class. Keep a record of any changes to the protocol, failed runs and missing positions.

There is no claim about realized speed, hardware costs, answer correctness or a population of recent models. Dory and Qwen use different tokenizers. The comparison always scores both decisions on a **single destination**. A different tokenizer can change the meaning of one matched token. The systems implication to examine is whether to re-estimate the decision when changing a checkpoint.
