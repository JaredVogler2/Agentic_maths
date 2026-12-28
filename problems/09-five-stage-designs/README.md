# Five-stage futility designs

[Review manuscript](calendars.pdf) · [LaTeX](calendars.tex) · [Reproduction and review](CALENDAR_REVIEW.md) · [External review](external/START.md) · [All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Parent project PS-L066](../../publication_scout/opportunities/PS-L066_k-stage-phase2-designs/README.md)

**Computational statistics** · External review draft · 28 December 2026

## Research question

Which five-stage futility designs minimize sample size under the published constraints? Exact values would distinguish a heuristic's performance from the true limits of the model. The [paper](https://doi.org/10.1080/10618600.2025.2612633) and [supplement](https://doi.org/10.6084/m9.figshare.31062046.v1) are identified in the repository. The new review compares grouped binomial designs and random group sizes. A full-text priority review is still needed.

**Current result.** A [randomized extension](MIXTURES.md) identifies exactly three necessary calendars for each of four caps. The [deterministic maps](SEPARATE.md) retain 26 possible winners under separate error limits.

## Next test

Determine the exact optimum restricted to two calendars. Determine the best randomized EN₀ with no maximum-size cap and bound the improvement available to adaptive calendars. Audit the earlier deterministic horizon proof and obtain the original run settings.

## Progress log

### 2026-12-28 UTC · The cost of leaving out a calendar

The [external review draft](calendars.pdf) adds a sharp bound in Section 8. Omit any one of the three optimal calendars. The cheapest feasible replacement at cap 71 increases the null mean by just **0.000000300179 observations**. The least-cost replacement still uses three calendars. Every two-calendar policy costs strictly more, and its exact optimum remains open. The very small penalties argue for caution about practical significance.

The [proof supplement](REFEREE_CHECK.md) bounds the probability assigned to each optimal calendar in any near-optimal procedure. An independent exact search reading the printed calendar table covered 52,582,655 one- through five-look calendars with pruning. A second implementation matched every changed supporting plane. A separate [unpruned scan](results/tilt_scan.txt) checked 146,022,282 five-look comparisons, counting repeated calendars. All verification so far is internal.

[Review questions](external/START.md) · [Fillable report](external/REPORT.pdf) · [Replay](external/replay.sh) · [Literature comparison](SOURCES.md)

### 2026-12-28 UTC · Review manuscript and sharp error sensitivity

The [ten-page manuscript](calendars.pdf) gives the complete computational proof and distinguishes the three calendars required for minimum expected size from the single ordered-history look sufficient for feasibility. Its [review guide](CALENDAR_REVIEW.md) includes all replay and build commands. The draft awaits human statistical review and a broader priority search.

**How stable is the result?** At p₀ = .50 and cap 71, increasing both allowed errors from .10 to about .10000136216445 makes a two-calendar optimum possible at the exact boundary. The [rational calculation](results/calendar_checks.txt) gives the largest centered open square where every pair of limits still requires three calendars, for each of the four cases. The [second evaluation](scripts/calendar_checks.py) also checks all twelve randomized components, the four deterministic comparisons and the proof of the minimum caps for deterministic cumulative cutoffs. Both earlier searches reproduced their archived outputs.

### 2026-12-28 UTC · Sharp expected sizes for randomized calendars

The [new proof](MIXTURES.md) allows a calendar drawn before observing outcomes and enforces both error limits across this draw. Compared with deterministic cumulative-count cutoffs, the smallest maximum sizes fall from 69 to 68 and from 72 to 71. A rule using ordered histories can reach those smaller caps without randomization. The substantive restriction is that **three distinct calendars are necessary** to attain each optimal expected size, even with full history at decision times.

| p₀ | Minimum cap | Best EN₀ there | Cap increased by one | Best EN₀ there |
|---|---:|---:|---:|---:|
| .30 | 68 | 52.660089 | 69 | 47.625646 |
| .50 | 71 | 57.505832 | 72 | 49.147337 |

An [exact integer search](results/mixture.txt) and a [second scan](results/mixture_scan.txt) of 48,674,094 calendar evaluations agreed. Individual schedules violate one error limit. The guarantees apply only to the randomized procedure as a whole. These are mathematical benchmarks awaiting external review.

