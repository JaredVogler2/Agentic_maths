# Strong hardness with almost equal prices and near-fair bits

[The first reduction](HARD.md) establishes hardness of a fixed testing order for a single interval of accepted counts. The reduction here has a different purpose. Its integer magnitudes are bounded by polynomials in the number of tests, although the constructed number of tests is very large. It uses a strongly NP-hard sequencing problem embedded in a small perturbation of fair tests.

**Theorem 1h.** For independent tests with no skipping until certification, deciding whether there exists a fixed permutation whose expected cost is at most a given integer is strongly NP-complete for symmetric Boolean functions. This holds even under all the following restrictions, with $n$ the total number of tests.

* The function accepts a central interval $a\le\sum_i X_i\le n-a$, with exactly two changes of value.
* Every pass probability satisfies $|2p_i-1|\le 1/n$. All probabilities have a common denominator at most $2n^2$.
* Test costs are positive integers, with maximum divided by minimum at most $1+1/n$. The maximum cost is $O(n^6)$ and the budget is $O(n^7)$.

Consequently a pseudopolynomial exact algorithm in these quantities, or a fully polynomial approximation scheme for the objective, would imply $\mathrm P=\mathrm{NP}$. This is consistent with the [polynomial-time approximation scheme](SCHEME.md) for fixed accuracy. Exact unit prices and the single-threshold case are separate questions.

## 1. A signed sequencing problem

We first show strong hardness of the following decision. Given nonzero signed integers $x_1,\ldots,x_s$ of total zero and an integer $K$, is there a permutation with
$$
 \sum_{j=1}^{s-1} S_j^2\le K,\qquad S_j=\sum_{i\le j}x_{\pi(i)}\ ?
\tag{1}
$$

