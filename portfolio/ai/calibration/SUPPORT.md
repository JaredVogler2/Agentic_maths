# What does one more assignment plan buy?

The [unknown-pairing game](BLIND.md) asks a panel to match a pooled human vote distribution exactly with one judge per case. The same rule applies in every draw. A planner may precompute a small number of full assignments, then select one at random after the unknown human links are fixed. What should the planner expect from adding one more assignment to this list?

**Theorem S.** On the November JudgmentBench panel, let $V_k$ be the maximum guaranteed expected number of completely matching vote triples with **at most** $k$ plans. There are 510 cases. A plan meets all eight human frequencies on every draw. We allow arbitrary probabilities, including zero.

| Plans available | Sharp guarantee | Approximate matches |
|--:|--:|--:|
| 1 | $0$ | 0 |
| 2 | $57/2$ | 28.500 |
| 3 or 4 | $62$ | 62.000 |
| 5 | $513/8$ | 64.125 |
| 6, 7 or 8 | $741/11$ | 67.364 |
| 9 | $4929/73$ | 67.521 |
| 10 or more | $10602/157$ | 67.529 |

Six plans attain over 99.7% of the unconstrained guarantee. Nine fall short by less than 0.009 expected matches. The equalities $V_3=V_4<V_5$ and $V_6=V_8<V_9$ rule out diminishing marginal returns in the maximum size of the list. These are worst-case guarantees on one archived human histogram. The calculation assumes a free choice among **already available** machine votes. It does not measure the cost of obtaining those votes or the accuracy of future judgments.

The earlier [game analysis](BLIND.md) proves the cases up to three and from ten onward. Here we resolve the intervening sizes. The proof supplies a threshold bound that can be used on other panels and a small set of integer rank tests. All bounds are exact, with computer assistance for finite checks.

## 1. Feasible plans first

As before, label 3 is the pattern with quota 198. It is unavailable in 12 cases, forced in 27 and optional in 471. Every plan predicts it in 171 optional cases. For a randomized list, let $p_i$ be its selection probability in optional case $i$. The sum of the 186 smallest $p_i$ is a guaranteed expected score since 12 unavailable and then 186 optional cases minimize agreement on label 3 alone.

[New assignments](evidence/jb_support.json) give three additional constructions. The integers in the middle column specify plan probabilities after division by their sum. The last column lists, over the 471 optional cases, the numerators of $p_i$ at that same denominator. Exponents are multiplicities.

| Plans | Numerators of weights | Numerators of optional probabilities |
|---:|:---|:---|
| 5 | $1,1,1,2,3$ | $2^{[45]},3^{[426]}$ |
| 6 | $1,1,1,1,3,4$ | $3^{[3]},4^{[468]}$ |
| 9 | $1,3,6,14,17,21,22,30,32$ | $53^{[468]},54^{[3]}$ |

For example, $[3(3)+183(4)]/11=741/11$. With nine plans the three optional probabilities above $53/146$ do not affect the lower bound. Each plan also satisfies all seven nonfocal quotas. The [generator and verifier](judgment/frontier.py) specify small lists of incidence masks, assign them to optional cases in a fixed shuffle and then fill all remaining entries by integer flow. Directly checking the saved lists only requires counting and checking membership of the offers. The masks were found by a feasibility search, which plays no role in proving optimality.

## 2. A restricted adversary

An upper bound on label-3 matches alone would generally be insufficient. We must also prevent extra matches on other labels. There is a particularly simple way to do so here.

Let $H$ consist of the 306 optional cases that also offer label 1, and $L$ of the 165 remaining optional cases. Place human label 3 on all 12 unavailable cases and on **any** 186 optional cases of which at most 130 are from $L$. Fill all remaining human labels outside each case's offer set. This is always possible.

