# Stability of the four five-stage optima under a common error cap

[Problem](README.md) · [Enumeration proof](ENUMERATION.md) · [Exact breakpoints and schedules](results/stability.csv) · [Shorter horizons](results/shorter.txt)

**Sensitivity analysis for review · 27 December 2026.** Use class C as transcribed, deterministic five-look tests with early futility only, and p₁ = p₀ + .15. Change one quantity. Allow both the null rejection probability α and alternative nonrejection probability β to be at most δ. For a design x let q(x) = max(α,β). This single number determines feasibility at every δ.

## Stability windows containing .10

For each row the named incumbent remains optimal on **[L,U)**. Below L that schedule is infeasible. At U a strictly better schedule becomes feasible. Endpoints in this table are rounded. The [exact rational values](results/stability.csv) govern comparisons. Minimax means first minimizing the maximum size N and then EN₀, expected size under the null.

| Objective | p₀ | L | U | Incumbent EN₀ | EN₀ at first improvement |
|---|---:|---:|---:|---:|---:|
| Minimax, N = 69 | .30 | .099989978611 | .100071732552 | 47.737572 | 47.697468 |
| Minimax, N = 72 | .50 | .099985662887 | .100019642223 | 52.632747 | 52.630741 |
| Minimum EN₀ | .40 | .099672096891 | .100137948005 | 46.188981 | 46.177973 |
| Minimum EN₀ | .50 | .099952967156 | .100077866445 | 44.784245 | 44.752034 |

The .50 minimax comparison changes first. Its rival uses cumulative cutoffs and times 10/26, 18/39, 26/53, 33/63 and 41/72. The required increase in δ is only about 0.00001964. Reporting both errors to four decimal places can conceal a violation. All four improving rivals fail the original .10 threshold. This is a mathematical sensitivity benchmark, with no recommendation to modify a clinical error limit.

## Certifying the endpoints

1. **Shorter horizons.** The [integer check](scripts/shorter.cjs) repeats the [fractional allocation bound](FRONTIER.md) at δ = 501/5000 = .1002. It allocates fractional null mass in decreasing order of terminal success count after imposing each single cutoff in turn. Simultaneously imposing all largest individually admissible cutoffs gives a rejection event contained in that of every feasible test. Its null probability is about .10722233 at N = 68 and .10062760 at N = 71. Both exceed .1002. Padding with ignored outcomes also excludes every earlier horizon. This suffices throughout the displayed intervals.
2. **Finite search.** Run the [fixed-point filter](scripts/range.cpp) at .1002 using the original [response-dependent lower bounds](ENUMERATION.md), replacing the allowed penalty by (U₀+V₀)δ for nonnegative search multipliers U₀,V₀. The cap is the integer 10020000 in units of 10⁻⁸. The error comparisons and the rescaled cost comparison use 128-bit products. Their maximum sizes are bounded by 2⁶⁴·10⁸ and 2⁴²·(100·2³¹+10100000·2000000), respectively. The previous downward-rounding arguments are unchanged. Every EN₀ filter threshold is strictly above its incumbent.
3. **Longer horizons.** For the free-horizon rows the [tail argument](EN0.md) subtracts 180δ. Increasing δ from .10 to .1002 lowers the bound by .036. The resulting bounds still exceed 47.6928 at N ≥ 116 for .40 and 46.1832 at N ≥ 114 for .50. Both exceed the incumbents. The proof uses at most four interim looks before a fixed final decision.
4. **Ranking.** The [driver](scripts/stability.py) evaluates every retained design by exact cohort convolution and compares the result with a backward recursion. The searches leave 17, 83, 2 and 3 designs respectively after the exact cap and cost tests. Let L be q of the incumbent. Minimize q over all strictly cheaper survivors to obtain U, breaking a tie by EN₀. Every cheaper feasible competitor for δ ≤ .1002 had to survive that run, so no earlier change is possible. This argument concerns the stated schedule's optimality. It does not require uniqueness at other values of δ.

In the CSV, p0_twentieths is 20p₀. Search end is the tested minimax horizon or the last enumerated horizon for a free row. Survivors is the count for that row, repeated for both schedules. The independent [exact schedule evaluator](scripts/endpoints.cjs) checks the probabilities, costs and strict inequalities for all eight designs. Its schedule names and survivor counts come from the sweep and do not themselves establish coverage.

## Reproduce

Use G++ 14 with C++17, Python 3.12 with assertions enabled and Node.js with BigInt. Run in this directory.

```bash
set -euo pipefail
d=$(mktemp -d)
g++ -O3 -std=c++17 scripts/range.cpp -o "$d/search"
python3 scripts/stability.py "$d/search" results/multipliers.txt | diff -u results/stability.csv -
node scripts/endpoints.cjs | diff -u results/stability.csv -
node scripts/shorter.cjs | diff -u results/shorter.txt -
```

The sweep and independent arithmetic checks ran internally. The workspace went offline after the sweep. The replay driver was reconstructed from the executed search and simplified to emit the independently calculated CSV. A fresh end-to-end replay of this packaged driver remains pending. The original supplementary material and the pruning proof also need outside review.
