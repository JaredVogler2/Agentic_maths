# A check on reported warehouse sales

**Study 15 · External data plan · 1 January 2027**

The [price comparison](PRICE_TURNS.md) is complete on the three-point law in the literature. The question here is narrower. Does its exact shape occur in a recent, public transaction summary without rounding or binning the reported values?

We inspected the [Montgomery County, Maryland, catalog entry](https://data.montgomerycountymd.gov/api/views/v76h-r7br), monthly row counts and counts of distinct item codes. The metadata list the dataset as public domain. Its update timestamp is 5 December 2026 UTC. We also saw two individual November 2026 rows when checking the schema. An attempt to download the standard bulk CSV returned HTTP 410. At this point we have not retrieved or screened product sales in the proposed four-month windows. We will post this plan before doing so. This is a dated project protocol, without external registration. Other datasets and data portals were considered.

## Primary calculation

Use the county's [Warehouse and Retail Sales](https://data.montgomerycountymd.gov/d/v76h-r7br) dataset, identifier v76h-r7br, in the public open-data API. The contiguous four-month period present in 2026 is **June through September**. October is absent in the data seen today. Do not insert any zeros for absent months or for missing product rows.

The primary variable is cases sold to licensees, field whs_sales. Use every item code across all categories. Start with the union over the four months, then require exactly one observation in each month and four finite, nonnegative sales. Count exclusions and constant series. Treat reported decimal values as exact for the test. Report changes of item type separately. Use the code as the key even if a description or category changes.

Sort the four observations. The primary quantity is the number of eligible codes with the exact shape
$$
 (a,\ a+d,\ a+d,\ a+6d), \qquad d>0 .
$$
Report its fraction of all eligible codes and of nonconstant eligible codes. Report zero if none qualify. Report both the count with $a=0$ and the total scale $\sum d$ among all matches. No nearest match may substitute for an exact one.

If each of the four numbers is given probability one quarter, repeated values included, this is a positive affine transformation of the law with values $0,1/2,3$ and probabilities $1/4,1/2,1/4$. Check analytically and computationally how the empty start, orders, projected stock and costs transform under the shift and scale. Check the predicted direction at shortage penalty 2.5 versus unit holding cost for delivery leads one and two. Do not claim that any other sales shape lacks this property.

## Secondary calculations

- Repeat using cases sold by the dispensaries, field rtl_sales. Repeat both variables for the same months of 2019, the earlier year with January through November available. Analyze the years and channels separately. Code reuse is not evidence of independent replication.
- Among matches, report counts with a usable November value in the same channel and year, and how often this fifth observation is outside the fitted support. Do not condition the primary count on November availability. This is a support check on one later observation, without a claim to test the inventory policy itself.
- Retain the month coverage table, record counts, digests and code for reprocessing. Restrict the archived inputs to fields needed for verification. Identify any later additions, alternative policy tests or deviations explicitly.

## Limits

Reported sales can be censored by stock availability, net of returns, or affected by reporting rules. The four equally likely draws are a hypothetical model using a short empirical distribution. They give no estimate of the true demand law in future months. Lead times, costs, fractional orders and lost sales in this calculation are modeling assumptions. The result cannot establish realized savings, a stocking recommendation for the county or the prevalence of a switch across all other laws.