Indeed 312 slots remain. For every nonempty subset $B$ of the seven remaining labels, at most the number of original cases offering 3 and **all** labels of $B$ are now unusable by $B$. Subtract this number from 312 and compare with the total quota for $B$. All cuts except $B=\{1\}$ pass even before adjusting for the 186 additional placements. For that singleton, at least $186-130=56$ of the 306 cases in $H$ are consumed. Hence at least $312-306+56=62$ usable slots remain, exactly the quota. The [cut table](evidence/jb_support.json) records all 127 slacks with this correction. Integral flow proves the assertion.

With plans fixed, write $A$ for the $471\times k$ incidence matrix of predictions of 3 at optional cases. Its column sums are 171. If $\lambda$ is the probability vector, $p=A\lambda$. Our restricted adversary proves that the score of this lottery is bounded above by
$$
R(p)=\min\left\{p^\top y:\ 0\le y\le1,\quad
 \sum_i y_i=186,\quad\sum_{i\in L} y_i\le130\right\}.
$$
The relaxation is integral. This is a flow sending 186 units to unit-capacity cases through the two groups. The arc to $L$ has capacity 130. Any minimizing integral choice has the required human completion.

## 3. Why only two thresholds need be considered

The next argument uses only the optional incidence matrix and the two adversary constraints. It applies with other counts when the corresponding human completion exists. Put $[z]_+=\max(0,z)$. The flow dual yields
$$
 R(p)=\max_{0\le s\le t\le1}
 \left\{56t+130s-\sum_{i\in H}[t-p_i]_+
                  -\sum_{i\in L}[s-p_i]_+\right\}. \tag{S1}
$$
To see this, use $t$ for the equality multiplier, and $t-s\ge0$ for the capacity price. Minimizing coordinatewise over $[0,1]$ gives the expression. Clipping thresholds to $[0,1]$ preserves their order and cannot decrease the objective, because $0\le p_i\le1$, $56\le306$ and $130\le165$.

For fixed plans maximize (S1) over $s,t,\lambda$ jointly. There are finitely many possible lists. Within each cell formed by the hyperplanes $p_i=t$ in $H$ and $p_i=s$ in $L$, the objective is affine on a compact polytope. A maximizing vertex exists. Discard zero-weight columns at that vertex. Call the remaining number $k$ for this calculation. The vertex is still a vertex on that face. We will bound $R$ by the proposed score for this positive support size, using the weaker bound of 62 when $k$ is one or two. These bounds are nondecreasing. This suffices for every list limit from four through nine. The distinction matters because an upper bound for the original game need not apply against a restricted adversary.

If $s=0$ the value is at most 56, below all the bounds being tested.

### Distinct thresholds

Let $\delta=t-s$. Since $\sum_i p_i=171$, the expression in (S1) is at most
$$
 \min\{186t-130\delta,\quad 171-285t+35\delta\}
 \ \le\ \frac{10602}{157}
       -\left(130-\frac{186\cdot165}{471}\right)\delta. \tag{S2}
$$
For the first bound drop the positive parts. For the second replace each by its linear argument. Intersect the two lines in $t$ to get the right side. In particular $t=1$ cannot improve the proposed values.

At an interior vertex with positive weights and distinct thresholds, $k+1$ independent active equations together with the normalization determine the solution. In variables $\lambda,t,\delta$, the rows other than the normalization have form $(a_i,-1,h_i)$ for $a_i$ a binary row of $A$ and $h_i={\bf1}\{i\in L\}$. The normalization row is $(\mathbf1^\top,0,0)$. Let $D$ be the absolute determinant. Then $\delta\ge1/D$ by Cramer's rule. Double each of the $k$ weight columns and the last column, adding the threshold column to each. The $k+1$ active rows now contain only signs, and the normalization row has Euclidean norm $2\sqrt{k}$. The determinant bound is
$$
 D\ \le\ \frac{2\sqrt{k}(k+2)^{(k+1)/2}}{2^{k+1}}
 =\frac{\sqrt{k}(k+2)^{(k+1)/2}}{2^k}.
