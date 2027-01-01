# Exact optimization with two changes in a symmetric rule

The [approximation scheme](SCHEME.md) asks for a fixed permutation close to the best one. Can the exact optimum be computed in polynomial time? [Nielsen, Rohwedder and Schewior, Section 5](https://arxiv.org/abs/2507.05877v2) ask about NP-hardness even for unequal costs. Here is a reduction with a single interval of accepting counts. The proof uses small but strictly positive probabilities.

**Theorem 1f.** Given independent tests with rational pass probabilities strictly between zero and one, positive integer costs in binary and an integer budget, it is NP-complete to decide whether there exists a fixed permutation that certifies a symmetric Boolean function at expected cost at most that budget. The permutation pays through the first certification, with no skipping. Hardness holds even for the following single family, where $m\ge2$ and there are $2m+1$ tests.
$$
 f(x)=1\quad\Longleftrightarrow\quad
 1\le \sum_i x_i\le m+2 .
$$

The result concerns arbitrary costs, fixed orders and a nonmonotone symmetric rule. It leaves the one-threshold and equal-cost cases open as far as this reduction is concerned. It does not establish strong NP-hardness.

## Construction

Use the cardinality version of [Subset Sum](https://doi.org/10.1007/978-1-4684-2001-2_9). There are $2m$ positive integers $a_i$ of total $A$, and an integer target $0\le T\le A$. We seek exactly $m$ with sum $T$. This is NP-hard. For a usual instance of $m$ positive weights and target $t$, add one to each weight, append $m$ copies of one, and set $T=m+t$. A chosen subset is padded by ones and the correspondence works both ways.

Set $\theta=1/(100 A^3)$. Use one item test for each $a_i$ and one special test $*$, with the following probabilities and costs.
$$
\begin{aligned}
p_i&=\theta a_i,& c_i&=p_i+\theta^2(4A^2+a_i^2-2Ta_i),\\
p_*&=1-\theta^2,& c_*&=1.
\end{aligned}
$$
Use expected-cost budget
$$
 Z=1+\theta^2(4mA^2-T^2+1/2).
$$
These rational prices and budget can be multiplied by $2/\theta^2$ to give positive integers, with no change to the comparison. All numbers have polynomial encoding length.

The item premium satisfies
$$
 3A^2\theta^2\le c_i-p_i\le 5A^2\theta^2 ,
$$
by completing the square and using $T,a_i\le A$. Since $2m\le A$, the total price of the item tests is at most $\theta A+5\theta^2 A^3\le 2\theta A$.

## The first $m$ tests control the decision

No prefix shorter than $m$ can certify. With no observed successes, both final counts zero and one remain possible. With at least one success, the current count is accepted and the largest possible final count is at least $m+3$. After exactly $m$ tests the answer is certified precisely when the observed count is **one**. These statements use full support.

A special test among the first $m$ forces cost at least $1+(m-1)\theta>Z$ because $m\ge2$ and $Z-1\le5A^3\theta^2<\theta$. Fix any set $S$ of $m$ item tests for the first $m$ positions. Let $N$ count successes in $S$, and write
$$
 L(S)=\sum_{i\in S} c_i+\Pr(N\ne1).
$$
Let $F(S)$ be the best expected cost over permutations beginning with these tests in any order. We claim
$$
 L(S)\ \le\ F(S)\ \le\ L(S)+3\theta^3 A^3 . \tag{H1}
$$

**Upper bound.** Put the special test next. It is paid exactly when $N\ne1$. When $N=0$ and the special test passes, the count is now one and at most $m$ tests remain, so the answer is certified. The probability of needing any later test is at most
$$
 \theta^2+\Pr(N\ge2)\le \theta^2+\tfrac12\theta^2 A^2.
$$
Here the second term uses the expected number of successful pairs. Multiplying by the total item cost bound $2\theta A$ proves the upper bound.

**Lower bound.** Putting the special test next costs at least $L(S)$. Suppose instead that some item $j$ is next. Conditional on $N=0$, the remaining rule is OR because only $m+1$ tests remain. List every item before the special test in this suffix as $j_1=j,j_2,\ldots,j_u$. The expected cost through the special test or earlier certification, still conditional on $N=0$, is
$$
 \sum_{v=1}^u c_{j_v}\prod_{h<v}(1-p_{j_h})+\prod_{h=1}^u(1-p_{j_h})
 =1+\sum_{v=1}^u(c_{j_v}-p_{j_v})\prod_{h<v}(1-p_{j_h}).
$$
It is at least $1+3A^2\theta^2$. The extra term times $\Pr(N=0)\ge 1-\theta A\ge1/2$ more than covers $\Pr(N\ge2)\le\theta^2 A^2/2$. Even ignoring the entire cost in that latter branch proves the lower bound in (H1). This step uses the fixed order. A policy choosing the next test after seeing $N$ could make a different choice in each branch.

## The quadratic term recovers the subset sum

Put $s=\sum_{i\in S}a_i$ and $u=\sum_{i\in S}a_i^2$. Then
$$
 \Pr(N=1)=\sum_{i\in S}p_i\prod_{j\in S\setminus\{i\}}(1-p_j)
 =\theta s-\theta^2(s^2-u)+E,\qquad
 0\le E\le \tfrac12\theta^3A^3 .
$$
Indeed each product is between one minus the sum of the other probabilities and that expression plus the sum of their pairwise products, by the first two union bounds. The terms in $u$ cancel against the price premiums. Consequently
$$
 L(S)=1+\theta^2\bigl(4mA^2-T^2+(s-T)^2\bigr)-E.
$$
By (H1), if $s=T$ the cost is below $Z$, since $3\theta A^3=3/100<1/2$. If $s\ne T$, integrality gives $(s-T)^2\ge1$, and the cost exceeds $Z$ since $\theta A^3/2=1/200<1/2$. Thus the existence of a feasible permutation is equivalent to the subset decision.

Finally a proposed permutation can be checked in polynomial time. At each prefix compute the distribution of the success count by convolution. A state certifies exactly when the function is constant on the interval from the observed count to that count plus the number of untested bits. Multiply each prefix's probability of uncertainty by the next cost and sum. A common denominator is the product of the input probability denominators, of polynomial bit length. This proves membership in NP and completes the proof. $\square$

## Finite challenge

The [independent checker](scripts/exact_interval.py) solves for the best order by dynamic programming over paid test sets. It computes uncertainty for every mask using the predicate itself and compares every possible first set of $m$ items with exhaustive subset sums. The checks use exact integer probabilities on a common denominator. No position is fixed in the optimization. The algorithm used here to verify small examples is exponential.

The [record](evidence/exact_interval.json) covers 351 instances, 222 feasible and 129 infeasible. The 19,750 item-only first sets give exactly the expected 1,405 feasible sets. All 15,798 first sets containing the special test exceed the budget. For each item-only first set, the best continuation begins uniquely with the special test, and all interval inequalities hold. Two small cases additionally check every full outcome against every revealed set and every permutation directly. Reproduce the record with

~~~sh
python3 -B scripts/exact_interval.py
~~~
