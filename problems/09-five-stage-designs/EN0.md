# Exact lower bounds and exhaustive search for the two EN₀ rows

[Problem](README.md) · [Schedule filter](scripts/schedules.cpp) · [Cutoff search](scripts/cutoffs.cpp) · [Multipliers](results/multipliers.txt)

**27 December 2026 · Computer-assisted proof draft.** The benchmark is the five-look class C family with independent binary responses, p₁ = p₀ + .15, α ≤ .10 and β ≤ .10. Here β is the probability under p₁ of failing to reject. Each positive group size bounds its own nonnegative cutoff increment, with previous cumulative cutoff zero before the first group. Futility at a look means cumulative successes at or below its cutoff. The two terminal caps are those in the [archived search specification](../../publication_scout/opportunities/PS-L066_k-stage-phase2-designs/work/A1_exact_bnb/timeouts_C.jsonl). We also remove these terminal caps mathematically by bounding every larger horizon. Other stopping rules and clinical use are outside the claim.

| p₀ | Terminal cap | Admitted schedules | Winning cumulative cutoffs / sizes | EN₀ |
|---|---:|---:|---|---:|
| .40 | 116 | 847 | 6/20, 11/30, 18/44, 27/62, 39/86 | 46.18898103207 |
| .50 | 114 | 7,764 | 8/19, 16/33, 27/52, 37/68, 48/87 | 44.78424505403 |

[Exact objective fractions](results/cutoffs.txt) · [Filter counts by horizon](results/schedules.txt). These are the earlier feasible designs. The new work is a lower-bound argument and an exhaustive exclusion of strictly better designs. Ties were pruned.

## A lower bound for any schedule

Write Wₕ(i,j) for the probability of one particular ordered h-hypothesis history with j successes in i trials. For any nonnegative integer weights A, B,

    L = EN₀ + A α + B β − (A+B)/10 ≤ EN₀

on every feasible design. The weights in the input file, keyed by 20p₀ and N, were chosen by numerical tuning. Any nonnegative values give a valid bound. Their optimality is unnecessary.

At horizon 69, even a completely arbitrary rejection event has weighted error at least the sum over all ordered histories of min(A W₀, B W₁). In both rows this exceeds (A+B)/10 for the supplied weights. Every shorter design embeds in the same experiment by ignoring trailing outcomes. The checker verifies both inequalities using integers.

For a fixed terminal N and four ordered interim times, minimize the penalized cost before subtraction. Measure continuation values per unit null probability of reaching a particular history. Stopping for futility at (i,j) costs B W₁(i,j)/W₀(i,j). Rejecting at N costs A. At an interim look, continuing to time s costs s−i plus the null expectation of the next value. The look value is the lesser of stopping and continuing. The terminal value is the lesser of stopping and rejecting. At the root pay the first group size plus the null expectation at the first look. These choices may ignore cutoff restrictions, which can only decrease the cost. Null expectations use the one-step Bernoulli recursion repeatedly.

The [filter](scripts/schedules.cpp) first fixes the first two times and allows every history to choose its own third and fourth times, keeping N fixed. It discards a prefix only when the relaxed bound is already too high. It then fixes three common times and relaxes just the fourth, then fixes all four. At each refinement the first time is searched from the smallest surviving first time for that prefix of later times. This can revisit rejected times and never skips a surviving one. A missing prefix list means no extension can succeed. All times are strictly increasing and each leaves space for the required remaining looks.

All Bellman values are nonnegative before subtracting the error allowance. The filter rounds down to integer multiples of 10⁻⁹ at every step, including the binomial masses for the first look. It also caps stopping costs from above at 2,000,000 before minimization, further relaxing the bound. GMP computes likelihoods and first-look masses. Backward one-step sums use signed 64-bit integers. At the input weight limits even five times the largest scaled continuation cost is below 1.1 × 10¹⁶. Initial weighted sums use signed 128-bit integers and are below 3 × 10²⁶. Subtraction of the allowance is exact. The printed diagnostic bound is rounded down again to millionths.

