# Independent audit by fractional allocation of rejection probability

**2026-12-27.** [Code](scripts/frontier.py) · [Output](results/frontier.txt) · [Numerical model](README.md)

This check uses the five-stage deterministic model and transcribed designs in the progress log. It independently evaluates the arithmetic and the terminal exclusion. It does not verify the transcription against the published supplement or assume that the published and repository design classes coincide.

## How the terminal exclusion works

Fix a horizon N and imagine all responses were observed, even on paths stopped early. For a single cutoff r at time j we remove all paths with at most r successes among the first j trials. Among paths with k successes overall the remaining count is

    C(N,k) − sum over i=0,...,r of C(j,i) C(N−j,k−i).

Here C(a,b) is zero when b falls outside 0 through a. Relax every other restriction. Spend the allowed null rejection probability of 1/10 on the surviving paths in decreasing order of k, allowing fractional choices. This exactly maximizes attainable power in the relaxation. The alternative-to-null probability ratio increases strictly with k. Moving any positive null mass from a lower-ratio path to an unfilled higher-ratio path increases power. Within a count group all ratios are equal.

If the resulting power is below 9/10, that cutoff and all larger ones at the same time are impossible. Record the greatest cutoff not excluded at each j, or −1 if none survives. These maxima need not be jointly feasible. Applying them simultaneously at every time produces an event contained in the rejection event of any feasible test. Its null probability is 0.111278302602 for N=68 at p₀=.30, and 0.103596412059 for N=71 at p₀=.50. Both exceed 1/10. The same exclusions cover all shorter horizons by appending ignored outcomes. The calculation does not require selecting likelihood-ratio pivots or assuming five looks to obtain these lower bounds.

The listed witnesses at 69 and 72 attain the next integers. At either optimum, a proposed final cutoff also caps all earlier cutoffs by monotonicity. Taking the minimum of that cap and the per-time maxima rules out every final cutoff except 24 or 25 in the first case and 39, 40 or 41 in the second. Survival of a necessary test does not prove feasibility.

## Backward check

At each time and success count, track conditional rejection probability and conditional expected additional observations. At a futility stop both are zero. At the final time rejection is the indicator that the success count exceeds the last cutoff. Otherwise use the Bernoulli-weighted mean of the two successor values, adding one to the remaining observation count. All quantities are scaled by 20 raised to the number of remaining trials. Only reported decimal values are rounded. No feasibility decision uses a tolerance.

Both expected sizes under the null and alternative and both rejection probabilities were evaluated for the eight designs. Every null expectation improves in the four new comparisons. These numerical benchmarks do not establish global optimality of expected size.

Run with Python 3.10 or later. The optional second command verifies one additional design using cumulative cutoff/sample-size pairs.

```bash
python3 scripts/frontier.py
python3 scripts/frontier.py 0.30 6/27 10/37 15/50 19/59 25/69
```

## New restriction on the last cutoff

**Every feasible five-look design at the minimum terminal size must end with 25/69 or 41/72, respectively.** An interim cutoff equal to the terminal one would already decide the test at that earlier time, contradicting the exclusion of every shorter horizon. Repeated interim cutoffs impose only the earliest of the repeated constraints because cumulative successes cannot decrease.

For a fixed last cutoff, enumerate increasing sets of four smaller interim cutoffs. Move each to its earliest individually admissible time obtained from the frontier. This can only decrease the rejection event. If fewer than four distinct interim constraints were used, adding arbitrary distinct constraints from the eligible list also only decreases rejection. The smallest relaxed null probabilities over four-element sets are 0.112347441169 for terminal cutoff 24 at 69 and 0.117653711182 for terminal cutoff 39 at 72. These rule out both.

The remaining alternative, cutoff 40 at 72, needs a power check. Even using the earliest times, one to three distinct interim cutoffs give null rejection at least 0.101382896602. No interim constraints can only raise this probability. Of 91,390 sets of four cutoffs, 76 yield an earliest-time null probability at most 0.10.

For each of those sets, delay one time while keeping all others at their earliest. Once the null rejection exceeds 0.10, no feasible choice can use that or any later time for this cutoff. Delaying any other time only expands the rejection event. Apply the resulting upper limits to all four times simultaneously, allowing collisions and changes of order. At a collision keep the larger threshold. This relaxed event contains every feasible rejection event with those cutoffs. Its maximum power over the 76 sets was 0.894073004851, below 0.90. Hence 40 is impossible too.

The script enumerates the relaxed null probabilities using integer path weights. Start from terminal-only rejection and subtract paths removed for the first time at each interim look that would have rejected at the end. Every minimizing tuple is evaluated independently by the backward recursion. The exclusion is specific to fixed, deterministic, nondecreasing futility cutoffs and to these two horizons.
