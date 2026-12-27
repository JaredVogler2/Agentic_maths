# Separate type I and type II limits for five-look designs

[Benchmarks](README.md) · [Common cap](STABILITY.md) · [Exact optima](results/separate.csv) · [Integer replay](scripts/separate.cjs)

**Proof and computational study · 27 December 2026.** Let a and b be the largest allowed null rejection probability α and alternative nonrejection probability β. Each benchmark uses the transcribed class C rules, independent Bernoulli responses, p₁ = p₀ + .15 and five fixed looks with early futility only. The minimax rows minimize N and then EN₀. The other rows minimize EN₀ over all finite N.

**The two limits can interact.** In the minimum-EN₀ row at p₀ = .50, holding either limit at .10 leaves the incumbent optimal even if the other rises to .1002. Raising both to .10008 admits a cheaper schedule ending at 47/85. At (.10010, .10003) another schedule ending at 48/87 wins instead. These are statements about the benchmark model.

## Locate the optimum

Work inside the rectangle from the incumbent's error pair to (.1002, .1002), inclusive. Below either lower endpoint that incumbent is infeasible. The upper limits define the coverage of this calculation.

| Objective | p₀ | Incumbent α | Incumbent β | Retained | Possible optima, including incumbent |
|---|---:|---:|---:|---:|---:|
| Minimax, N = 69 | .30 | .099989978611 | .099857827764 | 17 | 13 |
| Minimax, N = 72 | .50 | .095486438723 | .099985662887 | 83 | 8 |
| Minimum EN₀ | .40 | .099672096891 | .099669328894 | 2 | 2 |
| Minimum EN₀ | .50 | .099952967156 | .099942185272 | 3 | 3 |

The incumbent loses exactly when **both** limits meet or exceed the entries in **any one** of its rows below. A dash imposes no further condition within the rectangle. The listed schedule wins where that row first becomes attainable, with a dash interpreted as the incumbent's corresponding error. Values are rounded to 12 decimal places. For comparisons near equality use the [exact fractions](results/separate.csv).

| Objective | p₀ | a at least | b at least | Cumulative cutoff / time |
|---|---:|---:|---:|---|
| Minimax | .30 | — | .100099261357 | 5/24 10/38 14/47 18/57 25/69 |
| Minimax | .30 | .100071732552 | .100030564376 | 5/24 9/35 13/45 17/55 25/69 |
| Minimax | .30 | .100088950238 | — | 4/22 8/32 13/45 18/57 25/69 |
| Minimax | .50 | — | .100027022350 | 10/26 17/38 24/49 31/60 41/72 |
| Minimax | .50 | .095548763454 | .100019642223 | 10/26 18/39 26/53 33/63 41/72 |
| Minimum EN₀ | .40 | .100137948005 | — | 6/20 11/30 18/44 26/60 39/86 |
| Minimum EN₀ | .50 | .100017013277 | .100077866445 | 6/16 13/28 23/45 36/66 47/85 |
| Minimum EN₀ | .50 | .100092565219 | .100019881245 | 6/16 15/31 25/48 38/70 48/87 |

To find the winner anywhere in the rectangle, select the benchmark in the CSV by (20p₀, search_end), respectively (6,69), (10,72), (8,116) and (10,114). Among **all roles** with α ≤ a and β ≤ b take the smallest EN₀. The CSV reports actual errors. The eight rows above are marked `corner`. There are 14 additional rivals marked `winner` and four incumbents.

### Local view around the original budgets

![Four panels showing incumbent feasibility and where a cheaper design first becomes feasible as the two budgets vary](results/separate.svg)

The figure clips both axes to [.0998,.1002] for comparison. Some boundaries lie outside the view, especially the type I threshold in the second minimax row. A change of 10 on either axis means an increase from .10 to .10010. The exact fractions determine whether a point on a boundary is included.

## Why the map is complete

For each schedule d let A(d) be the larger of its α and the incumbent's α. Define B(d) similarly for β. Inside the rectangle, d is feasible exactly when a ≥ A(d) and b ≥ B(d). Discard a rival whenever a strictly cheaper one has both A and B no larger. This preserves every possible optimum. Each remaining rival wins at its own (A,B), since otherwise it would have been discarded. The code checks that all remaining costs are distinct, that each rival is strictly cheaper than the incumbent, and that only the incumbent qualifies at (.10,.10). Hence every budget pair in the rectangle has a unique class C winner. Among the retained rivals' (A,B) pairs, only the coordinatewise minimal ones matter for the first loss of incumbent optimality. These give the eight rows above.

Coverage requires excluding every unlisted competitor cheaper than or tied with the incumbent. The replay implements the following checks with integers. It shares the mathematical relaxations and multipliers of the earlier searches.

