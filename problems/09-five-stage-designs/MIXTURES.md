# When the scheduled looks are randomized

[Research log](README.md) · [Exact fractions](results/mixture.txt) · [Independent scan](results/mixture_scan.txt) · [Source notes](SOURCES.md)

**Computational theorem for review · 28 December 2026 UTC.** Relative to deterministic cumulative-count cutoffs, preassigning a random schedule lowers the minimum attainable maximum size by one in both minimax benchmarks. A deterministic rule using ordered histories can reach those same smaller caps. The stronger finding concerns the optimum expected size at each cap, which requires three different calendars even when ordered histories are available. That improvement in maximum size comes with a cost. For example, at null response probability .50, giving the randomized procedure a maximum of 72 instead of 71 lowers its optimum expected size under the null by **8.358496**.

| Null probability | Maximum allowed | Deterministic EN₀ | Optimal randomized EN₀ | A | B |
|---|---:|---:|---:|---:|---:|
| .30 | 68 | Infeasible | 52.660089 | 1832.341 | 2300.696 |
| .30 | 69 | 47.737572 | 47.625646 | 367.367 | 573.796 |
| .50 | 71 | Infeasible | 57.505832 | 21918.544 | 20720.352 |
| .50 | 72 | 52.632747 | 49.147337 | 561.862 | 738.071 |

The deterministic column uses the [previous analysis](SEPARATE.md) under cumulative futility cutoffs. The randomized column solves a different problem. Independent Bernoulli observations have response probability p₀ or p₁ = p₀ + .15. Draw a calendar of one to five positive, strictly increasing observation times, independently of outcomes. At interim looks the only decisions are futility or continuation. At the last look decide whether to reject the null. Decisions may depend on the whole observed history and independent randomness. Future observation times cannot be adapted to responses. Minimize the expected number of observations under p₀ subject to bounds of .10 on the null rejection probability α and alternative nonrejection probability β.

**The error bounds are unconditional.** Every component shown below violates at least one individual error limit. For instance a component of the .30, cap 69 mix has α about .12869. Requiring each assigned procedure to meet both limits separately eliminates the advantage of mixing. These are mathematical comparisons only.

## The attaining schedules

Each row lists the probability of drawing a schedule, followed by cumulative cutoff / observation time. Continue, or at the terminal time reject, exactly when successes exceed the cutoff. All schedules satisfy the earlier class C increment restrictions. Weights below are rounded and should not be used to test feasibility. The [integer calculation](scripts/mixture.py) recovers the exact rational weights, achieving both errors exactly .10.

| p₀ | Cap | Probability | Look sequence |
|---|---:|---:|---|
| .30 | 68 | .294005831 | 7/33 11/43 15/52 19/60 24/67 |
| .30 | 68 | .654999598 | 6/30 10/40 14/49 19/60 25/68 |
| .30 | 68 | .050994571 | 6/30 10/40 14/49 19/60 24/67 |
| .30 | 69 | .600278592 | 5/24 9/35 14/47 19/59 25/69 |
| .30 | 69 | .009503687 | 4/22 8/32 12/42 17/54 24/68 |
| .30 | 69 | .390217721 | 5/25 9/35 14/47 19/59 25/69 |
| .50 | 71 | .185035173 | 16/39 23/50 29/58 35/65 40/70 |
| .50 | 71 | .543837487 | 16/39 22/48 29/58 35/65 40/70 |
| .50 | 71 | .271127340 | 16/39 23/50 29/58 35/65 40/71 |
| .50 | 72 | .371979370 | 10/25 17/37 24/48 31/59 40/71 |
| .50 | 72 | .590809784 | 10/25 17/37 24/48 31/59 41/72 |
| .50 | 72 | .037210846 | 10/25 16/35 24/48 31/59 41/72 |

## Why the smaller caps are minimal

Complete stopped paths to n observations, conditioning rejection on the full binary sequence. At null size .10, spend that probability first on paths with the largest ratio of alternative to null mass, splitting the last group fractionally. This maximizes power by the exchange argument in [the frontier proof](FRONTIER.md). The exact power ceilings at n = 67 and 70 are approximately .896552063 and .898618808, respectively. Both fall short of .90. The mixtures at 68 and 71 prove sharpness.

In fact a deterministic decision using the **order** of observations can already reach each smaller cap at one look. Reject at counts above k and on the first m lexicographically ordered paths at k. With h = 20p₀, subtract the null mass numerator for counts above k from 20ⁿ/10, divide by hᵏ(20−h)^(n−k) and round down to obtain m. At (n,h,k) = (68,6,25) this gives m = 513298343407825047. At (71,10,41) it gives m = 54410198355256150028. Both powers exceed .90. This uses permutation order to break ties and falls outside deterministic cumulative cutoffs. One could also randomize just at the boundary count. Neither construction minimizes expected size.

