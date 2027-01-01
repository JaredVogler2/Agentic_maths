# Where should a fleet report additional counts?

Suppose the evaluator knows the full nominal confusion matrix and can release cumulative true-class counts by alert grade at a few ranks of an ordered list. The cumulative counts determine histograms in contiguous bands. If urgent coverage is the only objective, the corresponding urgent counts alone suffice. We quantify the remaining ambiguity when no capacity-specific losses are supplied.

The [Scania study](SCANIA.md) has $M=2234$ alerts, all grade 4, of which $U=37$ are urgent. The staffing range is $1\le k\le K=1009$. We want a guarantee before knowing which ranks contain the 37. **Minimizing the average width and controlling every width are different design problems.**

| Requirement | Minimum extra reports | Example |
|---|---:|---|
| Mean width at most five trucks | 7 | Ranks 127, 254, 381, 508, 635, 762, 888 |
| Width at most five at every capacity | 92 | Every 11 ranks through 1,001, then 1,004 |

These minima use unrestricted integer ranks, equal weights on the first $K$ capacities and the given nominal totals. Width is the largest feasible count minus the smallest. Each statement concerns the information left after the requested counts are released.

## 1. Fixed histograms

A cell consists of alerts with a common grade in one rank band. If a cell has $m$ alerts, $q$ urgent and $z$ slots in a prefix, the sharp count range is

$$
 [\max(0,z-m+q),\min(z,q)],\qquad
 \text{width}=\min(z,m-z,q,m-q).
$$

Place the urgent labels first or last within the cell. This simultaneously achieves the respective extremes at every capacity. Sum the endpoints over cells. For another additive objective, such as loss saved, sort by the corresponding label value within each grade. Decomposing that value into its minimum plus the successive gaps between levels times indicators of reaching those levels gives a weighted sum of the binary widths. These extremes are for one objective at a time.

For a second order with known intersection counts, count selected positions within the same cells. For the difference between orders at any pair of capacities, the coefficient on each position is $+1,0$ or $-1$. Matching the largest label values with the largest coefficients maximizes the difference. Reverse the matching for the minimum. This preserves one outcome per truck.

**An anonymous benchmark.** Consider only permutations within the cells, preserving their service quotas at every capacity. The evaluator chooses a lottery over permutations, an adversary sees that distribution and chooses any compatible assignment, then the permutation is drawn. For any real payoff on the resulting sequence of cell and outcome labels, uniform independent within-cell permutations maximize the worst expected payoff. They induce the same outcome law for every initial assignment. Conversely a uniform adversarial prior over compatible assignments gives that very law against any permutation, hence against any lottery. At one capacity the urgent count is a sum of independent hypergeometric counts. With only the primary nominal table and 253 slots the mean is $9361/2234=4.19$ and the largest integer reached with probability at least 95% is one. This is an information benchmark, with no claim that random prioritization is a good field policy.

## 2. Choosing cuts from a known ordering

For a candidate band and one grade let $b$ be the number of that grade before the band, $P(k)$ its count through rank $k$ and $H(t)=\sum_k w_k(P(k)-t)_+$ for nonnegative capacity weights $w_k$. The integrated binary width is

$$
 H(b)-H(b+q)-H(b+m-q)+H(b+m).
$$

This follows by expanding the piecewise-linear width above. Summing over grades and value thresholds gives an additive band cost $c(i,j)$ for ranks $(i,j]$.

For $i\le j\le p\le r$, the Monge inequality holds,

$$
 c(i,p)+c(j,r)\le c(i,r)+c(j,p).
$$

At a fixed capacity in the common middle, write $L_1,L_0$ for its selected counts in a cell and $R_1,R_0$ for its unselected counts. The width equals $\min(L_1,R_0)+\min(L_0,R_1)$. Extending left raises only the left counts and extending right raises only the right counts. For each minimum the gain from raising one argument increases weakly with the other. Outside the middle the inequality follows from monotonicity under extension and zero width when the band lies entirely on one side. Nonnegative sums preserve the inequality.

Thus for $h$ bands minimize $D_h(j)=\min_{i<j}\{D_{h-1}(i)+c(i,j)\}$, starting with one band. The smallest minimizing split moves weakly right with $j$. A crossing pair would contradict the inequality or the smallest-split convention. A divide-and-conquer row evaluation uses $O(J\log J)$ cost lookups for $J$ grid points. The replay compares it to direct minimization.

## 3. Planning before seeing the ordering of urgent outcomes

Assume one alert grade and let $U\le M/2$ count the minority class, complementing labels if necessary. Fix a partition. The adversary allocates $q$ minority labels to a band $(a,b]$ of size $m=b-a$. The integrated width is symmetric and discretely concave in $q$. For $1\le s\le\lfloor m/2\rfloor$, raising $q$ from $s-1$ to $s$ adds

$$
 \delta_s(a,b)=\sum_{k=a+s}^{b-s}w_k.
$$

