# How much can the common error cap rise before the horizon proof fails?

[Problem](../../../09-five-stage-designs/README.md) · [Original cutoff argument](../../../09-five-stage-designs/FRONTIER.md) · [Exact code](scripts/limits.py) · [Rational endpoints](results/limits.txt)

**27 December 2026 · Proof for review.** Require both the null rejection probability α and alternative nonrejection probability β to be at most δ. In the two minimax rows, the minimum maximum sample sizes remain 69 and 72 on the entire interval **0.10 ≤ δ ≤ 0.10023**. The [existing feasible schedules](../../../09-five-stage-designs/README.md#progress-log) prove attainability there. Their tie-breaking expected sample sizes may change sooner.

## Exclusion and its precise limits

The following are the first values of δ at which the simultaneous single-cutoff argument ceases to exclude the smaller horizon. Every δ strictly below the indicated exact endpoint excludes that horizon and all shorter ones. The endpoint belongs to the relaxation. Feasibility of an actual design there remains undecided by this argument.

| Null p₀ | Horizon N ruled out | Exclusive endpoint, rounded | Cutoff change at endpoint | Lower bound on α just below | Lower bound on α at endpoint |
|---|---:|---:|---|---:|---:|
| .30 | 68 | .100836947895140 | At 55, 17 → 18 | .100920201996635 | .100572622330249 |
| .50 | 71 | .100231152817097 | At 64, 34 → 35 | .100316312238728 | .099675163079050 |

The alternative success probability is p₀ + .15. Use the [exact fractions](results/limits.txt) for endpoint comparisons. The exclusions apply to any number of fixed deterministic futility cutoffs, with rejection only at the end. A shorter test can be represented at N by keeping all of its constraints and ignoring trailing responses. It suffices to allow a disabled cutoff of −1 at every unused time. The argument allows any sequence of such cutoffs, regardless of the restrictions on their increments.

## Calculate the least cap for a single constraint

Pad the binary response paths to length N. For one time j and cutoff r, a rejection requires more than r successes by j. Among paths with k total successes the available count is

    mₖ = binom(N,k) − ∑ᵢ₌₀ʳ binom(j,i) binom(N−j,k−i).

Take a binomial coefficient outside its range as zero. Put p = 20p₀, D = 20ᴺ. An individual path in group k has null and alternative masses xₖ/D and yₖ/D with

    xₖ = pᵏ (20−p)ᴺ⁻ᵏ
    yₖ = (p+3)ᵏ (17−p)ᴺ⁻ᵏ.

Relax all other restrictions and permit fractional rejection on the available paths. For a fixed null budget, allocating rejection from largest k down maximizes power. Indeed yₖ/xₖ increases strictly, so any mass spent at a lower ratio while a higher ratio has room can be exchanged for more power.

Let a and b be the accumulated null and alternative numerators for the groups already included. While adding paths in this order, α increases and β decreases. Their maximum is minimized where they meet, or at exhaustion if they never meet. At the first group satisfying a+b+mₖ(xₖ+yₖ) ≥ D, take (D−a−b)/(xₖ+yₖ) paths from the group, allowing a fractional last path. The minimum common cap is therefore

    τ(j,r) = [a(xₖ+yₖ) + xₖ(D−a−b)] / [D(xₖ+yₖ)].

If the groups are exhausted without crossing, τ(j,r) = (D−b)/D. The same calculation on all paths gives the unrestricted minimum. All arithmetic in these decisions uses integers or rational numbers.

## Turn the single-cutoff limits into a horizon certificate

Each τ(j,r) is nondecreasing in r because increasing r removes paths. For each j choose the greatest r with τ(j,r) ≤ δ, using −1 if the list is empty. Any feasible schedule has cutoff at most this large at j. Consequently every path passing **all** of these largest cutoffs must also pass every cutoff of any feasible schedule. Let A(δ) be the null probability of that intersection. If A(δ) > δ, feasibility is impossible.

As δ rises, A is a nonincreasing step function. It can change only at a τ value. The program searches the sorted values and then verifies the jump directly. At the claimed endpoint e, use strict comparisons τ < e to obtain the cutoffs just below e. Their simultaneous null probability exceeds e. This excludes every δ < e by monotonicity. With τ ≤ e the probability falls below e. Together with the unrestricted minimum being below e, this proves the precise limit of this exclusion test. It also identifies the one newly admissible cutoff responsible for each change.

The program counts surviving paths forward by number of successes, clearing entries stopped by each cutoff. A second calculation evaluates the conditional rejection probability backward under the null. Both give identical rational results on either side of each jump. Neither tests the source transcription or the optimal expected sample size.

## Reproduce

From this supplement folder use Python 3.10 or later with assertions enabled.

```bash
set -eo pipefail
python3 scripts/limits.py | diff -u results/limits.txt -
```
