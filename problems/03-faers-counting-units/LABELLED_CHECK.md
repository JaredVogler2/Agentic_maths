# Testing inferred margins against a published flowchart

[28 December 2026 UTC · Research log](README.md) · [Source and attribution](SOURCES.md) · [Replay](REPRODUCE.md) · [Computed results](results/li_zhao.txt)

## What the tables predict

[Li and Zhao (2025)](https://doi.org/10.1371/journal.pone.0329088) provide two rankings of 30 preferred terms each. The 15 overlapping terms agree in every column used here. We took the union, retained the printed decimal places and fitted the 45 distinct terms with shared margins. The input contains no flowchart totals. One row per term has cells a, b, c, d, in reading order. We know a and seek the first-row total D = a+b and grand total N = D+c+d. Each term may have a different c.

| Constraints added in order | Compatible (D, N) pairs | Possible D |
|---|---:|---|
| ROR, PRR and Pearson χ² in Tables 3 and 4 | 42 | 3,743 to 3,746 |
| Both ROR confidence limits at z = 1.96 | 26 | 3,743 or 3,744 |
| All 26 system organ class percentages in Table 2, modelled as 100a/D | 12 | 3,744 |

All integers from **54,336,884 through 54,336,895** survive as N in the last line. The percentages supply an additional link between tables. No assumption about their sum enters this filter. Separately, the Table 2 counts sum to 3,744.

[Figure 1](https://doi.org/10.1371/journal.pone.0329088.g001) labels **3,744 target events and 54,336,884 REAC entries**. This pair lies at the lower end of the predicted interval. The same figure gives 1,078 target reports and 18,278,243 deduplicated DEMO records. Neither report count is compatible with the fitted margins in its corresponding role. The comparison treats each flowchart pair as a candidate for the analysis. The authors' exact join and filtering operations remain unknown.

The previous pilot used the first five rows of Table 3. Removing those terms from both rankings leaves 40 distinct terms. The same stages leave 57, 29 and 14 pairs, with D = 3,744 and N from 54,336,882 through 54,336,895 at the last stage. The reference pair still fits. This is a retrospective check against separately labelled aggregates in one paper. The two rankings overlap, the study was already in the pilot, and there was no blinded prospective sample.

## Finite search using only three statistics

The [earlier inversion](DENOMINATORS.md) used an expression for the column labelled EBGM to bound c. Here Pearson χ² provides a bound even if EBGM is unavailable or computed by an unknown procedure. Write M = N−D and define

    R = a(M−c)/((D−a)c)            P = aM/(Dc)
    X = N(aM−Dc)²/(DM(a+c)(N−a−c))
    f(P) = a(P−1)²/P.

Every interval for P in the preferred-term search lies above 1. Use closed rounding intervals, allowing either outcome at ties. Subscripts − and + denote their endpoints.

1. As before, D = a(R−1)/(R−P) decreases in R and increases in P on R > P > 1. Intersect all rows' lower bounds at (R+, P−) with D > max a. Use upper bounds at (R−, P+) wherever R− > P+. At least one finite upper bound is required. Write Dmin for the rounded-up lower bound.
2. Substituting aM = DcP gives **X = f(P) · c/(a+c) · N/(N−a−c)**. Since P > 1, (a+c)/N < a/D. Also f increases for P > 1. Put L = f(P−) and U = f(P+)Dmin/(Dmin−a). Thus Lc/(a+c) ≤ X ≤ Uc/(a+c). For a starting row with X+ < L this gives the finite enclosure

       ceil(a X−/(U−X−)) ≤ c ≤ floor(a X+/(L−X+)).

   Taking the largest printed PRR first gives 3,743 ≤ D ≤ 3,751 and **c = 13** for the first term of Table 4. These bounds do not require the labelled margins. Other datasets need a qualifying starting row and finite D bounds for this implementation.
3. For each D and starting c, invert both ratios for M and intersect with M > c. Test the integers against X. For faster rejection, X increases with M on aM > Dc. Its logarithmic derivative is 2/(M−Dc/a) + 1/(D+M) − 1/M − 1/(D+M−a−c), positive since Dc/a > c and D > a.
4. For each remaining row, invert both decreasing ratios for an integer c interval. X also decreases there. With y = a+c and t = aN/D, its dependence on c is proportional to (y−t)²/[y(N−y)]. The derivative has sign (y−t)[y(N−t)+t(N−y)], negative because y < t. Binary search locates the first c below or at the upper χ² limit. Retain all values until the lower limit fails. Every accepted margin pair has a witness for every row and every compatible pair is visited.

The [implementation](scripts/three_stats.py) compares scaled integers, with exact fractions for the initial bounds. It checks 1,028 synthetic cases against direct evaluation. On Li and Zhao, each ranking alone gives the same 42 pairs. A separate enumeration using the earlier EBGM formula also gives exactly those 42. For [Wang et al.](results/three_stats.txt), omitting EBGM preserves all 1,048 Table 4 and all 56 Table 5 pairs at ±0.005. Table 6 expands from 53 to 55. All three sets are unchanged at ±0.01.

## Sensitivity to rounding and confidence limits

The default tolerance is half a unit in the last printed place. A two-decimal assumption everywhere would reject **all** pairs. At the reference margins Table 3 row 6 has Pearson χ² ≈ 20000.15108628, printed as 20000.2. Forcing a ±0.005 tolerance there alone makes the point search empty. Doubling every point tolerance instead gives 1,127 pairs. Likewise, Table 4 row 1 has upper ROR limit ≈ 11766.51476758 printed as 11766.5. Forcing ±0.005 on that endpoint alone eliminates every otherwise compatible confidence-limit pair. The choice z = 1.959963984540054 also leaves zero pairs with the original displayed tolerances.

The [endpoint check](scripts/li_zhao.py) tests R exp(±zS), with S² = 1/a+1/b+1/c+1/d, using the same c as the point estimates. Table 3 row 19 illustrates why checking only the first c fails. At the reference margins c = 45,572 fits the points and 45,577 is the first that also fits both endpoints. For the exponential factor we enclose the exact rational z²S² by rounding its quotient at 45 decimal digits and taking adjacent decimals. We repeat outward steps after the correctly rounded square root and exponential. We compare the resulting bounds to rational thresholds and stop on any unresolved comparison.

## A stronger assumption fails

At the reference pair, M = 54,333,140. Each of the 26 displayed organ classes separately has comparison counts c matching its ROR, PRR and ROR limits. Their **maximum possible sum is 54,324,702**, at least 8,438 short of M. Across all 12 surviving pairs the gap between M and the sum of individual maxima ranges from 8,438 to 8,440. Hence the displayed classes cannot partition the comparison pool under these assumptions. Even if we choose z = 1.959963984540054 for these classes separately at the reference pair, the shortfall is at least 8,515. The article could omit classes with no target events, or use another population or counting rule. A shortfall by itself gives no evidence of a reporting mistake.

To check the maxima we invert the ratios and search for the first and last c satisfying both confidence limits. Both endpoints decrease in c. Indeed d(log R)/dc = −1/c−1/d and |dS/dc| ≤ (1/c²+1/d²)/(2S) ≤ (1/c+1/d)/2 for positive integer cells, also throughout the real interval 1 ≤ c ≤ M−1. Both tested z are below 2. We check both extremes and the two adjacent excluded integers in every row. Summing individual upper bounds is valid even if additional joint constraints apply.

A [separate floating-point calculation](scripts/check_labelled.py) uses the same printed data, anchor enclosure and statistical assumptions. It scans a widened interval of D and M, enumerates the c values in each PRR interval directly and checks both confidence endpoints for each surviving witness. It [reproduced the three counts and shortfalls](results/check_labelled.txt). This tests the search logic. Near rounding boundaries the exact and outward-rounded checks above take precedence.

These are arithmetic compatibility tests on published aggregates. They cannot establish the underlying counting algorithm or support conclusions about clinical effects.
