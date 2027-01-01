# What aggregate release counts reveal on two serving traces

With request lengths and a sufficient nominal budget, **21,207 of 25,612** reconstructed batches admitted both a safe and an unsafe prefix tree. Revealing the number of static pages still in use at each nominal completion reduced that ambiguity to **187**. A conservative rule could reproduce the full-curve decision after requesting 82,444 of 652,741 available readings. This is 12.63% of the readings. It is a count of requested values, not a measurement of logging expense or data privacy.

## 1. Design

This analysis was developed **after** the [paired comparison](COHORTS.md). It reuses the 2026 Harvard Madsys FreeInference and Chutes block traces, the same two transformed datasets, 32-request groups, 16 tokens per page and the convention charging the final token. It was not in the original sharing protocol. There is one possible one-token overrun. All requests are modeled as launching simultaneously. This is an accounting exercise using logged lengths, not an observation of actual batch composition at a server.

For each batch compute the nominal peak from its recorded prefixes. Use that number as the common budget $C$ and compare these information settings.

1. The recipient knows the nominal durations, each prompt length and the budget. The recipient need only know that each compatible nominal peak is at most that budget.
2. The recipient additionally knows all distinct-deadline static union counts. These are the [release curve](AGGREGATE.md).
3. The recorded prefix relationships give an exact robust reserve to compare with the intervals.

The budget itself is supplied in all cases and may reflect the sharing pattern. The recipient does not use the additional equality that the nominal peak of a compatible tree must reach $C$. If this equality is supplied, the greatest feasible curve in (A4) still reaches $C$ whenever any consistent curve does. The upper endpoint is unchanged, but a lower endpoint and the minimum number of fixed readings may change. The calculation does not infer a budget from lengths alone. Every job fit by itself at its cap in the primary groups. All extrema below are over compatible unrestricted prefix trees, with the same lengths and the given budget. The extra reserve is the positive part of robust peak minus budget. An ambiguous decision means both zero and strictly positive reserves are possible.

## 2. Completion-order groups

| Quantity | FreeInference | Chutes | Both |
|:---|---:|---:|---:|
| Batches | 9,877 | 15,735 | 25,612 |
| Positive reserve on recorded tree | 4,071 | 11,026 | 15,097 |
| All nominal durations distinct | 307 | 5,571 | 5,878 |
| Ambiguous with budget and lengths | 6,573 | 14,634 | 21,207 |
| Ambiguous with full release curve | 158 | 29 | 187 |
| Full curve identifies exact reserve | 9,715 | 15,705 | 25,420 |
| Positive possible but absent on recorded tree | 96 | 14 | 110 |

The last row uses the full curve. Among 187 ambiguous decisions, 77 had positive reserve on the recorded tree and 110 did not. Always reserving in ambiguous cases therefore requested a positive reserve in 15,207 batches and missed none of the 15,097 positives. The largest excess of the full-curve upper bound over the recorded reserve was seven pages on FreeInference and four on Chutes. With lengths and the same budget alone these largest excesses were 20 and 15.

## 3. Choosing a subset of counts

There are two distinct questions. An auditor who already has the curve can choose a [shortest certificate](DISCLOSURE.md) of the actual yes or no decision if the curve settles it. A planner can instead [fix indices in advance](PRESELECT.md) from lengths, deadlines and the supplied budget, with a guarantee of recovering the full-curve **conservative** decision for every compatible tree. The counts below are not directly comparable as costs of interchangeable rules.

| Retrospective certificate size | Necessarily positive | Necessarily zero |
|---:|---:|---:|
| 0 | 1 | 4,404 |
| 1 | 15,015 | 4,101 |
| 2 | 4 | 1,644 |
| 3 | 0 | 235 |
| 4 | 0 | 18 |
| 5 | 0 | 3 |

At most one reading settled 23,521 batches including the cases settled by the budget and lengths alone. There were 25,425 decidable batches. Together their shortest certificates used 23,204 of 647,888 available readings. The 187 remaining batches are omitted from that total. The choice of indices cannot be used to signal anything beyond the revealed values.

For fixed selection before seeing the counts, Theorem 16c used 27,378 of 190,220 on FreeInference and 55,066 of 462,521 on Chutes. At most 14 and 15 readings per batch, respectively, were required. Selection is recomputed for each supplied vector of lengths, deadlines and budget. These indices recover whether the **largest possible** robust peak exceeds the budget. In particular they return a positive decision in all 187 ambiguous cases.

## 4. Overlap checks

Only 135 completion-order groups had a common recorded service time. They are all from Chutes. The full curve identified the exact reserve in all 135. With budget and lengths only, 76 remained ambiguous.

In the [additional design based on overlapping service intervals](COHORTS.md) the 341 groups comprise 340 from Chutes and one from FreeInference. In this construction, 164 groups needed a positive reserve. The full release curve identified the precise reserve in every group. The fixed rule used 310 of 5,662 available counts. The chosen subgroups reuse the primary traces, and the second construction was exploratory. Common service times alone cannot establish that a particular set shared a decoder.

## 5. Reproduction and stress tests

The trace calculations use the [transformed geometry](evidence/sharing/) in the original paired comparison. Its recorded peaks had already been checked by interval tests and compressed trees. Here the linked implementations and their saved outputs support the added comparisons.

| Calculation | Replay source | Expected record |
|:---|:---|:---|
| Peak intervals | [Extrema](scripts/aggregate.py) | [Counts](evidence/sharing/aggregate.json) |
| Explicit prefix trees | [Enumeration](scripts/aggregate_test.py) | [Coverage](evidence/sharing/aggregate_test.json) |
| Shortest certificates | [Endpoint method](scripts/disclosure.py) | [Counts](evidence/sharing/disclosure.json) |
| All possible subsets | [Indistinguishability](scripts/disclosure_test.py) | [Coverage](evidence/sharing/disclosure_test.json) |
| Positions selected in advance | [Minimal scenarios](scripts/fixed_counts.py) | [Counts](evidence/sharing/fixed_counts.json) |
| All possible fixed subsets | [Enumeration](scripts/fixed_counts_test.py) | [Coverage](evidence/sharing/fixed_counts_test.json) |

The first enumeration creates a new job by following any existing path up to any compatible depth and then adding fresh edges. This exhausts the possible branching structures up to renaming of pages. The test examined 7,414 small batches including 100 seeded varied cases. It evaluated 900,636 tree and overrun-subset combinations across 58,425 trees, checking every tick through the latest cap. Comparisons covered 29,820 distinct within-batch curve cases and 83,750 combinations of nominal capacities and overrun limits. It found 780 curve cases with multiple possible single-overrun peaks.

An independent test for retrospective certificates compared all 40,348 subsets of reported indices in 7,886 cases, including 13 where two reports were necessary to force a positive reserve. For the fixed rule, enumeration checked all 152,542 candidate subsets across 29,089 budgets on 7,414 batches. All these counts describe related re-evaluations of finite inputs, not independent measurements. The [source ledger](SHARED_REFS.md) records the prior-work screen.

Two sensitivity checks alter the timing or informational value of the budget. [Selection before observing capacity](BEFORE_BUDGET.md) uses 4,434 more readings. [The exact-peak condition](KNOWN_PEAK.md) saves 16,684 readings. The [two-pass implementation](SWEEP.md) also covers several overruns.