**From triples to pairs.** Start with the strongly NP-hard restriction of [3-Partition](https://doi.org/10.1137/0204035), using the standard notion of [strong NP-completeness](https://doi.org/10.1145/322077.322090). The $3m$ weights have sum $mB$ and lie strictly between $B/4$ and $B/2$. Take $r=mB$ source values consisting of $m$ copies of each integer $0,\ldots,B-1$. Take the $3m$ weights and pad with zeros to $r$ increments. The $r$ targets are $m$ copies of each integer $1,\ldots,B$. A matching using one source and one increment per target, each exactly once, must satisfy source plus increment equals target.

Indeed a source $i$ assigned increment $v$ gives an arc $i\to i+v$. Delete loops. Every interior vertex has equal indegree and outdegree, and the remaining arcs strictly increase. Hence they split into $m$ paths from 0 to $B$. Each path has three positive increments by the size restrictions. Conversely, order each triple along one increasing path and fill the unused interior slots with loops. This proves equivalence.

We can require just **unordered pairs** of numbers. Put $D=4(B+1)$, add $D$ to each source, $3D$ to each increment and $4D$ to each target. Let $v_1,\ldots,v_{2r}$ be the first two lists combined, and $c_1,\ldots,c_r$ the shifted targets. Their totals are equal. An exact pair must have one entry from each list by the size separation. All entries are positive.

**Forcing positions in a cycle.** Choose $k=\max_i v_i$, $l=2k+1$, $s=rl$ and $A=2\sum_i c_i$. Set $T=10(skA)^2$. Make $2kr$ positive jobs of size $T$, increasing $2r$ of these by the respective $v_i$. Make $r$ negative jobs of sizes $-2kT-c_i$. The total is zero. Write the prefix sum as $TB_j+Z_j$, separating the base increments $1,-2k$ from their perturbations. Include the final zero in (1) for convenience.

The objective has three integer coefficients, written in descending order of powers of $T$. In
$$
 T^2\sum B_j^2+2T\sum B_jZ_j+\sum Z_j^2
\tag{2}
$$
these are minimized in lexicographic order. Indeed $|B_j|\le sk$, $|Z_j|\le A$, so $|\sum B_jZ_j|\le s^2kA$ and $\sum Z_j^2\le sA^2$. The choice of $T$ makes each unit of a higher coefficient outweigh the full range of lower ones.

At time $j$, $B_j\equiv j\bmod l$. Its unique least-square representative is in $[-k,k]$. All these representatives are realized by repeating a cycle of $k$ positives, the negative, then $k$ positives. Thus any optimum has these base positions. Their states within one cycle are
$$
 1,2,\ldots,k,-k,-k+1,\ldots,-1,0.
$$
The sum in a cycle is zero. In $\sum B_j Z_j$ the coefficient of a perturbation equals the sum of base states from its position through the end of that cycle. The coefficient for a negative perturbation is $-k(k+1)/2$. Among positive positions the minimum is $-k(k-1)/2$, attained precisely just before and just after the negative. Thus all $2r$ positive perturbations must occupy those positions.

Write $p_i,q_i$ for the two positive perturbations of cycle $i$, and $-c_i$ for its negative perturbation, relabeling the targets in the chosen order. Put $z_0=0$, $z_i=z_{i-1}+p_i+q_i-c_i$, so $z_r=0$. Direct summation over the cycles gives
$$
 \sum_j Z_j^2=\sum_i v_i^2+
 \sum_{i=1}^{r-1}\big(l z_i^2+2z_i(p_{i+1}-q_i)\big).
\tag{3}
$$
In fact the intermediate states around the negative are $z_{i-1}+p_i$ and $z_i-q_i$, with all other states equal to the entrance or exit value. Every nonzero integral $z_i$ gives a strictly positive term because $l>2k$.

Take $K$ in (1) to be (2) with the two leading coefficients at their minima and the last at $\sum_i v_i^2$. Explicitly this is
$$
 K=2rT^2\sum_{u=1}^k u^2 +2Tk\sum_i v_i+\sum_i v_i^2 .
$$
The bounds used for lexicographic dominance also hold for this threshold. Thus (1) is feasible exactly for a collection of exact pairs. On the strongly bounded 3-Partition family the job count and all numbers in this construction are polynomial, proving strong hardness of (1).

## 2. A symmetric inspection instance

Relabel the jobs of (1) in any proposed order when writing $x_1,\ldots,x_s$. Write $W=\sum_i |x_i|$. Use the following integer sizes and rational scales.
$$
 \delta=\frac{1}{100sW^2},\quad L=s/\delta,\quad
 D=L+s+2,\quad h=1000D/\delta,\quad N=h^2,\quad n=N+s+L .
$$
Here $D$ is local to this construction. Define
$$
 \theta=N^{-2},\qquad \kappa=\frac{3L}{2N},\qquad \rho=\frac1{10N}.
$$

| Tests | Multiplicity | Pass probability | Price before clearing denominators |
|:--|--:|--:|--:|
| First group | $N$ | $1/2$ | $1-\rho$ |
| Job $i$ | One per job | $(1+\theta x_i)/2$ | $1+\kappa\theta^2 x_i^2$ |
| Last group | $L$ | $1/2$ | $1+\rho$ |

Use the central interval with $a=\lfloor n/2\rfloor-h$. All probabilities have full support. The first and last groups can be assumed to appear as indicated. To see this, for any fixed preceding set, the decrease in uncertainty from disclosing one further test of pass probability $p$ is $p u+(1-p)v$ for two common nonnegative numbers $u,v$. These are the probabilities, over previous observations, of becoming certified given a pass or failure, respectively. They are common by symmetry and independence. Comparing the two possible adjacent orders therefore puts test $i$ before $j$ at no loss whenever both $p_i/c_i\ge p_j/c_j$ and $(1-p_i)/c_i\ge (1-p_j)/c_j$, with $c_i$ denoting price. This follows by charging the second test only if still unresolved. Here $\theta W\le\rho/10$ and $\kappa\theta^2 W^2\le\rho/10$, so both inequalities hold from the first group to any job and from any job to the last group. Repeated swaps give the desired order.

The terms in expected cost from the first and last groups are now independent of the job order. For the $j$-th job prefix, $0\le j\le s-1$, let $R_j$ be the probability of uncertainty after $N+j$ inspections and $R_j^0$ the corresponding probability if the job outcomes were fair. The job contribution is
$$
 \sum_{j=0}^{s-1}(1+\kappa\theta^2 x_{j+1}^2)R_j .
\tag{4}
$$

## 3. Two nearly constant coefficients

Put $b_t(y)=2^{-t}\binom ty$, $b=b_N(N/2-h)$ and $V=3Lb/N$. For $t=N+j$ let $r=n-t$. The uncertain counts are
$$
 \mathcal U_j=[a-r,a-1]\ \cup\ [n-a-r+1,n-a]
$$
with integer endpoints. The intervals are disjoint reflections about $t/2$. For fair independent signs $Y_i=2X_i-1$ on the observed bits define
$$
 B_j=\mathbb E_0[\mathbf1_{\{\text{uncertain}\}} Y_1Y_2]
     =\sum_{y\in\mathcal U_j} b_t(y)\frac{(2y-t)^2-t}{t(t-1)} .
$$
The indices can be any two distinct observed bits under the fair law. The identity follows by squaring their total sign sum and using exchangeability conditional on $y$. We will use
$$
 \left|\frac{B_j}{2V}-1\right|\le6\delta,\qquad
 \left|\frac{\kappa(R_{j-1}^0-R_j^0)}{V}-1\right|\le\delta
 \quad (1\le j<s).
\tag{5}
$$

Here are elementary bounds establishing (5). On the lower band $b_t(y)$ is within a factor $1\pm\delta$ of $b$. Indeed it is an average of $b_N(y-u)$, $0\le u\le j$, all with arguments within $2D$ of $N/2-h$. Within that range successive mass ratios $(N-v)/(v+1)$ lie between 1 and $1+10/h$. The resulting factors lie between $e^{-20D/h}$ and $e^{20D/h}$, inside $[1-\delta,1+\delta]$. The reflected band has identical masses. On the lower band $|(t-2y)-2h|\le3D$, so the numerator $(2y-t)^2-t$ differs from $3N$ by at most $15hD$. The denominator $t(t-1)$ differs from $N^2$ by at most $3ND$. Therefore their ratio lies between $(3/N)(1-\delta)$ and $(3/N)(1+\delta)$. Since $L\le r\le(1+\delta)L$, summing the $2r$ terms proves the first bound.

For the second, the last observation certifies only from one of the two endpoints of either preceding band, with probability $1/2$ at each. Reflection gives
$$
 R_{j-1}^0-R_j^0=b_{t-1}(a-r-1)+b_{t-1}(a-1).
$$
Both masses obey the same ratio estimates. This proves (5). We also have
$$
 V\ge1/(10^4 N^2).
\tag{6}
$$
Indeed the central mass of $N$ fair bits is at least $1/(N+1)$. Moving $h$ steps left loses a factor no worse than $(1-4/h)^h\ge e^{-8}$ since $h\ge8$. Multiply by $3L/N$.

## 4. The objective recovers the signed sequencing problem

Put $S_j=\sum_{i=1}^j x_i$ and $U_j=\sum_{i=1}^j x_i^2$. The likelihood ratio for the first $j$ jobs relative to independent fair bits is $\prod_{i\le j}(1+\theta x_iY_i)$, using the job signs. Odd powers disappear from the uncertainty probability because flipping every observed outcome preserves the uncertain event. The quadratic terms all have the common coefficient $B_j$. Thus
$$
 R_j=R_j^0+\tfrac12\theta^2 B_j(S_j^2-U_j)+e_j,
 \qquad |e_j|\le2(\theta W)^4.
\tag{7}
$$
For the error, bound the absolute sum of degree-$q$ terms by $(\theta W)^q$ and sum for $q\ge4$.

In (4) the leading price correction uses
$$
 \sum_{j=0}^{s-1} x_{j+1}^2R_j^0
 =R_{s-1}^0 U_s+\sum_{j=1}^{s-1}(R_{j-1}^0-R_j^0)U_j .
$$
Let $C_0$ be the actual contributions of the two fair groups plus
$\sum_{j=0}^{s-1}R_j^0+\kappa\theta^2R_{s-1}^0 U_s$. This is independent of the order of the jobs. The price correction cancels the unwanted $U_j$ terms up to the error in (5). For every order its expected cost $C$ in the stated group positions satisfies
$$
 \left|C-C_0-\theta^2 V\sum_{j=1}^{s-1}S_j^2\right|
 \le 13\delta s W^2\,\theta^2 V+5s(\theta W)^4
 <\tfrac14\theta^2 V .
\tag{8}
$$
For the first term use $S_j^2,U_j\le W^2$ in (5). For the second use (7) and bound the product of price correction and the probability change using $\kappa<1$, $|B_j|\le1$ and $\theta W<1/2$. Finally $13\delta s W^2=13/100$ and $sW^4\le N$. Together with (6) the second term divided by $\theta^2 V$ is at most $5\cdot10^4/N<1/10$.

Multiply all costs by $M=10^6 N^6$. The scaled prices are positive integers. Use the integer budget
$$
 \left\lfloor M\big(C_0+\theta^2V(K+1/2)\big)\right\rfloor .
$$
The separation $M\theta^2V/4\ge25$ makes rounding harmless. By (8) the answer is yes if and only if the signed jobs can meet (1). Cases with $K$ outside $[0,sW^2]$ in the intermediate problem can be decided directly.

All constants determining the number of tests are polynomial in the unary size of the signed jobs. The fair groups' terms in $C_0$ can be computed in polynomial time by prefix count convolution in any canonical job order, as can the fair probabilities. Their rational bit lengths are polynomial. Here $n\le2N$, $|2p_i-1|\le\theta W\le 1/n$, and $(1+\rho)/(1-\rho)\le1+1/n$. The budget and integer price bounds follow by summing at most $n$ payments and using $K\le sW^2$. Membership in NP follows by the same prefix method as in [the interval reduction](HARD.md).

Finally an approximation scheme polynomial in both input length and inverse accuracy could use an inverse-polynomial accuracy small enough that the additive error is below one. The separation in (8) on both sides of the budget would then decide the source problem by evaluating the returned order. This establishes the stated consequence. $\square$

## Finite checks

The [independent calculation](scripts/strong.py) and [record](evidence/strong.json) challenge four different links in the construction.

* For $m=2,3$ and $9\le B\le25$, direct triple search and unrestricted matching agree on all 376 sorted input multisets satisfying the restrictions. There are 242 yes and 134 no instances.
* On 363 separate small pair instances the exact Bellman recursion over counts examines 1,409,205 states without enforcing the base cycles. Its optimum equals $K$ for the 209 feasible cases and exceeds it for the other 154.
* For five short signed lists, including odd and even lengths, the formal sizes $N,L$ of Section 2 are used. Across 814 distinct permutations the largest certified absolute difference between $(C-C_0)/(\theta^2 V)$ and the integer target statistic is below $0.000417$. This check does not use the Taylor expansion in (7). It conditions on the exact count among the job bits. Each of the two conditional bands of the $N$ fair bits differs, after reflection, from the same interval $[a-L-1,a-1]$ by only a few endpoints. The common mass cancels in the comparison. Individual endpoint masses divided by $b$ are computed by successive binomial ratios with outward rounding after every multiplication, at grid spacing $N^{-10}$. All subsequent interval arithmetic uses rational endpoints.
* The formal number of tests is too large for a full search. In three separate examples with 606 or 607 tests, the much smaller group sizes retain the swap hypotheses. Direct optimization over every interleaving of groups and jobs gives the same optimum as checking only the grouped permutations. These reduced parameters test the swaps only.

Reproduce with

~~~sh
python3 -B scripts/strong.py
~~~
