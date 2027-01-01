# When whole prompt pages are shared

**Study 12 · Trace analysis plan · 1 January 2027**

This plan precedes the comparison of shared and private page charges below. It extends the completed one-token analysis, which assumed no sharing. The question is whether coalescing common pages changes the **reserve relative to each system's own nominal peak**. Both systems may use less absolute memory than a fixed machine budget.

The source is the [Harvard Madsys 2026 prefix-cache release](https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/tree/ba89a343a048073dda72617bb6087910da6214d0) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The source has already been studied for serial order and reuse in Study 11. We know the block geometry, and a format check on the first thousand rows of both files identified missing output lengths in Chutes. A related FreeInference trace has already supplied lengths to Study 12. Theoretical work has suggested a worst case with aligned boundaries and a large group sharing a long prompt. This is an internal prospective plan for a *specific additional comparison*, without independent registration.

## Cohorts and assumptions

- Use the pinned FreeInference and Chutes files separately, in supplied completion order. Keep records with strictly positive input and output lengths. Require at least as many blocks as full 16-token input pages. Count missing, zero or incompatible entries and report the incomplete final group. Use disjoint consecutive groups of 32 retained requests within each file.
- Model a simultaneous launch. The nominal output length is the reported output length. Allow any one job one extra token. The primary convention charges the last generated token before releasing the request. Count the number of requests whose hypothetical extra token would exceed 262,144 total tokens. Do not remove them from the primary calculation, which models page capacity alone.
- In the shared case, count a complete 16-token prompt page once whenever at least one request with that prefix is active. Release it at the last such completion. Only full input pages can be shared. Partial prompt pages and generated tokens use private storage. In the private case count every page on each request separately. The only change is coalescing the complete common input pages. Ignore any future-access fields.

## Primary comparison

For each cohort compute nominal peak pages and robust peak pages under each convention. Let the required reserve be robust peak minus nominal peak. Compare the **number of groups whose reserve is strictly positive**. Give the paired counts, including groups where only one of the two reserves is positive, separately by source. Among all groups count how many need more than one omission to become robust at their own convention's nominal capacity. Exhaust all possible single omissions when required. Keep the paired zero counts even if nothing changes.

## Secondary checks

Report the following, separating model calculations from the mathematical worst case.

1. The number of cohorts with some shared prompt pages, total nominal and robust peaks, the maximum positive reserve, and the three-way sign of the change in reserve. Repeat the paired zero-reserve comparison for (i) groups whose first-to-last service intervals have a common time, (ii) groups with 32 different nonzero session IDs, and (iii) groups with actual common full pages. Define a common time by maximum recorded start at most minimum recorded completion.
2. Repeat the main paired comparison with only one token fewer resident per live request at each tick. Keep the same deadlines and the same number of complete input pages. If no private page is needed at a tick, use zero.
3. Verify the time and overrun calculations by a separate method. On small synthetic instances compare all event tests with explicit unrolling. Archive only the geometry, token lengths and flags needed to check the calculation, or aggregated counts with a regeneration script. Exclude trace identifiers and opaque page IDs.

The groups do not represent actual GPU launches. The two sources can differ in their mixes of models, lengths and applications. Block matches are a device for a hypothetical pooling calculation. Source compatibility, deployment configuration, routing, speed, model quality, realized pauses and generation-length forecast errors are outside this study. No significance test for independent cohorts is planned.
