# Fewer forward passes and faster decoding on the same output

**The planned test gave zero exceptions in 94 opportunities.** For 122 of 160 prompts in the RWKV-Agent-Lab speed evaluation, two engine settings returned the same text and decoded token count. On the 94 where the adaptive setting also used fewer target passes, it always had shorter recorded decode time. The converse failed. Of 15 pairs where the static setting used fewer passes, 11 took longer to decode. Only six of those differences are secure if each saved time can move by 2% in either direction.

Our [analysis plan](https://github.com/JaredVogler2/Agentic_maths/blob/2a2ec7bf72349e174ab92cbe98009ac7883e1296/portfolio/ai/trees/SPEED_PLAN.md) was posted after reading the aggregate report and scripts and before downloading the eight prompt-level result files. The individual timing-error check below was added later. This is an analysis of existing measurements on a different architecture. The [rank-tree paper](paper.md) counts matches in one verification round. These files count passes over a whole response. Neither observable is elapsed time.

## What was held fixed?

The [December 2026 archive](https://huggingface.co/datasets/RWKV-Agent-Lab/rwkv7-g1n-mtp-speed-eval/tree/76411237b0b98c0d14de69ae0cd186d2d0353477) describes a second single-stream run of RWKV-7 G1n 7.2B on an RTX 4090 with W8A16 weights. We use only speed160. The [run script](https://huggingface.co/datasets/RWKV-Agent-Lab/rwkv7-g1n-mtp-speed-eval/blob/76411237b0b98c0d14de69ae0cd186d2d0353477/scripts/run_all.sh) calls the same fine-tuned multi-token predictor in both settings. The static arm, labeled “ours” by the source, has lookahead three. The adaptive arm has maximum lookahead six, a confidence cutoff and context copying. This bundles changes. A comparison cannot assign a gain to one switch.

- The four settings share all 160 identifiers, without duplicates, inconsistent shard assignments or missing positive time and pass counts. The [extraction](speed/source.py) requires matching prompt group and source labels. We did not independently establish token-for-token equality of model inputs.
- We used exact decoded string comparisons after JSON parsing and required matching positive output counts. Of 120 coding-agent prompts, 108 qualified, as did 14 of 40 Chinese chats. The other 38 texts differed. The extra length test excluded no further pair. String equality does not imply a shared token path.
- We read the [benchmark counters](https://huggingface.co/datasets/RWKV-Agent-Lab/rwkv7-g1n-mtp-speed-eval/blob/76411237b0b98c0d14de69ae0cd186d2d0353477/scripts/bench.py) as recorded. The script uses engine decode time excluding prompt reading. Its wall timer surrounds the request. For a detected repetition loop the script replaces the measurement with a shorter run. Our primary analysis kept replacement runs.

## Results at stored precision

Each entry counts prompts. Time describes the adaptive arm relative to the static arm. The [complete tables](speed/comparisons.csv) include both directions for all pairs.

| Adaptive passes | Faster | Equal | Slower | Total |
|:--|--:|--:|--:|--:|
| Fewer | 94 | 0 | 0 | 94 |
| Same | 13 | 0 | 0 | 13 |
| More | 11 | 0 | 4 | 15 |

All 85 qualifying pass savings on agent prompts and nine on chat were faster. Removing four pairs with a reported loop cutoff in either arm leaves **90 of 90**. With wall time the original score drops to 93 of 94. In [row group 18](speed/panel.csv), both settings produced 66 tokens. Going from 21 to 19 passes reduced decode time from about 206.05 to 205.43 milliseconds. The wall measurement increased from 525 to 530 milliseconds, below a 1% overrun. There is one measurement in each arm, so this difference could be timing noise.

For the reverse comparison, the static arm lost more than 1%, 5% and 10% in decode time despite fewer passes in 11, six and zero of its 15 opportunities. Among those 11 losses, the median ratio of static to adaptive time per pass was 1.098, with range 1.046 to 1.175. These [ratios](speed/costs.csv) describe effective costs, including overhead. For positive times $T$ and pass counts $P$,

$$
\frac{T_s}{T_a}=\frac{P_s}{P_a}\frac{T_s/P_s}{T_a/P_a}.
$$

Thus a static pass saving fails to save time exactly when the cost ratio reaches or exceeds $P_a/P_s$. Copying, draft work and row count can change this ratio. The identity cannot establish a mechanism.

### All settings and the effect of conditioning

The [pooled rates](speed/throughput.csv) are total tokens divided by total recorded decode seconds. The common-output column requires equal text and equal token counts **across all four settings**. These 110 prompts contributed 16,396 tokens in each setting.

| Setting | All 160, tok/s | Common 110, tok/s | Passes on 110 |
|:--|--:|--:|--:|
| No predictor | 156.02 | 155.88 | 16,396 |
| Alic-Li | 241.55 | 225.88 | 7,575 |
| Static | 268.07 | 269.80 | 6,312 |
| Adaptive | 309.16 | 333.23 | 5,461 |

The common subset has shorter outputs on average than the full panel, where the adaptive setting alone produced 45,620 tokens. Conditioning on observed equality selects a different mix. With all 160 prompts, adaptive has more tokens per pass than static in 120 cases, matches in 13 and has fewer in 27. All 120 gains also have higher decoded tokens per second. For the corresponding rate using wall time, three of the 120 go the other way. Responses can differ in this comparison. It cannot measure equal-work acceleration.

The source reports the two groups separately. We reproduced all eight arm-by-group point summaries for the archived second run, including tokens per pass and the reported decode and wall speed ratios. The source also describes a different first run. We did not pool the two or reconstruct its first-run records.

## How much timing error could change a sign?

This is a **follow-up sensitivity calculation**. Permit each time $x$ to range independently from $(1-h)x$ to $(1+h)x$. An observed shorter time $x<y$ stays strictly shorter for every such change exactly when

$$
 h < \frac{y-x}{y+x}.
$$

The worst endpoints prove both directions. With separate bounds per observation, every ambiguous pair can tie simultaneously. No probability or measured precision is attached to $h$.

| Observed comparison | At 0% | At 1% | At 2% | At 5% |
|:--|--:|--:|--:|--:|
| Adaptive saves passes and decode time | 94 | 93 | 91 | 82 |
| Adaptive saves passes and wall time | 93 | 92 | 85 | 41 |
| Static saves passes but loses decode time | 11 | 10 | 6 | 0 |

The [calculation](speed/sensitivity.py) tests these counts by both the radius and the endpoints. A 5% bound on each reading allows a time ratio up to $1.05/0.95$ to become a tie. This explains why six observed overruns above 5% coexist with zero guaranteed reverse losses at this setting. See the [full sensitivity table](speed/sensitivity.csv).

## Reproduction and credit

Run from the study folder. Only the second command downloads anything. Both use Python's standard library.

~~~text
python -B speed/check.py
python -B speed/source.py
~~~

The first reconstructs the [derived tables](speed/summary.txt) from numeric records, checks all 216 directed sign tables by a second implementation using fractions, and compares the two timing-error calculations. The second verifies the [file hashes](speed/sources.json), re-creates the reduced panel and checks the archived point summaries.

Credit to RWKV-Agent-Lab for the [speed records and documentation](https://huggingface.co/datasets/RWKV-Agent-Lab/rwkv7-g1n-mtp-speed-eval/blob/76411237b0b98c0d14de69ae0cd186d2d0353477/README.md), released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We replaced prompt identifiers and responses with local row numbers and equality classes, preserved the recorded counters in integer units and added the comparisons. The card credits RWKV-Agent-Lab and its upstream coding sources and AllenAI's WildChat for prompts. We redistribute no prompts or responses. This evaluation used no training.

A direct test of the main paper would randomize repeated measurements of fixed and locally refitted trees on the same target, with engine, prompt lengths, batch size, stopping rule and hardware held fixed. Report exact outputs, matches, passes, decode time, wall time and uncertainty across repeats. These measurements support no timing claim for the Qwen or Dory experiments.
