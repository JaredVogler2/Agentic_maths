# A four-month sales pattern in Maryland

The [dated plan](FIELD_PLAN.md) asked if the exact sales pattern behind one policy comparison occurs in a public transaction summary. **Twelve of 7,422 eligible warehouse product codes** met it in the 2026 panel. The pattern is rare. For nine of those twelve codes a later sale was outside all three fitted values.

We subsequently asked what adding such an observation would do. At a lead time of two periods the cheaper of the two policies must switch for **every** possible nonnegative fifth value, including one already in the sample. This is an analytical result about refitting the empirical distribution. It has a [separate proof](FIFTH.md). The data illustrate the premise of the theorem. They do not measure inventory cost savings.

## What was fixed beforehand

The plan appeared in the public GitHub history on 1 January 2027, before retrieving the product histories. The project archive records the commit as
[ea7129e](https://github.com/JaredVogler2/Agentic_maths/blob/ea7129ee7ca49e3e83c040b051968c324f546981/portfolio/ai/inventory/FIELD_PLAN.md).
Before posting, we checked the catalog, row and item counts, the schema and two November 2026 records. This was an internal protocol. It did not undergo external registration. The four-month shape, two historical windows, eligibility rules, holding and shortage costs, leads and November check follow the plan. We had already seen the mathematical example that motivated the shape. The five-observation theorem and the software tests of joint convexity came **after** this check.

The source is Montgomery County, Maryland, [Warehouse and Retail Sales](https://data.montgomerycountymd.gov/d/v76h-r7br). The [catalog metadata](https://data.montgomerycountymd.gov/api/views/v76h-r7br) mark the data public domain and the last data update as 5 December 2026 UTC at retrieval. We use cases sold to licensees and cases sold at dispensaries, separately. Each history covers June through September. October is absent from the 2026 snapshot. We use November as a separate observation in both years. No missing month or missing item is treated as zero. A negative monthly sales figure disqualifies a history. Code is the unit even if item type changes.

## Counts

We start with each year's union of reported item codes in the four months. A complete code has a row in each month. There were no duplicates. Among complete codes we discard missing or invalid values, then negative ones, separately for each channel. All percentages below use the unrounded counts.

| Year and channel | Union | Incomplete | Invalid | Negative | Eligible | Constant |
|:---|---:|---:|---:|---:|---:|---:|
| 2026 warehouse | 16,326 | 8,891 | 0 | 13 | 7,422 | 2,001 |
| 2026 retail | 16,326 | 8,891 | 1 | 4 | 7,430 | 2,101 |
| 2019 warehouse | 17,595 | 9,255 | 0 | 27 | 8,313 | 1,872 |
| 2019 retail | 17,595 | 9,255 | 0 | 6 | 8,334 | 1,902 |

For a match the four decimal values, sorted as exact numbers, must equal
$$
 a,\ a+d,\ a+d,\ a+6d,\qquad a\ge0,\quad d>0.
$$
The first percentage is relative to all eligible codes. The second uses only varying eligible codes. The last column counts histories with $a=0$.

| Year and channel | Matches | All | Varying | Share of varying | Zero minimum |
|:---|---:|---:|---:|---:|---:|
| 2026 warehouse | 12 | 0.1617% | 5,421 | 0.2214% | 1 |
| 2026 retail | 3 | 0.0404% | 5,329 | 0.0563% | 0 |
| 2019 warehouse | 12 | 0.1444% | 6,441 | 0.1863% | 1 |
| 2019 retail | 2 | 0.0240% | 6,432 | 0.0311% | 1 |

Among eligible codes there were seven changes of reported type in each 2019 channel and none in the 2026 panels. No matched code changed type. The following table counts, among matches, those with a usable November observation and those whose November value differed from **every** value in their four-month window.

| Year and channel | Total $d$ | November observed | Outside support |
|:---|---:|---:|---:|
| 2026 warehouse | 12 | 12 | 9 |
| 2026 retail | 0.39 | 3 | 2 |
| 2019 warehouse | 13 | 10 | 8 |
| 2019 retail | 0.33 | 2 | 1 |

The panels can share products. They do not provide four independent samples. A code that fails the shape test can still exhibit a change of policy. This count is not a prevalence estimate of all changes of policy.

## What the four values imply under the fitted law

Each future month draws one of the four observed values with equal probability, counting repeats, independently over time. Use continuous orders, unit holding cost and penalty 2.5 per lost unit. On the benchmark with labels $0,1/2,1/2,3$ let the optimal projection cost minus the optimal constant-order cost be $\delta_L$. Multiplying by $2d$ multiplies all states, targets, forecasts, orders and costs by $2d$. Translating demands, targets and orders by $a$ leaves all carries unchanged. Until the first order arrives there is a transient extra cost of $2.5a$ per period. It vanishes in the average. The reverse comparison for targets below the shift is proved in [Lemma 16b](FIFTH.md).

In units of $d$, the fitted cost difference is therefore $2\delta_L$. The rational [price bounds](PRICE_TURNS.md) give the following outward rounded intervals.

| Delivery lead | Lower | Upper | Less expensive family |
|:---|---:|---:|:---|
| One period | $-0.028097$ | $-0.028040$ | Projected stock target |
| Two periods | $0.027954$ | $0.028574$ | Constant order |

The two-period comparison reverses when the model and both policies are refitted to five equally weighted observations. The one-period comparison keeps its sign. The theorem covers both possible directions of a surprise, including an arbitrarily large positive fifth value. It does not tell a planner how much weight a new observation deserves.

## Reproduction and interpretation

The [field extract](evidence/sales.csv.gz) has 118,899 rows across ten calendar months, with only the year, month, item code, type and two sales quantities. The [source ledger](evidence/sales_source.json) retains the monthly coverage table, exact API requests and digests. The [results](evidence/sales.json) give the qualifying codes and fractions. Run these offline from the study folder.

~~~sh
python -B scripts/sales.py
python -B scripts/sales_retest.py
~~~

The first calculation uses sorted rational numbers. It also checks 972 paired demand paths for translation and scaling, and 729 convexity inequalities on paired paths. The second calculation uses SQL on integer units of one hundred-thousandth of a case. Given minimum $a$ and maximum $z>a$ it counts exactly two entries $v$ with $6v=5a+z$ and independently verifies the sum and November membership.

To compare with an updated county release, run the [source check](scripts/sales_source.py) with an empty directory outside the archive.

~~~sh
python -B scripts/sales_source.py ../county-download
~~~

Reported sales may be censored by availability, adjusted for returns or shaped by reporting conventions. Four observations cannot establish stationarity, independence or a demand forecast. The county data do not identify unfilled requests, lead times, costs, fractional ordering or actual ordering decisions in this calculation. Out-of-sample operational evaluation would need that information and a comparison on future periods using only the information available at each placement.
