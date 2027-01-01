# How often does sharing change the reserve?

**Study 12 · A paired calculation on two 2026 traces**

A server considering one extra token on any one of 32 requests needs a reserve of $R-N$ pages if $N$ is the peak at the stated lengths and $R$ the largest peak including the allowed overruns. This reserve is measured from a **separate baseline for each memory policy**. Under a fixed capacity, coalescing identical complete prompt pages can only help. Here $N$ also falls. The gap can grow or shrink.

Across 25,612 hypothetical launches formed by completion order, the decision to require a positive reserve changed **3,670 times** when shared prompt pages were charged once. The net change was only 108. The result is sensitive to how the groups are formed. None of the 135 groups with overlapping service intervals changed classification. An additional grouping based on overlap also yielded zero changes under the primary timing convention.

## Design and scope

The [analysis plan](SHARING_PLAN.md) was recorded in Git revision `9759426dc2de` before computing the comparison. The sources had already been used for other questions in this series. This is an internal plan. The extra grouping in Section 4 is exploratory.

### 1. Inputs

Use the two [Harvard Madsys block traces](https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/tree/ba89a343a048073dda72617bb6087910da6214d0), keeping their populations separate. Use positive input and output lengths and consecutive disjoint groups of 32 retained records in each file. Drop the last incomplete group.

| Quantity | FreeInference | Chutes |
|:---|---:|---:|
| Rows | 327,548 | 515,817 |
| Missing a length | 0 | 12,268 |
| Zero length | 11,454 | 2 |
| Too few blocks among remaining rows | 0 | 0 |
| Retained records | 316,094 | 503,547 |
| Unused final records | 30 | 27 |
| Complete groups | 9,877 | 15,735 |
| At least one common full page | 9,877 | 15,550 |
| All 32 session IDs nonzero and distinct | 3,338 | 3,674 |
| At least one common service time | 0 | 135 |

Every retained record had exactly $\lceil p/16\rceil$ block entries for $p$ prompt tokens. No retained input plus output plus one exceeded 262,144 tokens. A common service time means the latest recorded start did not exceed the earliest completion.

In the hypothetical launch each job produces one token per tick, with all jobs starting together. We set the nominal deadline equal to the reported output length. We charge all prompt pages and the newly generated token before release. In the shared calculation we count each full 16-token input page once while any job with that complete prefix is active. Partial input pages and all output pages remain private. An alternative convention keeps one fewer generated token resident at every tick, leaving deadlines unchanged. This alternative can have no private pages on the first tick and hence lies outside the positive private floor used in [Theorem 9](SHARED.md).

The sources contain requests from different applications. Matching page identifiers need not imply compatibility across deployed models, users, devices or cache namespaces. We posit compatibility wherever the complete prefix matches. The groups and lengths reuse data also analyzed in Study 11 and a related FreeInference source in the parent paper. They are neither randomized observations nor an independent replication.

### 2. Paired results

Each entry counts groups. “Private only” means the reserve was positive when each job paid in full and zero when pages were shared. “Shared only” means the reverse. “Both” and “neither” complete the four-way partition.

| Cohort | Both | Private only | Shared only | Neither |
|:---|---:|---:|---:|---:|
| FreeInference, all | 3,402 | 441 | 669 | 5,365 |
| With common service time | 0 | 0 | 0 | 0 |
| With distinct sessions | 455 | 20 | 96 | 2,767 |
| With a common page | 3,402 | 441 | 669 | 5,365 |
| Chutes, all | 9,806 | 1,340 | 1,220 | 3,369 |
| With common service time | 59 | 0 | 0 | 76 |
| With distinct sessions | 2,313 | 168 | 185 | 1,008 |
| With a common page | 9,659 | 1,340 | 1,220 | 3,331 |

On FreeInference the positive count grew from 3,843 to 4,071. On Chutes it fell from 11,146 to 11,026. Restricting Chutes to distinct sessions reverses that direction. Subsets overlap and need not represent the same workloads.

| Source and charge | Sum of $N$ | Sum of $R$ | Largest reserve |
|:---|---:|---:|---:|
| FreeInference private | 635,453,028 | 635,461,714 | 12 |
| FreeInference shared | 193,975,946 | 193,984,558 | 9 |
| Chutes private | 595,286,194 | 595,313,549 | 20 |
| Chutes shared | 287,226,338 | 287,252,837 | 20 |

