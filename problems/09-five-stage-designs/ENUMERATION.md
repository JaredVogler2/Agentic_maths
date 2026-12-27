# Exhausting five-stage designs with response-dependent bounds

[Progress log](README.md#progress-log) · [C++ filter](scripts/enumerate.cpp) · [Exact ranking](scripts/sweep.py) · [Full run](results/sweep.txt)

**Computer-assisted argument, 27 December 2026.** The claim is about the deterministic class C model transcribed in [the parent project](../../publication_scout/opportunities/PS-L066_k-stage-phase2-designs/work/A1_exact_bnb/README.md). At five increasing cumulative sizes t, a trial stops for futility if cumulative successes k are at most its current cutoff. Otherwise it continues, rejecting at the fifth look. Cutoffs start from zero before the first group. Each increment is between zero and the corresponding group size inclusive. The null and alternative success probabilities are p₀ and p₀ + 0.15. Both error probabilities must be at most 0.10. EN₀ is expected total sample size under p₀.

## What was searched

- Minimax first minimizes final N. [A separate exact argument](FRONTIER.md) excludes all shorter horizons than 69 and 72 and fixes their last cutoffs. We independently test **every** last cutoff 0 through N−1 at each of those two horizons for the EN₀ tie-break. Cutoff N makes rejection impossible.
- For minimum EN₀ we enumerate all horizons from 5 through 116 at .40 and through 114 at .50, with all last cutoffs. The [separate time-schedule proof](EN0.md) verifies both results and excludes longer horizons using an [exact truncation bound](results/tail_en.txt). No clinical inference is made.
- The limits passed to the filter are 47.819992, 52.632748, 46.188982 and 44.784246 respectively. Each is strictly above the final feasible value. It suffices to exclude every better candidate. The filter need not find the optimum of a relaxed problem.

## The pruning argument

Write α for null rejection and β for alternative nonrejection. For nonnegative integers U,V, any feasible design satisfies

    EN₀ + U α + V β ≤ EN₀ + (U+V)/10.

At each prefix we lower-bound the left side. Exceeding the search limit plus (U+V)/10 precludes an improvement. The [weights](results/multipliers.txt) and the fixed-horizon weights in the driver affect speed only.

Let Pₕ(t,k) be binomial mass under hypothesis h. Values in a Bellman table are **sums over all ordered histories** ending at (t,k). Each such history has the same mass. To move back one observation, map a row W at t+1 to

    B(W)[k] = ((t+1−k) W[k] + (k+1) W[k+1]) / (t+1).

The two coefficients are ratios of binomial multiplicities. The row already includes path probabilities. At terminal N, assign U P₀ for rejection or V P₁ for nonrejection. Use the specified final cutoff if fixed. Otherwise minimize those two numbers separately for every k, which can only relax the design.

Let Cⱼ(t,k) denote a lower bound on remaining cost after continuing at interim look j. For the fourth look, transport terminal values back to t and add (N−t)P₀(t,k). At each earlier look, try every admissible next time s. There, allow the cheaper of stopping for V P₁ and continuing for Cⱼ₊₁. With fixed last cutoff R, stopping is impossible when k > R because all cutoffs are at most R. Transport back to t, add (s−t)P₀(t,k), and minimize over s separately for each k. A fixed common schedule is among the permitted choices. All extra freedom decreases or preserves the bound.

During enumeration, f(t,k) is the fraction of the ordered histories ending at (t,k) still alive. Between looks it satisfies

    f(t,k) = ((t−k) f(t−1,k) + k f(t−1,k−1)) / t.

At each proposed cutoff, add the newly stopped alternative mass to β and zero out those f entries before the next group. Add the group size times the previous null survival probability to EN₀. For the surviving histories, sum f(t,k) Cⱼ(t,k). Adding accrued EN₀ and V times β already incurred gives the required lower bound. The actual final error tests use the continued f values, summing the appropriate tails. We stop advancing a cutoff if the lower bound on accumulated β exceeds 0.10, and stop increasing a time if accrued EN₀ already exceeds the limit. Both quantities are monotone in the respective loop. At fixed R, cutoff feasibility also requires R−(N−t) ≤ cutoff ≤ R.

## Arithmetic and result

The C++ filter rounds **down** in units of 2⁻⁴² with nonnegative integer arithmetic. Binomial propagation, backward averages, products, minima and sums preserve lower bounds. No complement of a rounded probability is used. Only the integer indices and weights are subtracted. The stop mass and null reach are at most one. Accrued cost plus future cost and both error terms cannot exceed 116+U+V, with U,V ≤ 10⁶. Multiplying by 2⁴² fits unsigned 64 bits. Unscaled time factors in probability updates are at most 116 and those in binomial generation are at most 20. Backward numerators, scaled products and threshold comparisons use 128 bits. For example the scaled product is bounded by (116+2·10⁶)·2⁸⁴. All threshold decisions compare lower bounds with exact rational constants. Run with assertions enabled.

[The log](results/sweep.txt) has eight retained designs, including five at N = 69. Python recomputes each from the exact number of ordered surviving paths, compares errors using fractions and ranks by exact EN₀. All eight are feasible. The .30 winner is [checked again by backward recursion](results/extra.txt). The two free-horizon winners also agree with a separate [schedule-first search](EN0.md) over 8,611 schedules. The checks share the design model and weighted-error inequality. They are internal replications.

## Reproduce

Run under Bash with Python 3.12 and GCC 14 supporting unsigned 128-bit integers. The first filter and ranking require no external data or optimizer.

```bash
set -euo pipefail
d=$(mktemp -d)
g++ -O3 -std=c++17 scripts/enumerate.cpp -o "$d/enumerate"
python3 scripts/sweep.py "$d/enumerate" results/multipliers.txt > "$d/sweep.txt"
diff -u results/sweep.txt "$d/sweep.txt"
python3 scripts/frontier.py | diff -u results/frontier.txt -
python3 scripts/frontier.py 0.30 4/22 8/32 13/45 19/59 25/69 | tail -6 | diff -u results/extra.txt -
python3 scripts/tail_en.py | diff -u results/tail_en.txt -
```