1. At the upper corner (.1002,.1002), repeat the [fractional likelihood-ratio test](FRONTIER.md) at 68 and 71 for the minimax rows. For each time, forbid a proposed lower tail of successes. Spend the available size on remaining completed histories in descending order of terminal successes, allowing a fractional last group. The likelihood ratio increases with the count, so failure excludes that tail and every larger one. Imposing all largest individually admissible tails together gives a subset of any feasible rejection event. Its null probability exceeds .1002. Padding excludes shorter horizons. This also handles N ≤ 71 for the free .50 row. At .40 and N = 69 even the unrestricted fractional test fails.
2. For free horizons use [truncation](EN0.md) at T = 116 and 114, respectively. Reject every survivor at T and retain earlier futility decisions. This can only reduce EN₀ and β for any N ≥ T. Minimize EN₀ + 180β after truncation over policies with four interim looks that may choose subsequent times from the history, padding by ignored looks as needed. Subtracting 180 × .1002 gives lower bounds exceeding 47.692877 and 46.183261, respectively. These exceed the finite search limits.
3. Search all remaining free horizons and each minimax horizon. The EN₀ limits in table order are 47.737573, 52.632748, 46.188982 and 44.784246, each above its incumbent. In the minimax rows the terminal count alone rules out cutoffs of at least 26 and 42, respectively, because their alternative failure probabilities exceed .1002. Group terminal cutoffs ≤ 24 at .30 and ≤ 39 at .50. Test the other cutoffs individually.
4. Use the [penalized continuation bound](ENUMERATION.md) with exact ordered-path masses. For nonnegative u,v any competitor within the search limits has EN₀ + uα + vβ ≤ limit + (u+v) × .1002. At (t,k) one particular ordered history has scaled mass $h^k (20-h)^{t-k} 20^{116-t}$ for h = 20p. To propagate a cost backward one observation, add the two child values. For each possible next look, add the group size times the history's null mass. Minimize over next times separately for each history. At the next look allow stopping for v times the alternative mass or continuing, except that counts exceeding a known final cutoff ceiling must continue. At the terminal look rejection costs u times the null mass. In a grouped search mandate rejection above the ceiling and allow the cheaper terminal decision at or below it. A fixed cutoff mandates both decisions. These choices include every tested schedule, so the relaxed minimum is a lower bound.
5. At each prefix count live ordered histories by Pascal addition and remove all counts up to the proposed cutoff. Charge accrued sample cost, incur v times the stopped alternative mass and add the continuation bound times the surviving multiplicities. Prune if the sum exceeds the permitted bound. Accrued EN₀ increases weakly with the next time, and accumulated β increases weakly with the cutoff, giving two further stopping rules. Test every remaining legal terminal cutoff exactly. A separate backward recursion verifies all 105 retained schedules.

## Uniqueness with up to five fixed looks

All 130 increments among the 26 winning schedules satisfy 0 < Δr < Δt, counting from time and cutoff zero. The smallest cutoff increase is three and the smallest difference Δt − Δr is one. This gives an extension to the [wider deterministic family](NORMALIZATION.md).

Any tying or better schedule in that family has first active time at most 52, because every path reaches that time and the objective is at most the incumbent's EN₀ once shorter horizons are excluded in the minimax problems. Its horizon is at least 69 by step 1. Thus there are enough times for the same merging, running maxima and padding as in the normalization argument. Normalization preserves the rejection event and N and weakly reduces EN₀. The result must be the unique class C winner. If the backward normalization had increased any cutoff, the next increment would equal the entire time increment. Strict inequality excludes that. Positive increments then exclude any plateau caused by a copied look or a running maximum. With at most five original looks, removing or merging a look would have required such a copy. Consequently the original times and cutoffs coincide with the winner.

## Replay

From this directory with Node.js 18 or later run

```bash
set -eo pipefail
node scripts/separate.cjs results/multipliers.txt | diff -u results/separate.csv -
node scripts/check_map.cjs | diff -u results/separate.svg -
```

The script also compares pruning with direct enumeration for N = 8 at p₀ = .40 with both caps .43 and EN₀ ≤ 7. The four checks retain 92 schedules unrestricted, 35 with final cutoff at most 2, 25 with cutoff 2 and 57 with cutoff 3. The benchmark results depend on the transcribed model. The calculations do not verify the published supplement or cover randomization, adaptive calendars or early efficacy decisions.

The [second script](scripts/check_map.cjs) recomputes every published schedule by convolving five whole binomial cohorts. It checks legality, exact errors, costs, strict increments and the eight minimal corners among the reported rivals before drawing the chart. Only rendering uses floating point. This checks the published table independently of the continuation recursion. It cannot by itself establish completeness. The full integer search yielded the same survivor counts as the earlier common-cap run, and the new scripts were replayed in V8 with in-memory bindings. A standalone Node replay and external review of the model and proof are pending.