This is exactly where the selected and unselected sides both have room for $s$. Odd lengths have a central zero increment. There are enough nonnegative increments to assign all $U$ labels, and the increments decrease within each band. The worst sum is therefore the sum of the $U$ largest increments over all bands, taking earlier equal increments first. Every allocation is realizable under the single total.

**Minimax design.** With zero padding this largest-sum objective equals

$$
 \min_{\lambda\ge0}\left\{\lambda U+
 \sum_{(a,b]}\sum_{s=1}^{\lfloor m/2\rfloor}
 (\delta_s(a,b)-\lambda)_+\right\}. \tag{2}
$$

Indeed every threshold bounds the largest sum above and equality holds at the last selected increment. For $U=0$ take a threshold at least the maximum. Truncating each band to $U$ entries gives the same optimum. The partition and threshold minima commute. It suffices to try zero and all candidate increments. For fixed $\lambda$ the band cost is again Monge. Each summand is the positive part of $W(b-s)-W(a+s-1)-\lambda$ with $W$ cumulative weights, extended constantly outside the range. It vanishes for bands too short. A left and a right extension add nonnegative separate terms to the argument of a convex function, giving the required inequality. Thus the same partition recurrence handles the robust problem.

### Exact formula on the unrestricted integer grid

Let $w_k=1$ through $K$ and zero beyond, $D=M-K$ and $h$ the number of nonempty bands, with $h-1$ cuts among ranks $1,\ldots,\min(K,M-1)$. Set $f=h-1+\mathbf1_{D=0}$. Define $\Psi(r)$ as the sum of the first $r$ terms of a sorted list in which every positive integer $j$ appears $2h-1+\mathbf1_{j\ge D}$ times, with $\Psi(0)=0$. The minimum worst total width is

$$
 \boxed{\min_{\lambda=0,\ldots,K}
 \{\lambda U+\Psi((K-h\lambda-f)_+)\}.} \tag{3}
$$

**Proof.** All candidate increments in (2) are integers between 0 and $K$. For a nonfinal band of length $x$, its cost at fixed $\lambda$ is $\sum_{s\ge1}(x-\lambda-2s+1)_+$. The first $\lambda+1$ slots cost zero and successive marginal prices are $1,1,2,2,\ldots$. If the final band contains $t$ slots up to $K$ and all $D$ later slots, its cost is

$$
 \sum_{s\ge1}(t-\lambda-(s-1)-(s-D)_+)_+ .
$$

This follows by clipping $b-s$ at $K$. The final band's free slots through $K$ number $\lambda+\mathbf1_{D=0}$. Its price $j\ge1$ occurs $1+\mathbf1_{j\ge D}$ times, by differencing the successive breakpoints $(s-1)+(s-D)_+$. Across bands there are $h\lambda+f$ free slots. Nonemptiness can be satisfied from these. Assign any required remainder to the cheapest marginal prices in order. This proves (3) and constructs an optimizer. The objective is discretely convex in $\lambda$, so a binary search on first differences suffices. $\square$

With three extra reports the free-rank optimum is 9,038 width units, attained at 255, 510 and 765. Six extra reports give 5,153, exceeding $5K=5045$, and seven give 4,508. Adding a cut cannot increase ambiguity. This proves the mean-width minimum.

**Peak guarantee.** If $U>B$, the worst width is at most $B$ at every capacity exactly when the internal lengths are at most $2B+1$ and $t\le\max(B,2B+1-D)$. Indeed, a violation requires $B+1$ slots on each side within one band and room for $B+1$ labels of each type there. The global totals permit this placement. Hence feasibility is equivalent to

$$
 K\le (h-1)(2B+1)+\max(B,2B+1-D).
$$

For $B=5$ here the terminal allowance is five and each earlier band can cover 11. Thus at least 92 cuts are needed.

## 4. Test results on a coarser reporting grid

Restrict the three cuts to half-percentage points through 20%, always rounding up from the full fleet. The following entries are mean widths over **all** 1,009 integer capacities. The observed column uses realized urgent counts in the reported bands. The worst column considers all possible placements of the 37 urgent labels before the band counts are revealed.

| Rule | Report percentages | Observed | Worst |
|---|---|---:|---:|
| Ordinary matrix alone | None | 36.34 | 36.34 |
| Minimax | 5, 10, 15 | 8.90 | 8.98 |
| Even spacing including 20% | 6.5, 13.5, 20 | 5.58 | 12.00 |
| Learned on validation | 5, 12, 19.5 | 5.69 | 12.80 |
| One hindsight optimum | 5, 10, 20 | 5.40 | 17.12 |

Direct enumeration of all 9,880 plans with a separate allocation recurrence confirms one minimax plan and three hindsight optima. The validation plan lost narrowly to even spacing with the endpoint included. The hindsight plan's advantage on the observed labels comes with a large worst-case width. Planning for point loss instead produces different validation cuts of 5%, 13% and 19.5%, reducing the realized average loss width from 32,604.56 to 5,068.00 points.

[Methods and rerun instructions](SCANIA_SOURCE.md) · [Design and audit code](scripts/scania.py) · [Independent enumeration](scripts/scania_stress.py)