## Why exactly three calendars are needed

Let e be the expected sample size under the null. For a pure policy d put a = α−.10, b = β−.10. All random decisions can be drawn in advance independently of the response stream, so their costs and errors are averages over pure policies.

For each cap the three listed schedules give vectors e, a and b with three entries each. Convolve binomial cohorts on integer counts of live paths to recover them. Normalize the cross product of a and b by the sum of its coordinates to get weights w. The checker verifies positivity, unit sum and w·a = w·b = 0. Set v = w·e. Solve the two equations making

    eᵢ + A aᵢ + B bᵢ

equal across the three schedules. The common value is v. Both A and B are strictly positive. If every policy has this penalized cost at least v, averaging proves that every feasible mixture has e ≥ v. Equality requires both error budgets to bind and all weight to lie on policies attaining equality. This also certifies the same three schedules as optimal throughout the triangle of their actual (α,β) pairs for a fixed cap. The weights are barycentric coordinates there and the expected size at budgets (x,y) is v − A(x−.10) − B(y−.10).

### Verification over the full class

Use exactly five scheduled looks. If there are fewer and the horizon is at least five, insert ignored looks before the terminal time. Exclude shorter horizons separately by the weighted error bound below.

At fixed horizon n let W₀(t,j), W₁(t,j) be the probabilities of one ordered length-t sequence with j successes under the two hypotheses. For h = 20p,

    W(t,j) = hʲ (20−h)^(t−j) / 20ᵗ.

The target before subtracting the budget allowance is H = v + (A+B)/10. If the sum of min(AW₀, BW₁) over all length-n paths exceeds H, the error terms alone exclude n and all shorter horizons by ignoring extra outcomes. This excludes every N up to 60, 42, 69 and 49 in table order.

Otherwise at the terminal time charge min(AW₀, BW₁). At an earlier look choose between BW₁ for stopping and the cost of continuing to the next time s. Continuing costs (s−t)W₀ plus the sum of all successor costs. Propagate that sum backward by adding the two children for each observation. At the first look add the first sample size and weight each count class by its number of histories. This optimizes independently at every history because conditional on the current count all histories have identical future choices and probabilities. The checker also verifies by a separate one-step recursion that at every state of each listed calendar the claimed decision is strictly cheaper than its alternative and gives root cost H.

The [exact Python search](scripts/mixture.py) uses integers with a common denominator. First fix the first two times and allow every subsequent interim time to depend on the observed history, leaving the terminal time fixed. This gives a lower bound by choosing the cheapest permissible next time separately at each history. Keep every pair with bound at most H. Then fix a third time in every surviving pair and repeat. Finally fix a fourth time and apply the exact recursion. Exactly the three listed calendars survive for each cap.

By strictness the minimizing decisions on reachable histories are forced. Every displayed look can stop some still-live path, since each cutoff increases and no increment exceeds its cohort size. Therefore a shorter schedule padded with an ignored look cannot attain equality. Noncollinearity of the three error pairs and strictly positive weights force precisely these three calendars in these proportions at (.10,.10). This excludes even a two-calendar solution with randomized decisions at its scheduled looks.

### Independent full scan

The [C++ checker](scripts/mixture_scan.cpp) tries all five-element subsets of the times from 1 to the cap. It has no prefix filter. It uses the same multipliers but aggregates masses and costs over all histories of each success count. To go back from t+1 to t for count j it takes

    ((t+1−j) V[j] + (j+1) V[j+1]) / (t+1).

This partitions the two child classes according to the last observation. All masses are rounded down at scale 10¹⁷, then costs and sample masses at 10¹². Multipliers are rounded down at 10⁹. All operations preserve lower bounds and the target is rounded upward. No pruning at equality is permitted. Mass numerators stay below 20·10¹⁷ + 1. Each cost entry is bounded by 22000·10¹² since it can always stop, and a backward sum before division is below 74 times this amount. The product applying a multiplier uses 128 bits. Exactly three calendars survive each [scan](results/mixture_scan.txt), matching the exact checker over **48,674,094 calendar evaluations** in total, with overlap between caps.

## Replay

From this problem folder with Python 3.10 or later, Bash and G++ with 128-bit integer support, use

```bash
set -euo pipefail
d=$(mktemp -d)
python3 scripts/mixture.py | diff -u results/mixture.txt -
g++ -O3 -std=c++17 scripts/mixture_scan.cpp -o "$d/scan"
python3 scripts/mixture.py --scan | "$d/scan" | diff -u results/mixture_scan.txt -
```

The supports were found by iteratively minimizing penalized cost and solving a small linear program on the returned schedules. Only the supports enter the certificates. The proof does not depend on that numerical search. Adaptive calendars, early efficacy decisions, the uncapped randomized EN₀ problem and priority remain open here.