$$
For $k=1,\dots,9$ its integer upper bounds are $1,2,5,11,23,55,135,349,943$. Substituting $\delta\ge 1/D$ in (S2) rules out every case except $k=5$, $20\le D\le23$. In these four cases $\delta\ge2/D$ would also suffice. Otherwise $\delta=1/D$ and $t=j/D$ for integer $j$. For each denominator, maximize
$$
 \min\{(186j-130)/D,\ 171+(35-285j)/D\}
$$
over $0\le j\le D$. In increasing order the four maxima are $235/4$, $1346/21$, $679/11$ and $61$. Each is less than $513/8$. The [arithmetic checks](judgment/frontier.py) use integer square roots and rational bounds.

### One common threshold

Write $t=s>0$. At a vertex choose $k$ active rows making the system $B\lambda=t\mathbf1$, $\mathbf1^\top\lambda=1$ nonsingular. The binary matrix $B$ itself is invertible. Its column span already contains $\mathbf1$, so appending that column cannot increase the rank.

Set $m=|\det B|$. Cramer's rule for $Bu=\mathbf1$ gives positive integer numerators $r_j=mu_j$ with $u=\lambda/t$. Every column occurs, so $1\le r_j\le m$. Writing $d=\sum_j r_j$, we have $t=m/d$, $\lambda_j=r_j/d$. Do **not** reduce this fraction. The determinant condition is on the actual minor.

By the determinant lemma for the all-ones matrix $J$,
$$
 2^{k-1}|d-2m|=|\det(J-2B)|\le k^{k/2}. \tag{S3}
$$
To beat a proposed score $v\ge62$, (S2) requires
$$
 \min(186m/d,\ 171-285m/d)>v. \tag{S4}
$$
In particular $d/m>285/109>5/2$. Thus $m<2(d-2m)$, and (S3) limits both integers. Exhausting this short interval gives the following table.

| Positive weights | Score to beat | Candidate $(m,d)$ |
|:--|--:|:---|
| 1 to 3 | 62 | none |
| 4 | 62 | $(3,8)$ |
| 5 | $513/8$ | $(4,11)$ |
| 6 or 7 | $741/11$ | none |
| 8 | $741/11$ | $(m,(11m+1)/4)$ for $m=25,29,33,37,41$ |
| 9 | $4929/73$ | $(57,157)$ |

## 4. A second exclusion using published determinant tables

Let $\mathcal D_j$ be the set of absolute determinants of binary $j\times j$ matrices. At a vertex with a common threshold and $k$ positive weights the selected nonsingular binary matrix $B$ has
$$
 |\det B|=m,\qquad \mathbf1^\top B^{-1}\mathbf1=d/m .
$$
Consequently
$$
 m,\ |d-m|\in\mathcal D_k,\qquad |d-2m|\in\mathcal D_{k-1} .\tag{C1}
$$
Indeed the determinant lemma applied to $J-B$ gives the second test. The same lemma gives $|\det(J-2B)|=2^{k-1}|d-2m|$. Multiply rows and columns of this sign matrix by signs so that its first row and column become entirely positive. Subtract its first row from every other row, expand along the first column and divide each remaining row by $-2$. The resulting binary matrix has order $k-1$ and absolute determinant $|d-2m|$.

This eliminates all candidates left by (S3)–(S4) without searching partitions of the numerator vector.

- For $k=4,5$, the required $d-m$ is respectively $5,7$. A binary matrix of order $k$ has absolute determinant at most $(k+1)^{(k+1)/2}/2^k$ by bordering its sign transform with ones and applying Hadamard. The integer upper bounds are $3,6$.
- For $k=8$, the required $d-2m$ is one of $19,22,25,28,31$.
- For $k=9$, the required $d-2m$ is $43$.

