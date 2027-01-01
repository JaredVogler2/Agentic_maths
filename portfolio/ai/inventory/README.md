[All ten studies in this series](https://github.com/JaredVogler2/Agentic_maths/tree/main/portfolio/ai) · Study 15 · Inventory control

# When constant ordering beats every projection target in lost-sales inventory

**[Read the paper](paper.pdf) · [One-page validation](validation.pdf) · [Download the study](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inventory/study.zip)**

*Jared Vogler research program · AI-assisted working paper · 1 January 2027*

A fifth uncensored observation can raise average deployed cost by over 5% after refitting in a binary-demand example. In a separate sales-only model finer order sizes reduce the price of learning, with a plateau from sevenths through twenty-ninths in a six-period experiment.

[Reproducibility guide](validation.md) · [Source ledger](SOURCES.md) · [AI disclosure](AI_USE.md) · [Fine order grids](finer.pdf) · [Sample-count adjustment](phase_rule.pdf) · [Demand margin](margin.pdf) · [Average discard](price_of_smoothing.pdf) · [Six-period example](lots.pdf) · [Learning from sales](grid.pdf) · [Stopping](stopping.pdf) · [Tests](grid_checks.pdf) · [Related work](grid_sources.pdf)

**Order size and observed demand** · [Fixed grids](feedback.pdf) · [One-period frontier](one_grid.pdf) · [Joint limits](joint_grid.pdf) · [Successive limits](refinement.pdf) · [Checks](feedback_tests.pdf) · [Literature](feedback_sources.pdf)

**Training on demand records** · [Sample size](sample.pdf) · [Second derivation](sample_audit.pdf) · [Large samples](size.pdf) · [Binary demand](binary.pdf) · [Three targets](TARGETS.md)

**When a new record changes the policy** · [Any fifth value](fifth.pdf) · [Threshold](fifth_price.pdf) · [Service after fitting](fifth_service.pdf) · [Warehouse check](sales.pdf) · [Protocol](FIELD_PLAN.md)

**Other policy comparisons** · [Prices and leads](price_turns.pdf) · [Windows](position.pdf) · [Reoptimized benchmark](revisit.pdf)

**Forecasts** · [Sensitivity](robust.pdf) · [Learning](learning.pdf) · [Minimax control](minimax.pdf) · [Related work](ROBUST_SOURCES.md) · [Fixed forecast](forecast.pdf)

**Long leads** · [Continuous demand](smooth.pdf) · [General demand](general.pdf) · [Record times](records.pdf) · [Bounded increments](bounded.pdf) · [Projection rate](variation.pdf) · [Checks](variation_tests.pdf) · [Mixture](hyper.pdf) · [Sums](ifr.pdf) · [Smooth reversal](allleads.pdf) · [Tail comparisons](tail.pdf)

## First questions for review

Check the forecast transition with two distinct laws. Test the claim for every fixed target and review the sharp penalty boundary between 2.4836 and 2.4848.

## Study guide

## Where to begin

For a short technical review, choose one of these questions. Each row separates what the manager can observe from what the analyst evaluates. All examples have positive replenishment delay.

| Question | Information available | First result to check |
|---|---|---|
| Can smaller orders pay for themselves by revealing demand? | Sales during operation. Demand above stock is hidden. | [Six-period example](LOTS.md), then [large horizons](GRID.md) and [integer orders](STOPPING.md). |
| Can refitting raise cost on average? | All training demands, with the rule fixed during operation. | [Exact curves for four and five observations](SAMPLE.md) and an [independent reconstruction](SAMPLE_AUDIT.md). See also [large samples](SIZE.md). |
| How many demand values can reverse the ordering of two policies? | The demand law is known. | [Two demand values](BINARY.md), [three explicit target choices](TARGETS.md) and the [three-value reversal](paper.md). |

**Two refinements.** When the fitting rule may depend on the sample count, a [lottery between at most two training sizes](PHASE_RULE.md) can eliminate eventual increases in expected excess cost even at an irrational threshold. The [strict-margin rule](MARGIN.md) and [price of a small average discard](PRICE_OF_SMOOTHING.md) treat a different restriction. In the separate censored-demand model, [rare overflow](FINER.md) changes the leading premium at very fine order precision. Exact sales and the absence of a hard stock cap matter.

**The cost of coarse orders.** In a six-period experiment with unit holding and shortage costs, daily demand is zero or one. Its unknown probability of one is either 1/3 or 2/3. With a one-period lead and only sales visible, integer orders incur **20.53% more minimax regret** than the real-order infimum. This is a relative difference in regret. Under subdivision into sevenths through twenty-ninths of a unit the regret stays exactly the same. It falls again at thirtieths. A common rounding argument proves that on integer demands a smaller grid spacing cannot hurt here even when the grids are not nested. See the [tests](GRID_CHECKS.md) and [prior work](GRID_SOURCES.md).

**How quickly does this information gap close?** For a shrinking neighborhood of a binary-demand decision threshold, compare the best worst-case regret from observing sales to the corresponding value with all demand observed. At any fixed positive lead, the extra regret per period has order $\log(g)/(g\sqrt N)$ as both the total number of dates $N$ and subdivisions per unit $g$ grow, with $g=o(\sqrt N\log N)$ and a limiting training share below one. [The joint calculation](JOINT_GRID.md) gives the constant. Its [independent derivation in successive limits](REFINEMENT.md) follows the [fixed-grid proof](FEEDBACK.md). At lead one the set of feasible information and exposure pairs has [exactly $2g$ vertices](ONE_GRID.md) for $g\ge2$. See [finite tests](FEEDBACK_TESTS.md) and [prior work](FEEDBACK_SOURCES.md).

**Using one more observation.** With a one-period lead, fit a projection policy to independent uncensored binary demands. Average over all training histories. For unit demand probability 0.75 and holding cost one, increasing the sample from four to five raises mean cost in service by **6.31%** at lost-unit penalty 5.05. The same change lowers it by **16.42%** at penalty 9. These prices were chosen after exploration. [Theorem 20](SAMPLE.md) gives whole intervals, with independent checks of the polynomial signs. At any fixed lead a separate low-demand regime exhibits both increases and decreases at arbitrarily large sample sizes. There the magnitudes become exponentially small.

**Minimum support.** At lead one, a fixed stock projection strictly improves both carry and service on every nontrivial stable constant rate matched by mean stock under two-point independent demand. Consequently three values are necessary and sufficient for the optimized constant order to win strictly in this model. [Theorem 19](BINARY.md) gives the argument for every positive price ratio.

## Three questions to start with

- **Can one observation force a different choice of policy?** Read [the fifth observation](FIFTH.md) and [the check of reported sales](SALES.md) first. At a two-period lead the policy choice reverses for any fifth value after a particular four-value history. In the 2026 Maryland warehouse panel 12 of 7,422 eligible codes met the premise. A [dated plan](FIELD_PLAN.md) preceded the sales calculation. The new theorem followed it.
- **How quickly does the value of adaptation disappear?** See the [continuous-demand proof](SMOOTH.md) for the exponential example motivated by Xin and Goldberg. See [the paper](paper.md) for discrete order thresholds.
- **How much can a fitted policy lose under a different demand law?** The [sensitivity bound](ROBUST.md) covers optimally selected policies and deployed policies. [A finite learning procedure](LEARNING.md) handles real stock levels. A [minimax example](MINIMAX.md) separates a scalar forecast rule from adaptive decisions. The [related literature](ROBUST_SOURCES.md) includes current working papers.

These are related research directions. An article could focus on one question and cite the shared arguments in the others.

### What happens if we use the refitted policy?

Start with four draws 0, 1, 1, 6 in any order, two periods of lead time, and costs 1 and 2.5. Under the equally weighted empirical model, a fifth observation of **any** size reverses the preferred policy. [Theorem 17](FIFTH_PRICE.md) identifies 2 as the unique fifth value least favorable to the switch for penalties from 2.48 through 2.50. The price threshold for a strict switch for every fifth value lies between 2.4836 and 2.4848.

[Theorem 18](FIFTH_SERVICE.md) asks what happens on new demand. Suppose the true probabilities on 0, 1 and 6 are 1/4, 1/2 and 1/4. Conditional on the four starting counts above, every fifth draw leads to a higher long-run cost in service. Even an oracle retuning the new projection target cannot change the sign while keeping the new forecast law. The conditional average increase for policies optimized under the new five-observation empirical fit exceeds **5%** of the original constant-order cost.

This is a constructed comparison for a specified event of probability 3/16. It gives no unconditional comparison between four and five observations and no estimate of an actual warehouse cost. These two results are exploratory follow-ups to the sales screen.

## The original comparison

A planner can ignore the state and order the same amount each period, or adjust orders to a fixed target for projected stock. In a one-period lost-sales example the best fixed target costs **2.07146% more** than the best constant order. The [paper](paper.md) proves the two optima, bounds sensitivity to small continuous perturbations, and gives a single additional example that works for **all positive integer lead times**.

Demand is 1, 2 or 6 with probabilities 1/6, 1/2 and 1/3. The unit holding cost is 31 and the lost-sales penalty is 61. The best projection target, 2.5, costs 266/3 per period. Constant orders of two cost about 86.86725. This compares two policy classes. Theorem 4 fixes demand at 1, 2 or 66 with probabilities 1/40, 1/40 and 19/20. The two unit costs are 25 and 1. The same order of two is strictly cheaper for every lead of at least one. Let $d$ be the difference in mean inventory between stationary operation and an empty start after that many arrivals. The optimized gap is at least $d/5$ and at most $d$. Its order is $\gamma^L/L^{3/2}$ with $\gamma$ about 0.0536263. A separate continuous family in Theorem 3 changes the law and costs with the lead.

**What does full adaptation buy?** Theorems 5 and 6 compare constant orders with all causal real-valued orders. For the 1, 2, 66 demand law every positive lead has a strict improvement smaller than $10^{-75L}$ in the stated cost units. Equation (K) shows why the projection penalty and improvement from adaptation can be on completely different scales. Theorem 5 gives a two-sided estimate at an exact integer inventory threshold. Theorem 6 extends that estimate throughout the strict interior of an order kink, where the cost ratio lies between the two one-sided marginal holding costs. This includes the original example with holding and lost-sales costs 31 and 61. It also covers a walk that returns to zero only after several steps.

**How general is the rate?** The [general-demand supplement](GENERAL.md) proves Theorem 6a. With nonnegative i.i.d. demand of finite mean, positive inventory growth possible and the same strict kink condition, the exponential base is determined by the drift and a single positive exponential moment equation. The supplement includes an unbounded nonlattice example. The [bounded-demand supplement](BOUNDED.md) proves Theorems 6b and 6c. For bounded demand, write $b_L$ for the exact forecast threshold and $s_L=\sqrt{\log L/L}$. The adaptive gain has order $e^{-\xi b_L}s_L$ exactly when all inventory increments are multiples of a common positive unit. Otherwise it is smaller on this scale. The supplement proves an additional factor $1/\log L$ for a three-point law with an irrational step and $s_L^{1/\beta}$ for a mixed family with near-zero mass of order $z^\beta$. Orders may be any nonnegative real quantities. Rates at derivative endpoints remain open here.

**What if demand has a density?** The [continuous-demand proof](SMOOTH.md) addresses the rate question of Xin and Goldberg (2016, p. 1561) for bounded densities bounded away from zero near a positive interior constant optimum. Theorem 7 gives a smaller exponential base than the one in their upper bound. For mean-one exponential demand and penalty-to-holding ratio $3/2$, constant orders of $1/2$ have excess cost of order $(e/4)^L L^{-3}$. A feasible policy reduces an order slightly when current inventory predicts an unusually long surplus. The proof includes three different powers of the lead time. It does not require the policy to observe unmet demand.

**Which policy should win?** A [fully supported smooth example](ALLLEADS.md) favors constant orders over every target at every positive lead. It uses three very narrow peaks. A [separate comparison](TAIL.md) studies demand that is uniform up to one with probability one half and otherwise has an exponential excess over one. Changing the tail mean and adjusting the penalty to preserve the best constant order gives both directions. For sufficiently large tail means every target loses, while a mean-one excess favors projection.

The [projection argument](VARIATION.md) gives the sharp order of squared changes from constant ordering even with atoms and only a finite first moment. It includes a performance guarantee for the one-step policy improvement. See also the [numeric checks](VARIATION_TESTS.md). Yuan, Guan and Jiang (2026) prove general exponential bounds at this same moment level for matched policies. Their Section 6 supplies the law, costs and three targets for [Theorem 13](REVISIT.md). There we ask what changes if both policies are optimized. The [recalculation](scripts/revisit.py) checks the [rational bounds](evidence/revisit.json) without any simulated paths.

**Two review routes**

1. For the finite-lead comparison start with Theorems 1 and 4. Then check the shifted mean identity (T8) and bounds (T13)–(T14) in the [tail analysis](TAIL.md). The smooth example in Theorem 9 provides an independent construction of the sign, subject to the shared estimates in Theorems 7–8.
2. For the rate question, read the [continuous-demand argument](SMOOTH.md) first. Verify the two-period residual bound (S6) and the three survival regimes. Theorems 6a–6c cover a different setting with a kink. The [projection argument](VARIATION.md) shares the two-walk estimates. These routes overlap and are not independent replications.

The fastest review route is identity (2) in Theorem 1, then the independent polygon calculation. The sign at finite lead time is consistent with earlier asymptotic results. The [source ledger](SOURCES.md) describes the prior work and the limits of the search.

## Offline reproduction

Use standard-library Python 3.10 or later in this directory, without optimization.

```sh
python -B quickcheck.py
python -B replay.py
```

The [quick check](quickcheck.py) evaluates the invariant intervals, moment equations and exact constant-order bound. The [full replay](replay.py) compares the original groups with their [stored results](evidence/results.json) and checks the later extensions. The [replay transcript](evidence/replay.txt) lists each comparison. Allow about 20 minutes on a shared CPU, depending on load. Expect PASS lines, including the three-transition minimum 2386/27 over 254 polygons and 12,624 pipeline histories.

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
- [Bounded-demand checks](scripts/bounded.py) and [results](evidence/bounded.json) test 480,544 suffix paths, interval enclosures for a nonlattice example, and the credit timing and polynomial identities.
- A [reversed killed walk](scripts/bounded_retest.py) and its [record](evidence/bounded_retest.json) independently recover all 1,024 thresholds on a walk with upward jumps of three and five. The reduction check detects 18,557 times strict positivity alone overstates savings on the irrational example.
- [Excursion tests](scripts/excursions.py) and [results](evidence/excursions.json) examine 7,203 order windows, 57,624 terminal comparisons and nine mixed laws. They include deliberate omissions of the reset and preceding return terms.
- The [continuous-demand checks](scripts/smooth.py) and [results](evidence/smooth.json) compare 3,520 coefficients of survival probabilities by two rational methods and test the reset bound on 2,993 inputs. The optional [long-lead quadrature](scripts/survival.py) uses NumPy 2.3.5 to reproduce the [two-copy transform](evidence/survival.json) at leads through 1,024.

- [Projection adjustment checks](VARIATION_TESTS.md) compare conditional identities and numerical estimates for Theorem 8. The main replay includes the lattice checks, infinite-variance calculation and 145- versus 172-digit exponential calculation. Nonquadratic numerical optimization and path simulations are optional.
- [Smooth reversal audit](scripts/allleads.py) and [results](evidence/allleads.json) check rational bounds, weighted placement estimates and reset comparisons from Theorem 9.
- [Tail identities](scripts/tail.py) and [shifted-target checks](scripts/reversal.py) test the two signs in Theorem 10. See [the moment record](evidence/tail.json) and [the reversal record](evidence/reversal.json).

The analytical examples use constructed demand laws. The check of reported sales uses a public-domain extract. The offline replay also repeats the sales screen, verifies the fifth-observation inequalities by two calculations, and checks the robust control examples. Upstream retrieval is optional and separate. See [the sales source instructions](SALES.md).

Optionally redraw the two and three-step lower bounds with [figure.py](scripts/figure.py) and the threshold curves with [thresholds.py](scripts/thresholds.py) using Matplotlib 3.10.8. The checks do not require plotting libraries.

## Opposite comparisons at every positive lead

For a smooth decreasing density with integer prices see the [two-exponential mixture](HYPER.md), including the [exact price check](scripts/hyper_price.py) and [output](evidence/hyper_price.json). For dominance on a different family see the [sum of two exponentials](IFR.md). The [mixture audit](scripts/hyper.py) and [sum audit](scripts/ifr.py) are in the standard library replay. The [lead-one numerical estimate](scripts/phase_numeric.py) is a separate floating-point exercise using NumPy 2.3.5 and SciPy 1.17.0. See the [stored values](evidence/phase_numeric.json). An analytical sign need not imply an operationally material difference.

## Optimizing a recent benchmark and keeping the forecast fixed

- [Two price crossings](PRICE_TURNS.md). Compare leads one and two on the demand law in Yuan, Guan and Jiang, Section 6. Check the [cost certificates](scripts/price_turns.py), [second verification by vertex and ray evaluations](scripts/price_audit.py) and [lead-one endpoint calculation](scripts/kink_prices.py). The two-graph comparison at penalty 2.5 is an accessible first test.
- [Initialization, sample paths and rounding](POSITION.md). A uniform estimate in the initial state supports the lead-two argument and gives a way to tune a target on one path. Check the [pathwise examples](scripts/position_check.py).
- [A fitted model in a different demand environment](FORECAST.md). A 1% sustained overforecast of unit demand at a twelve-period lead can leave mean carry 0.13 units above prediction. The [exact checks](scripts/forecast.py) compare costs with the forecast decomposition and keep a dependent-demand control.

## Editable materials

[Manuscript](paper.md) · [LaTeX source](paper.tex) · [Citation](CITATION.cff) · [Integrity manifest](SHA256SUMS)