The sums add up separate peaks for comparison. They have no interpretation as simultaneous device memory. Even in FreeInference, where more groups needed some reserve, the sum of reserves fell from 8,686 to 8,612 pages.

| Source | Reserve rose | Fell | Equal |
|:---|---:|---:|---:|
| FreeInference | 935 | 785 | 8,157 |
| Chutes | 2,364 | 2,656 | 10,715 |

In both sources and under either policy, **zero** groups required two or more omissions at their own original nominal peak. For groups with positive reserve the computation tested all possible single omissions. This demonstrates the gap between the [adverse aligned examples](SHARED.md) and these trace-derived groups.

### 3. One fewer resident token

| Cohort | Both | Private only | Shared only | Neither |
|:---|---:|---:|---:|---:|
| FreeInference, all | 3,438 | 403 | 668 | 5,368 |
| With common service time | 0 | 0 | 0 | 0 |
| With distinct sessions | 462 | 18 | 92 | 2,766 |
| With a common page | 3,438 | 403 | 668 | 5,368 |
| Chutes, all | 9,761 | 1,358 | 1,247 | 3,369 |
| With common service time | 65 | 0 | 0 | 70 |
| With distinct sessions | 2,297 | 168 | 193 | 1,016 |
| With a common page | 9,621 | 1,358 | 1,247 | 3,324 |

This timing convention gives 3,676 switches. Again no group needed two omissions. The [full aggregates](evidence/sharing/shared.json) include the peak sums and directions of every comparison.

### 4. Requiring simultaneous service

The small number of overlapping groups motivated an additional analysis. We sorted all eligible service intervals by start time, breaking ties by file order. At each arrival we discarded intervals ending at or before the new start. Whenever the waiting set reached 32 we emitted the entire set and cleared it. This uses only times and file positions for selection. It ensures strictly positive common duration, with no repeated rows within the new analysis. It has no optimality claim.

The procedure used 32 of 316,094 FreeInference records and 10,880 of 503,547 Chutes records. The resulting 1 and 340 groups all shared at least one full prompt page. The first group needed zero reserve under both policies. Of the 340 Chutes groups, 164 needed a positive reserve under both policies and 176 under neither. All 341 reserve **amounts** agreed. Thus few observed changes in this subset cannot be explained simply by the absence of shared prefixes. With one fewer resident token, a single Chutes group needed a positive reserve only under private charging. The remaining 340 groups had equal amounts across policies. No group needed two omissions.

The same records can occur in Sections 2 and 4. The new set is small, highly selected and dominated by one source. Overlapping times do not imply placement on the same worker, simultaneous starts or compatible cache pages. Neither grouping estimates a failure rate. The practical question is which arrivals would actually be co-scheduled. It requires server assignments, cache namespaces and length forecasts that were available to the scheduler when choosing the launch.

### 5. Exact calculations and regeneration

The [first implementation](scripts/sharing.py) sorts paths lexicographically. Within a group it stores adjacent common-prefix lengths in pages. For two nonadjacent paths the common length is the minimum across the intervening gaps. For each live path, subtract its overlap with its preceding live neighbor to count total distinct pages. Deleting it removes only pages beyond its larger overlap with either live neighbor, together with all its private pages.

It suffices to evaluate nominal deadlines and the one new tick of each possible extended job. Nominal loads never rise on deletion. At any overfull scenario, mark each omission saving at least that excess. Omitting the extended job is covered by this rule, since the remainder is nominal. Intersect the masks across all such scenarios to recover every feasible single omission at once.

A [second implementation](scripts/shared_witness.py) reconstructs a compressed prefix tree and uses the sets of active users of its edges. Both calculations agree on the complete sequences of nominal peaks, worst peaks and feasible deletion masks in both groupings and timing conventions. On 2,244 small cases we also enumerated ticks and deletions directly. [Nine cases](evidence/sharing/unrolled.json) required at least two omissions with shared pages and the alternative convention. The check can detect that event.

See the [source credit and processing notes](SOURCES.md), [offline evidence](evidence/sharing/) and [regeneration instructions](README.md). Geometry and group statistics are adapted from work by Yiyu Liu, Minlan Yu and Juncheng Yang and retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