The filter retains schedules whose bounds lie below 46.189000 and 44.784300 respectively. Each threshold is strictly above the corresponding feasible objective. In the summary the first four columns are 20p₀, N, the lower bound in millionths clipped at that threshold and the number of retained schedules. The last two columns count retained prefixes with two and three fixed common times.

## Removing the terminal caps

The [independent tail calculation](scripts/tail_en.py) considers **every** N ≥ T, with T = 116 at p₀ = .40 and T = 114 at p₀ = .50. Truncate at T, discard looks at or after T, retain earlier futility decisions and reject the null unconditionally at T on surviving paths. There are at most four retained times. Pad to four if needed by inserting ignored looks before T, allowed because the relaxation permits always continuing. Truncation can only decrease EN₀ and β. We deliberately use A = 0 so any increase of α is irrelevant. For any originally feasible design,

    EN₀(original) ≥ EN₀(truncated) + 180 β(truncated) − 18.

Minimize the right side over relaxed policies with four interim times. At the last interim time i the cost for a particular history is the lesser of 180 W₁(i,j) and (T−i) W₀(i,j). At each earlier look a history can stop for 180 W₁ or choose any next time leaving enough space for the remaining looks. For continuation, add the group size times W₀ and sum the optimized child costs over all ordered continuations. The first time is chosen before observing data. This recursion includes all padded truncated policies. It uses integer masses on scale 20ᵀ with no rounding.

The [resulting lower bounds](results/tail_en.txt), rounded down, are **47.728877** at p₀ = .40 and **46.219261** at p₀ = .50. Both exceed the respective incumbents. Thus allowing arbitrarily large finite terminal sizes cannot improve either result under the stated five-stage rules.

## Exhausting cutoffs on the survivors

The [second program](scripts/cutoffs.cpp) counts ordered paths at each possible success total. All probabilities and expected costs are scaled by 20ᴺ. On these integer weights, the continuation recursion adds the values on the two children since each child already carries its path probability. For each prefix the program keeps actual accrued EN₀ cost and the B-weighted probability of earlier futility. The bound adds optimal relaxed continuation values for every survivor. As the next candidate cutoff increases by one, the corresponding paths change from continuation to immediate futility. A prefix is pruned when this lower bound reaches the incumbent, accrued EN₀ alone reaches it, or actual β exceeds .10. A cutoff reaching the current sample size makes rejection impossible, so it need not be tried.

At the last look, both errors are checked exactly. Every feasible final cutoff for a fixed prefix has identical EN₀. The incumbent starts at the filter threshold and decreases only on a verified feasible design. A common scale of 20¹¹⁶ compares results across different N. Conversion to a schedule's smaller scale rounds the incumbent upward so that no strict improvement is lost. The second program also skips schedules whose rounded-down filter bound already meets the incumbent. The final incumbents are strictly below the original thresholds, closing the search over both included and excluded schedules subject to the proof and implementation audit.

## Reproduce

Use GCC with C++17, 64-bit long, 128-bit integer support and GMP development headers. Keep assertions enabled. From this folder run

```bash
set -eu
d=$(mktemp -d)
python3 scripts/tail_en.py > "$d/tail_en.txt"
diff -u results/tail_en.txt "$d/tail_en.txt"
g++ -O3 -std=c++17 scripts/schedules.cpp -lgmpxx -lgmp -o "$d/schedules"
g++ -O3 -std=c++17 scripts/cutoffs.cpp -lgmpxx -lgmp -o "$d/cutoffs"
"$d/schedules" < results/multipliers.txt > "$d/retained.txt" 2> "$d/schedules.txt"
diff -u results/schedules.txt "$d/schedules.txt"
sha256sum "$d/retained.txt"
"$d/cutoffs" results/multipliers.txt < "$d/retained.txt" > "$d/cutoffs.txt"
diff -u results/cutoffs.txt "$d/cutoffs.txt"
```

The SHA-256 digest of the intermediate 8,611 schedules is `4bcfaeb1d412d5c67ce51e7af73f1820dd92ca1563c8748b5218976ae398e492`. Use the freshly generated list because the second program relies on the first for coverage.