The [direct supplement comparison](SOURCES.md) confirmed all four original schedules and the packaged deterministic objectives. Rounding five cohorts separately can move the realized size up to two outside the nominal integer search limits. The archived run settings still require confirmation.

### 2026-12-27 · Separate error limits and a second exact search

The [exact two-limit search](SEPARATE.md) reproduces the four earlier counts of retained schedules using integer arithmetic. The [map](results/separate.svg) shows where the original optimum changes as the two limits vary independently. For minimum expected size under the null at p₀ = .50, changing either limit alone from .10 to .1002 preserves the optimum. Increasing both to .10008 admits a cheaper design.

A separate [cohort calculation](scripts/check_map.cjs) verified the exact errors and costs of the 26 possible winners. Strict cutoff increments extend uniqueness to arbitrary deterministic cutoffs on at most five fixed looks, subject to the model and search proof. These sensitivity results are mathematical benchmarks. They make no clinical recommendation.

See the [updated literature search](SOURCES.md) and [evidence record](../records/README.md). These are internal results awaiting external review.

### 2026-12-27 · Stability of the four benchmark schedules

The [sensitivity proof](STABILITY.md) gives a maximal interval containing .10 on which each incumbent stays optimal in class C as the two error limits vary together. The [exact table](results/stability.csv) identifies the first strictly better design in each case. Independent integer calculations checked all eight schedules and excluded shorter minimax horizons at .1002. The original constraints, global pruning proof and packaged replay still require review.

### 2026-12-27 · Extension beyond the cutoff increment restriction

The [normalization argument](NORMALIZATION.md) shows how to convert a competing fixed schedule with up to five looks and arbitrary deterministic futility cutoffs into the searched class. It preserves the set of paths that reject and can only reduce expected sample size. The [small path check](results/normalize.txt) passed 678,144 comparisons. This proposed extension still requires a fixed calendar, with futility as the only early decision. It depends on the optimality and terminal arguments below.

### 2026-12-27 · Exhaustive search and a better minimax tie-break

The [new enumeration](ENUMERATION.md) gives candidate optimal solutions for all four previously timed-out benchmarks. We verified every retained design with rational arithmetic. The 69-person optimum improved again, from 47.819991 to **47.737572** expected observations under the null. The later cutoff at the last look remains 25. [Full search log](results/sweep.txt) · [Additional backward check](results/extra.txt)

| Objective | p₀ | Cumulative cutoffs / sample sizes | EN₀ | Null rejection | Power |
|---|---:|---|---:|---:|---:|
| Minimax | .30 | 4/22, 8/32, 13/45, 19/59, 25/69 | 47.737572 | .09998998 | .90014217 |
| Minimax | .50 | 10/26, 17/38, 26/52, 33/63, 41/72 | 52.632747 | .09548644 | .90001434 |
| Minimum EN₀ | .40 | 6/20, 11/30, 18/44, 27/62, 39/86 | 46.188981 | .09967210 | .90033067 |
| Minimum EN₀ | .50 | 8/19, 16/33, 27/52, 37/68, 48/87 | 44.784245 | .09995297 | .90005781 |

The [independent terminal audit](FRONTIER.md) verifies the minimum maximum sizes and shows that 25 and 41 are the only admissible last cutoffs at these horizons. A [second search and truncation proof](EN0.md) recovered both minimum-EN₀ designs and excluded improvements even beyond the archived terminal limits of 116 and 114. All results depend on the stated deterministic five-look rules. The original supplement, proof details and priority still need independent review. These are research benchmarks only.

### 2026-12-27 · Exact terminal bounds and four feasible improvements

In the two minimax cases, the smallest possible maximum sample sizes are **69** for p₀ = .30 and **72** for p₀ = .50, under the deterministic futility rules below. The argument and two arithmetic checks are ready for independent review. The expected sample size tie-break remains open. For all four previously [timed-out rows](../../publication_scout/opportunities/PS-L066_k-stage-phase2-designs/work/A1_exact_bnb/timeouts_C.jsonl), a local search found feasible designs with smaller expected sample sizes under the null (EN₀) than the [Table S2 transcriptions](../../publication_scout/opportunities/PS-L066_k-stage-phase2-designs/verification/internal_consistency.out).

