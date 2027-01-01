[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 15 · Inventory control

# When constant ordering beats every projection target in lost-sales inventory

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inventory/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

One fixed demand law favors constant orders over every projection target at every positive lead. Full adaptation improves on constant orders at a different exponential rate.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [General demand laws](general.pdf) · [Derivation](GENERAL.md) · [Record-time proof](records.pdf) · [Adaptive threshold data](evidence/true_rate.json)

## First questions for review

Check the finite-lead comparisons (5) and (8), the lattice projection (H4) in Theorem 6 and the clipping and return-block arguments of Theorem 6a.

## Study guide

A planner can ignore the state and order the same amount each period, or adjust orders to a fixed target for projected stock. In a one-period lost-sales example the best fixed target costs **2.07146% more** than the best constant order. The [paper](paper.md) proves the two optima, bounds sensitivity to small continuous perturbations, and gives a single additional example that works for **all positive integer lead times**.

Demand is 1, 2 or 6 with probabilities 1/6, 1/2 and 1/3. The unit holding cost is 31 and the lost-sales penalty is 61. The best projection target, 2.5, costs 266/3 per period. Constant orders of two cost about 86.86725. This compares two policy classes. Theorem 4 fixes demand at 1, 2 or 66 with probabilities 1/40, 1/40 and 19/20. The two unit costs are 25 and 1. The same order of two is strictly cheaper for every lead of at least one. Let $d$ be the difference in mean inventory between stationary operation and an empty start after that many arrivals. The optimized gap is at least $d/5$ and at most $d$. Its order is $\gamma^L/L^{3/2}$ with $\gamma$ about 0.0536263. A separate continuous family in Theorem 3 changes the law and costs with the lead.

**What does full adaptation buy?** Theorems 5 and 6 compare constant orders with all causal real-valued orders. For the 1, 2, 66 demand law every positive lead has a strict improvement smaller than $10^{-75L}$ in the stated cost units. Equation (K) shows why the projection penalty and improvement from adaptation can be on completely different scales. Theorem 5 gives a two-sided estimate at an exact integer inventory threshold. Theorem 6 extends that estimate throughout the strict interior of an order kink, where the cost ratio lies between the two one-sided marginal holding costs. This includes the original example with holding and lost-sales costs 31 and 61. It also covers a walk that returns to zero only after several steps.

**How general is the rate?** The [general-demand supplement](GENERAL.md) proves Theorem 6a. With nonnegative i.i.d. demand of finite mean, positive inventory growth possible and the same strict kink condition, the exponential base is determined by the drift and a single positive exponential moment equation. The supplement includes an unbounded nonlattice example. The more precise threshold estimate in (H) uses a bounded integer walk with maximum upward step one. Rates at smooth minima and the derivative endpoints remain open here.

The fastest review route is identity (2) in Theorem 1, then the independent polygon calculation. The sign at finite lead time is consistent with earlier asymptotic results. The [source ledger](SOURCES.md) describes the prior work and the limits of the search.

## Offline reproduction

Use standard-library Python 3.10 or later in this directory, without optimization.

```sh
python -B quickcheck.py
python -B replay.py
```

The [quick check](quickcheck.py) evaluates the invariant intervals, moment equations and exact constant-order bound. The [full replay](replay.py) compares ten groups with the [original output](evidence/results.json) and checks nine extensions below. The [replay log](evidence/replay.txt) contains all 19 groups. Expect PASS lines, including the three-transition minimum 2386/27 over 254 polygons and 12,624 pipeline histories.

- [Certificate checks](scripts/certificates.py) cover the general probability family, the two-moment recurrence, full short trees and the optimum constant order.
- [Polygon check](scripts/polygons.py) uses an independent demand-tree calculation. Two transitions fail to establish separation. Three suffice.
- [Pipeline checks](scripts/pipeline.py) compare chronological forecasts with suffix maxima and check the low-demand argument. The largest lead tests only the arithmetic bounds.
- [Stock potentials](scripts/potentials.py), [projection decisions](scripts/projection.py) and [rate calculation](scripts/rate.py) test Theorem 4 using exact recursions, reachable orders and a binomial sum for the walk.
- The [second proof](RECORDS.md) gives an independent lower bound via record times. Its [fixed-law checks](scripts/fixed.py) compare forward and backward calculations of the influence of old stock, run exact pathwise tests and verify the lead-uniform constants.
- The [second queue calculation](scripts/fixed_crosscheck.py) verifies [256 increments](evidence/fixed_crosscheck.json) and checks the large-step approximation numerically. The queue equivalent itself is prior work, credited to Janssen and van Leeuwaarden.
- [Adaptive threshold tests](scripts/true_rate.py) and [results](evidence/true_rate.json) include exact thresholds for 64 and 512 leads, 585 finite dynamic programs and 7,979 policy states. Using a stationary coefficient in place of a conditional coefficient fails a negative control.
- The [third walk](scripts/cop_rate_audit.py) and its [record](evidence/cop_rate_audit.json) include exact paired paths in the main replay. Run this script separately with NumPy 2.3.5 to also draw out the floating-point diagnostic to lead 16,384.
- [Tie weights](scripts/kink.py) and [record](evidence/kink.json) check the forward and reversed formulas and a finite-horizon comparison for real-valued orders.
- The [all-lead comparison](scripts/sandwich.py) and [fifteen rational bounds](evidence/sandwich.json) test the short-lead step in (K) by forward and backward recursions.
- [Varying slopes](scripts/moving.py) and [results](evidence/moving.json) check a time-dependent tangent comparison, the three-step return example and a third calculation of the short-lead bounds in (K).
- [Lattice checks](scripts/span.py) and [results](evidence/span.json) cover the polynomial identities and periodic projection in Theorem 6.
- [Return blocks](scripts/blocks.py) and [results](evidence/blocks.json) test cancellation for a law with no zero increment through lead 1,024.
- [General-demand checks](scripts/general.py) and [results](evidence/general.json) bracket both slopes for the nonlattice example. They also check expected clipping on geometric demand, including a cap that fails.

These are analytical examples for external review. All data are constructed in the scripts.

Optionally redraw the two and three-step lower bounds with [figure.py](scripts/figure.py) and the threshold curves with [thresholds.py](scripts/thresholds.py) using Matplotlib 3.10.8. The checks do not require plotting libraries.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
