# Study 13 · When does the pass counter predict time saved?

**Dated analysis plan · 1 January 2027.** We have read the public dataset card with its aggregate results, the file listing, and the timing and reporting scripts. We have not read the per-prompt result files. We will publish this plan before retrieving those files. This is a secondary analysis with a public time stamp. No independent registration or blind service is involved.

## Source and limits

Use the December 2026 [RWKV-Agent-Lab speed evaluation](https://huggingface.co/datasets/RWKV-Agent-Lab/rwkv7-g1n-mtp-speed-eval/tree/76411237b0b98c0d14de69ae0cd186d2d0353477). Read the eight JSONL files under results/speed160 for the four settings, two shards each. The [dataset card](https://huggingface.co/datasets/RWKV-Agent-Lab/rwkv7-g1n-mtp-speed-eval/blob/76411237b0b98c0d14de69ae0cd186d2d0353477/README.md) gives a single-stream RTX 4090 test with greedy output and W8A16 weights. It reports a faster pooled adaptive result on both coding-agent prompts and Chinese chat. The archive is described as a second run. The [measurement script](https://huggingface.co/datasets/RWKV-Agent-Lab/rwkv7-g1n-mtp-speed-eval/blob/76411237b0b98c0d14de69ae0cd186d2d0353477/scripts/bench.py) explains the repetition-loop cutoff and replacement runs.

The system and method differ from the main study. We will not infer a time saving for a Qwen or Dory tree, nor attribute effects to a single engine change. The adaptive setting changes maximum lookahead, enables early stops and permits copying. There is one saved measurement per prompt and arm. We cannot separate temporal noise, run order, output effects and other machine conditions with a controlled repeat.

## Primary comparison

Compare the adaptive arm with the same authors' static arm named "ours", using the IDs in common. A primary pair must have exactly the same recorded output text, the same positive decoded token count, positive recorded decode times and positive forward-pass counts. Compare strings directly after JSON decoding, with no normalization. Count each retained ID once, pooling both prompt groups. Give the full exclusion counts and call out duplicates or inconsistent identifiers.

Among these pairs where adaptive uses **strictly fewer** target forward passes, how many have **strictly longer** recorded decode time? Report the numerator and denominator, even if zero, with separate counts for equal time and shorter time. Use decimal comparisons at stored precision. If there are no eligible pairs, report that fact. This is a descriptive sign comparison. The main paper counts matched tokens in a static tree, whereas these records give target forward passes over a whole response.

## Other calculations

- Report both prompt groups, all pass/time sign combinations, wall time in place of decode time, and results excluding a recorded loop cutoff in either arm. Repeat counting a slower time only above 1%, 5% and 10% relative overruns.
- Compare all four settings, using the same paired criteria for each contrast. Compare pooled throughput with the authors' summaries on all common prompts and on the subset where every arm has the same text and token count. Report the number of different texts. On all common prompts also compare tokens per pass with decoded tokens per second without the equal-output restriction.
- Where a pass saving accompanies a time loss, measure the implied change in mean cost per pass using time divided by passes. This is an accounting identity and cannot identify the physical cause.
- Release hashes, reduced numeric observations and reconstruction code, without prompts or answers. Label later analyses separately. Preserve all null or reversed results.
