# A matched-seed check on mobile agents

**Study 17 · External data plan · 1 January 2027**

We will test the third-attempt calculation on a separate release outside the original benchmark family. The target is the [Mobile Harness Leaderboard results](https://huggingface.co/datasets/CKL/mobile-harness-leaderboard-results/tree/f8496aacba68954c86bceaf02efe22dac34a933c) by Christian Kasim Loan, publicly released on 28 December 2026. We have seen its [data card](https://huggingface.co/datasets/CKL/mobile-harness-leaderboard-results/blob/f8496aacba68954c86bceaf02efe22dac34a933c/README.md), including aggregate solved counts, protocols and caveats. We have not retrieved either run-level CSV. This is a dated project protocol without independent registration. The choice of benchmark and primary systems uses public information.

## Primary comparison

Use the pinned `data/androidworld.csv`. Four phone harnesses ran the same DeepSeek-V4.1-Flash-1017 model with thinking off. Among the three harnesses reported as scored on all 348 runs, use the two highest solved totals as the first pair, **Mobilerun and M3A**, with **Ghost 2.0** as backup. The order of the first two does not affect eligibility. A backup costs one quarter of a successful resolution whenever it is called. This is the price in the voice audit. Repeat at the half-value price used in the earlier text analysis.

Check the advertised 116 templates and seeds 186, 483, 567. Use the task identifier and seed as the matching key. Check agreement of the task description within a key and whether descriptions vary across seeds, recording only counts. Use the released scored outcomes without regrading. If identifiers, denominators or scoring differ from the card, document the discrepancy before interpreting the comparison.

For each design give equal weight to templates. Eligibility means both primary attempts failed. Compute the probability of eligibility, the probability of eligibility and rescue, and their ratio, the conditional recovery rate. At each price record the net value per request, equal to rescue probability minus price times eligibility probability. A positive value favors buying the backup, a negative value favors stopping and zero is break-even. Leave a zero-denominator conditional rate undefined.

1. For the matched design use the same uniform seed for all three harnesses.
2. For the product design draw an independent uniform seed for each harness on that template.

The primary question is whether the decisions differ at the quarter price. Report the direction and size of the differences regardless of sign. Also compute the sharp range of conditional recovery when all three pairwise seed tables have their product values but the common three-way matching rule is unspecified. This is the pairwise restriction from the original study. Matching identical seed labels is a separate design outside that restriction.

## Other comparisons

- Rotate the backup among the three complete harnesses. Include the fourth harness, mobile-use, by reporting results over every binary completion of the two unscored AndroidWorld outcomes. Report all triples and backup choices, without selecting a new primary comparison.
- Use the same primary pair, backup and prices in `data/mobileworld.csv`, which has one reported run per harness on each of 80 tasks. There is no independent-seed comparison there. Retain all tasks and report the sharp range from completing Mobilerun's two unscored outcomes in every way. Also give a complete-key sensitivity check. Keep the datasets separate.
- Check the arithmetic independently. Retain only the fields needed to reproduce the comparison. Record revisions, file digests and any deviations. Additional analyses will be labeled exploratory.

The seeds can change the task instance. Product sampling can therefore combine attempts on different requests. The shared model, system-specific training and retries, hardware and serving differences, a reported scrolling failure and changes of server can all matter. The two mobile benchmarks differ in their tasks and protocols. This comparison is conditional on the recorded panel. It cannot identify the benefit of live retries, establish independence, or attribute effects to a model in isolation.
