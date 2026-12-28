# Recovering a finite set of denominator pairs

[28 December 2026 · Research log](README.md) · [Tables](SOURCES.md) · [Search](scripts/denominators.py) · [Witnesses](results/denominators.txt)

For each printed row fix the event count a. Let D = a+b, M = c+d and N = D+M. Assume positive integer cells, a common D and N within a table, and a separately chosen c for each row. There is no assumption that event rows are mutually exclusive. Use the article’s Table 2 formulas, in particular its unadjusted expression for the column labelled EBGM. The model concerns four point estimates.

    R = a(M−c)/((D−a)c)            P = aM/(Dc)
    E = aN/(D(a+c))                X = N(aM−Dc)²/(DM(a+c)(N−a−c))

These are ROR, PRR, the article’s EBGM and Pearson χ², respectively. Accept a value in the closed interval printed estimate ±h, where h is 0.005 or 0.01. This accepts both endpoints at a rounding tie. It assumes common precision even for integers or one-decimal entries. It omits IC and the other uncertainty columns from the point-estimate test.

## Why no arbitrary search ceiling is necessary

1. Eliminate M/c to get D = a(R−1)/(R−P). The estimates here have P > 1 throughout the tolerance intervals, so R > P for a feasible table. D decreases with R and increases with P. For each row use the largest R and smallest P for the lower bound. For the upper bound use the smallest R and largest P only where the intervals are separated. Otherwise that row supplies no finite upper bound. Intersect across rows and require D > max a.
2. The identity E = (a+cP)/(a+c) gives c = a(E−1)/(P−E). In the first row of each table, P and E intervals are disjoint and P > E > 1. The expression increases with E and decreases with P. This gives finite bounds on the first c.
3. For each such integer D and c, R, P and E increase linearly in M. Intersect the three ranges, require M > c and enumerate all integers in the intersection. Remove duplicate (D,M) pairs.
4. For fixed D,M each of R, P and E decreases in that row’s c. Intersect the resulting c ranges with [1,M−1]. Try all integers in the intersection until one also passes the X inequality. Retain the margins only if every row has a witness. Conversely, those witnesses satisfy every constraint in the stated model. Joint consistency across overlapping preferred terms beyond the shared margins is untested.

The implementation scales displayed numbers by 200 and uses integer comparisons, including for X. It recomputes a witness for every retained pair using rational fractions and checks 1,321 small synthetic tables. An independent enumeration reproduced the counts for all six table and tolerance combinations. At the tighter tolerance, Table 4 includes the pair (4,923, 19,687,458). Its first two comparison counts c are 55 and 2,996. The [output](results/denominators.txt) gives the complete example vector in row order.

## Additional check of ROR confidence intervals

For each row require the same c to give both endpoints of R exp(±z√(1/a+1/b+1/c+1/d)) within 0.005 of the printed numbers. The code repeats the row search because another c may pass even if the first one fails. This test uses floating arithmetic. At z = 1.96 as printed and h = 0.005 the 350 remaining Table 4 pairs have N between 19,687,458 and 19,731,509. Replacing z by the usual unrounded normal quantile changes the answer dramatically. Keep the interval check distinct from the exact point-estimate calculation.

The feasible set is conditional on the equations, precision and common-margin hypothesis. Neither the actual denominators nor the unit of analysis can be recovered uniquely. The difference from Table 1 motivates asking how reports, events, indications and deduplication were handled. These calculations say nothing about drug safety or causation.
