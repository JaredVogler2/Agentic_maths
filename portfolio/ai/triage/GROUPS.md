# A second verification of the linked limits

The [linked analysis](LINKED.md) uses a suffix recursion to bound the total misses. This [second checker](scripts/linked_groups.py) reads the same relative ranks, witness lists and price certificates with no imports from the first checker. It uses a different enumeration and different exponential bounds. It establishes a stronger tolerance on this data.

**Result.** For all retained forecasts within $0.00005$ cycles of their stored centers, the sharp totals remain **11–401**, **27–101** and **27–99** even if each predictor's RMSE and mean $A_{13,10}$ score on each cohort may increase over its observed value by up to **0.01**. The observed values are recomputed at the chosen forecasts. The three regimes are score ceilings, additional urgent counts by each predictor's quartiles, and additional complete life histograms by each predictor's quartiles. Thus allowing ties or improvements when scores are shown to two decimals gives the same sets. This does not establish a largest possible tolerance or concern equality of the displayed numbers.

## Different numerical bounds

Use half-ticks of $1/20000$ cycles. If $Q$ is the sum of squared center errors in half-ticks, the RMSE at the retained forecasts differs from its center value by at most one half-tick by the Euclidean triangle inequality. Thus the sum-of-squares cap allowing a further 200 half-ticks of RMSE is bounded above by $Q+402\sqrt{nQ}+201^2 n$ in these units. A lower bound for the observed sum is $Q-2\sqrt{nQ}+n$ since $Q>n$ on the data. Use an upper integer square-root bound in both comparisons.

Multiply or divide one plus the observed mean exponential loss by $\exp(1/200000)$ to bound the change from center values. For a proposed assignment the checker sums worst endpoint losses for attainment, and uses losses after moving towards the label as far as possible for exclusion. For exponent $x$, reduce to $z=x/64\le1/2$. Write $H_j=\sum_{i\ge0}z^i j!/(j+i)!$. Then $H_0=e^z$ and $H_{j-1}=1+(z/j)H_j$. Starting from $1\le H_{24}\le2$ and rounding outward at scale $10^{24}$, iterate to $H_0$ and square six times. This uses no floating-point loss comparisons.

For the unbinned lower endpoint, take the sum of the smallest $r$ row miss multiplicities, where $r$ is the number of urgent lives. With urgent-count margins, charge for each reported margin and take the $r$ largest remaining signed row returns. For full histograms retain the row and histogram prices, then replace each label price by the maximum residual over rows. These tests recover the five endpoints per cohort that require no score restrictions for exclusion.

## Grouping by how many services miss a row

Use the necessary inequality $\sum_{i\in S}a_i\le C$ from the first set of nonnegative score weights and label prices in the linked analysis. Partition rows into six groups according to the number $j=0,\ldots,5$ of predictors omitting that row. For a putative urgent set $S$ write $h_j$ for its count in group $j$. Enumerate all vectors with $0\le h_j\le n_j$, $\sum_jh_j=r$ and $\sum_j j h_j$ above the witnessed maximum. Here $n_j$ is the group size. The least possible left side at fixed counts is obtained by taking the $h_j$ smallest prices in each group. Discard the vector if that sum exceeds $C$.

For the remaining vectors enumerate the choices in increasing price order within a group. When $k$ choices remain in a sorted suffix and the next choice skips some entries, the least possible increase in price is the sum of the first $k$ entries of the shorter suffix minus the first $k$ entries of the original suffix. This increases weakly with the number skipped. Deduct it from the remaining slack. At a leaf the deductions telescope to the exact increase over the cheapest vector. This enumerates every surviving subset without any recursion on a target miss count.

Check each survivor against the additional score weights and label prices. For a remaining subset, test one predictor at a time. The loss minimized over the half-tick neighborhood is convex in the centered error. It is the original loss shifted toward zero on the two outer pieces and is flat at zero in the middle. At fixed urgency, sorting labels within each of the two classes therefore minimizes this lower bound for that predictor. If even this minimum exceeds a cap, the subset is impossible.

| Cohort | Count vectors above peak | Surviving vectors | Surviving subsets | Removed by extra prices | Removed by sorting |
| :-- | --: | --: | --: | --: | --: |
| FD001 | 15 | 3 | 52 | 52 | 0 |
| FD002 | 25,137 | 3 | 2,891 | 2,884 | 7 |
| FD003 | 23 | 1 | 14 | 14 | 0 |
| FD004 | 1,015 | 0 | 0 | 0 | 0 |

The seven final exclusions all use the exponential loss of the functional MLP. The smallest certified sum above its relaxed cap is greater than 47.45, before dividing by cohort size. Across the 33 assignment lists all 330 proposed score comparisons improve strictly, even taking worst endpoints against conservative lower bounds on the observed scores. The smallest gap across observed selection and quartile boundaries is 62 half-ticks. A bit-set convolution of the witnessed totals has no empty positions between the combined endpoints. The [record](evidence/linked_groups.json) provides counts and integer margins. To reproduce it run the following from the study directory.

~~~sh
python3 -B scripts/linked_groups.py
~~~

## Row linkage and source-level check

The panel joins test rows by **position within cohort**. The prediction files carry the split, capped truth, forecast and regime. They lack an engine identifier. The [source archive](https://doi.org/10.5281/zenodo.21330745) supports this interpretation. In the archived code, *src/data/windowing.py* takes the final test window from each unit in unit order. *src/data/prepare.py* and *scripts/04_run_conformal.py* pass the aligned test arrays through to prediction. *scripts/04d_run_mondrian.py* writes the test truth, predictions and regimes in that order. This is evidence about the documented pipeline. The audit does not rule out a change of row order that preserves all recorded labels and regimes.

The [optional check](scripts/linked_native_audit.py) verifies both archive hashes from the [source notes](SOURCES.md), opens the 20 base prediction files with PyArrow and executes no code from either archive. In each cohort the target sequence in each stream matches the capped NASA sequence. Regimes agree position by position across all five predictors. The numbers of distinct (truth, regime) pairs are 64, 175, 59 and 164, and the largest repeated groups have 11, 13, 15 and 19 members. Matching the two fields alone cannot identify the engines.

The script checks all 3,535 forecasts against stored centers, relative ranks, quartile reports and center score budgets. The largest observed deviation from a stored center is exactly half a tick. The original missed counts are 0, 33, 0 and 19. Applying the 33 witness assignments directly at original floating-point inputs gives 330 strict improvements. The smallest improvements are approximately 0.03285 in RMSE and 0.01661 in mean exponential loss. These [numerical diagnostics](evidence/linked_native_audit.json) use 65-digit decimal arithmetic. The uniform proof above uses integer enclosures. With PyArrow available, run

~~~sh
python3 -B scripts/linked_native_audit.py evidence \
  /path/to/CMAPSSData.zip /path/to/zenodo_upload_package.zip
~~~