| Objective | p₀ | Table S2 EN₀ | New EN₀ upper bound | New cumulative cutoffs / sample sizes |
|---|---:|---:|---:|---|
| Minimax | .30 | 48.9994 | **47.8200** | 6/27, 10/37, 15/50, 19/59, 25/69 |
| Minimax | .50 | 53.9709 | **52.6327** | 10/26, 17/38, 26/52, 33/63, 41/72 |
| Minimum EN₀ | .40 | 46.3340 | **46.1890** | 6/20, 11/30, 18/44, 27/62, 39/86 |
| Minimum EN₀ | .50 | 45.1030 | **44.7842** | 8/19, 16/33, 27/52, 37/68, 48/87 |

These are numerical benchmark results under the [class C definition](../../publication_scout/opportunities/PS-L066_k-stage-phase2-designs/work/A1_exact_bnb/README.md) from the [paper](https://doi.org/10.1080/10618600.2025.2612633) and [supplement](https://doi.org/10.6084/m9.figshare.31062046.v1). At each look a design continues only if cumulative successes exceed its cutoff. It rejects the null if all five looks pass. Each positive stage size bounds its nonnegative cutoff increment. The alternative is p₁ = p₀ + .15. The maximum null rejection probability is .10 and the minimum power is .90. No clinical use or publication priority is claimed.

#### Why the smaller terminal sizes fail

1. Imagine every binary response path is completed to length N, even after stopping. Let w₀ and w₁ denote the probabilities of a particular ordered path under the two hypotheses. Choose λ as the likelihood ratio w₁/w₀ at a reference count of successes. Score each path by w₁ − λw₀. Any feasible rejection event must have total score at least .90 − .10λ. The sum of all positive scores bounds this from above. For N = 67 at p₀ = .30 and N = 70 at p₀ = .50, the upper bound falls short using reference counts 25 and 40 respectively. This excludes every smaller horizon too, since a shorter test can ignore trailing responses.
2. For N = 68 and 71, use reference counts 25 and 41. At each time j, consider a single hypothetical futility cutoff r. Every full path having at most r successes at j is excluded from rejection, even if another cutoff already stopped it. Thus the **positive score** on this excluded set cannot exceed the sum of all positive scores less the required score. Its alternative probability also cannot exceed .10. Keep the largest r passing both necessary tests, or −1 if none passes.
3. Apply these largest cutoffs simultaneously at **every** time through N. The resulting rejection event is a subset of every feasible design's rejection event. Its null probability is therefore a lower bound. Counting surviving paths gives **.111278302602** at N = 68 and **.103596412059** at N = 71. Both exceed .10. The feasible designs in the table attain the next integers.

#### Reproduce and extend

From this problem directory, run `python3 scripts/exact_check.py` with assertions enabled. The [standard-library verifier](scripts/exact_check.py) uses rational arithmetic, cross-checks the cutoff calculations with a backward recursion, and re-evaluates all eight designs. The [exact output](results/exact_check.txt) includes full fractions. The checks share the same mathematical argument.

To reproduce the [candidate search](scripts/find_witnesses.cpp), run `g++ -std=c++17 -O3 scripts/find_witnesses.cpp -o /tmp/find_witnesses && /tmp/find_witnesses`. The [search log](results/search.txt) records p₀, a fixed-N flag, EN₀, and the five cumulative pairs. The floating-point search visits nearby stage sizes and a narrow band of cutoffs around the specified starting curves. It cannot establish global EN₀ optimality. Next, use the exact terminal bounds and new incumbents to prune an exhaustive search for all four EN₀ objectives. Independent proof review remains necessary.

### 2026-12-27 · Initial review

[PS-L066](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L066_k-stage-phase2-designs/STATUS.md) reports 108 of 112 benchmark rows and agreement on a 52-row second search. The [four timed-out jobs](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L066_k-stage-phase2-designs/work/A1_exact_bnb/timeouts_C.jsonl) all have K = 5, α = β = 0.10 and p₁ = p₀ + 0.15. At p₀ = 0.30 and 0.50 minimize maximum sample size, then expected size under the null. At p₀ = 0.40 and 0.50 minimize expected size under the null.