The last two cases are impossible by [Živković, Table A.3, pp. 34–38](https://arxiv.org/abs/math/0511636v1), also [Linear Algebra and its Applications, 2006](https://doi.org/10.1016/j.laa.2005.10.010). Taking the distinct absolute determinant entries gives
$$
 \mathcal D_7=\{0,\ldots,18\}\cup\{20,24,32\},\qquad
 \mathcal D_8=\{0,\ldots,40\}\cup\{42,44,45,48,56\}.
$$
In particular this excludes the common-threshold cases for support sizes eight and nine. The same argument applies directly to the $r=9$ minor in [Proposition B2](BLIND.md), where $|\det B|=57$ and $\mathbf1^\top B^{-1}\mathbf1=157/57$. The two finite rank calculations remain independent targeted checks which do not assume the classification. $\square$



## 5. Direct finite checks without determinant tables

For each surviving pair, enumerate the partitions of $d$ into $k$ positive parts at most $m$, allowing repetition. Each row of $B$ is a subset of the parts with sum $m$. For odd $m$, the allowed incidence rows must have full rank modulo two. For $m=4$ we instead test full rational rank. Permuting the parts does not change the required rank.

| $k$ | $m$ | Partitions | At least $k$ rows | Pass rank |
|--:|--:|--:|--:|--:|
| 4 | 3 | 3 | 0 | 0 |
| 5 | 4 | 6 | 2 | 0 |
| 8 | 25 | 59,533 | 10,622 | 0 |
| 8 | 29 | 149,938 | 15,839 | 0 |
| 8 | 33 | 338,594 | 21,960 | 0 |
| 8 | 37 | 702,169 | 28,730 | 0 |
| 8 | 41 | 1,358,496 | 37,191 | 0 |
| 9 | 57 | 35,553,743 | 2,487,882 | 0 |

No candidate survives. This excludes every possible improvement by a list with at most nine plans. The displayed constructions, the cases already treated and the unconstrained upper bound complete the proof. $\square$

Run from the study directory. The Python checks are part of the main replay. The C++17 programs are separate implementations using different partition orders and row generation. The enumeration for nine plans is the same finite obstruction used in the earlier proof and only has to be run once per implementation.

~~~sh
python -B judgment/frontier.py
python -B judgment/small.py
python -B judgment/nine.py
g++ -std=c++17 -O3 judgment/small.cpp -o small-check
./small-check
g++ -std=c++17 -O3 judgment/nine.cpp -o nine-check
./nine-check
~~~

The first seven [rows of output](evidence/jb_small.txt) give $k,m,d$, the two partition counts and the numbers attaining ranks $0$ through $k-1$ after the subset-count screen. The [last row](evidence/jb_nine.txt) starts directly with the two partition counts, followed by counts for ranks 0 through 8. All counters and comparisons are integral.

## Scope of the result

The value above is an instance of a sparse commitment in a finite zero-sum game. [Afiouni, Černý and Ling, Proposition 2](https://arxiv.org/abs/2412.14337v1), [AAAI 2025](https://doi.org/10.1609/aaai.v39i13.33474), already show that diminishing returns to the support limit fail in general. Their Proposition 4 distinguishes a support limit from uniform mixing with repetitions. The contribution here is an exact frontier with these features in a restricted assignment problem. On the sampling side [Hasler, Eustache and Tillé, Section 3.2, Definition 2](https://arxiv.org/abs/2607.26544v1) use minimum support to mean that no **proper subset of the existing support** realizes the same inclusion probabilities. They discuss [Pea, Qualité and Tillé](https://doi.org/10.1016/j.csda.2007.04.011) in those terms. Our count minimizes the number of distinct plans globally over all designs meeting the requirements, including entirely different lists of plans. With $471$ units and $171$ selections, systematic sampling with equal inclusion probabilities has $157$ distinct equally weighted samples. A different family of ten samples, with unequal probabilities, is globally smallest here even after imposing the seven other quotas. There is no conflict with support minimality under deletion.

The [equal-weight analysis](UNIFORM.md) determines the best guarantee for every positive list length, including repetitions. There the label-3 bound can be strictly too low. At ten equal entries the best score counting just that label is 57 versus 58.4 for the full guarantee.

The specific thresholds in (S1) rely on the actual offer cuts. On a new panel, several cuts may bind at once, or some of the above masks may have no allowed completion. The rank test is a necessary condition for a better policy. It would not by itself certify an attainable improvement on such a panel.
