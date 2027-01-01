# Exact ordering arbitrarily close to fair dice

[Brody, Diwan, Hellerstein and Lidbetter, Sections 4 and 6](https://arxiv.org/abs/2609.36508v1) study finite coupon collection and discuss two related stopping rules. Their permanent observation concerns **evaluating** a probability. Here the only oracle output is an item of an **optimal order**. The [earlier last-die comparison](COUPONS.md) for ordinary finite collection motivates the construction. Two additions are needed. An exchange comparison controls every prefix under the new stopping rule. Rational interpolation permits every queried die to be arbitrarily close to uniform.

**Theorem.** Fix any rational $0<\varepsilon\le1/10$. Dice are independent, unit-cost and rolled in a fixed order, each at most once, with no skipping. Every probability of every color lies in $[(1-\varepsilon)/d,(1+\varepsilon)/d]$. With the number $d$ of colors part of the input, returning the *last die in any optimal permutation* is $\#\mathrm P$-hard under polynomial-time Turing reductions for each of the following objectives, all minimizing the expected number of rolls.

1. **Duplicate detection.** Use $d$ dice. Stop on the first repeated color or at the end.
2. **Collection with early impossibility.** Use $d$ dice. Stop upon obtaining all colors or when obtaining them becomes impossible.
3. **Ordinary finite collection.** Use $d+1$ dice. Stop upon obtaining all colors or at the end.

The first two objectives coincide here. With $d$ dice and full support, any prefix without a repeat can be completed, and one repeat makes completion impossible. This equivalence can fail if some probabilities are zero. The reductions use exact ordering and make no hardness claim for approximations. The small variation of all input probabilities is a restriction on their values, not on the bit precision used by the oracle queries.

## A comparison valid after any nonempty prefix

For a set $T$ of rolled dice write $D(T)$ for the probability of pairwise distinct colors. Define $w_i(T)$ as the probability of distinct colors all different from color $i$. Fix a reference color $H$ and write $g_i=w_i-w_H$ for $i\ne H$. Each die has the following distribution, where $0<z\le\varepsilon/d$, $0\le s\le1/4$, $\mu$ is any distribution on the nonreference colors, $U$ is uniform on all colors and $e_H$ is concentrated on $H$.

$$
p=(1-z)U+z\big[(1-s)e_H+s\mu\big].
\tag{1}
$$

These probabilities have the required bounds. Different dice can have different $s,\mu$ but use the same $z$. If $1\le |T|\le d-1$, then
$$
0<g_i\le 3g_j\qquad\text{for all }i,j\ne H.
\tag{2}
$$

Indeed let $B_{r,i}$ be the probability that the dice in $T\setminus\{r\}$ are distinct and avoid both $H$ and $i$. Removing the common part of the two events and identifying the unique die showing $H$ or $i$ gives
$$
g_i=\sum_{r\in T}(p_{rH}-p_{ri})B_{r,i}.
$$
Each probability difference is between $z/2$ and $z$. Full support makes every $B_{r,i}$ positive. Swapping the names $i,j$ in the admissible assignments changes at most one die's realized color, since the assignment is distinct and avoids $i$. Thus $B_{r,i}\le(11/9)B_{r,j}$. The bound $22/9<3$ proves (2). For a new die $x$,
$$
D(T\cup\{x\})=\sum_i p_{xi}w_i
=(1-z)\frac{\sum_i w_i}{d}+z w_H+
z s_x\sum_{i\ne H}\mu_{xi}g_i .
\tag{3}
$$
In particular replacing a die by another whose $s$ is more than three times as large **increases** this probability strictly.

## Which die must come last?

Take the binary permanent instance and one of the successive column replacements from [the original reduction](COUPONS.md). To make the construction explicit, start with a binary $m\times m$ matrix. Find a perfect matching or report permanent zero. Relabel to put this matching on the diagonal, and start with the identity. Replace its columns one at a time by the target columns. The current permanent $P$ and next permanent $Q$ are positive. Arrange the $m-1$ unchanged columns, then the old column $a$ and new column $b$, into an $m\times(m+1)$ array. Deleting $a$ gives permanent $Q$ and deleting $b$ gives $P$.

Use $m+3$ dice. The colors are the $m+1$ column labels and $H$. For the first two objectives add one spare color to make $d=m+3$. All dice use (1). The $m$ row dice take $\mu$ from the corresponding rows normalized by row sums. One further die, the anchor, has $\mu$ concentrated on $a$. Call these $m+1$ dice the base set $B$. The last two candidates $R,S$ have $\mu$ concentrated on $a,b$, respectively. A rational query parameter $t$ lies in $[1/4,4]$.

| Objective | Row $s$ | Anchor $s$ | $s_R$ | $s_S$ |
|:--|--:|--:|--:|--:|
| Duplicate or early impossibility | $1/256$ | $0$ | $1/16$ | $t/16$ |
| Ordinary collection | $1/4$ | $(1-z)/4$ | $1/256$ | $t/256$ |

For duplicate detection the expected cost is $\sum_{j=0}^{d-1}D(T_j)$, where $T_j$ is the prefix set of size $j$. Swapping an adjacent candidate followed by a base die alters only the probability for the prefix ending at the first of the two positions. If at least one die precedes the pair, moving the base die ahead strictly decreases cost by (3). With no preceding die the swap is neutral. Since there are at least two base dice, any order with a candidate before some base die can be sorted by such swaps with at least one strict decrease. Thus both candidates must come last. With the base order fixed, it suffices to minimize $D(B\cup\{x\})$ for the penultimate die $x$.

For ordinary collection the expected cost is $d+1-D(T_d)$. If a base die were omitted from $T_d$, replacing a candidate by it would strictly increase $D(T_d)$ by (3). Thus the last die is a candidate, and the other candidate maximizes $D(B\cup\{x\})$.

In both comparisons the difference between the values for $x=R$ and $x=S$ is
$$
z s_R\big(g_a(B)-t\,g_b(B)\big).
$$
When $g_a(B)/g_b(B)>t$, the optimum puts $R$ last for duplicate detection or early impossibility and $S$ last for ordinary collection. The choices reverse if the ratio is smaller. Equality allows either. The answer concerns the planned order, including any dice reached only rarely.

## Recovering the permanent by interpolation

For fixed $z$, (2) places $\rho(z)=g_a(B)/g_b(B)$ strictly inside $[1/4,4]$. The base dice do not depend on $t$. Let $L$ be the product, over the base dice, of a common denominator for each die's color probabilities. Each $g_i(B)$ is a positive integer multiple of $1/L$ and at most one. Hence $\rho(z)$ has denominator at most $L$ in lowest terms. Bisect the interval using the last-die oracle and keep both endpoints of the retained half. A tie cannot invalidate this search. After $O(\log L)$ queries the width is below $1/(2L^2)$. Two distinct rationals with denominators at most $L$ differ by at least $1/L^2$. The unique one in the interval is recovered in polynomial time by the continued-fraction best approximation of the midpoint with that denominator bound.

Each base probability is a polynomial in $z$ of degree at most one, except for the ordinary-collection anchor where the degree is at most two. Thus $g_a(B),g_b(B)$ have degree at most $m+2$. At the **formal evaluation point** $z=1$ the anchor always shows $H$. Every distinct outcome then has $H$, so $w_H=0$. To be distinct and avoid column $a$, all row dice must choose their nonreference parts and cover the remaining $m$ column colors bijectively. The spare color, if present, has zero probability at this point. Consequently
$$
g_a(B;1)=s_{\rm row}^m Q/J,\qquad
g_b(B;1)=s_{\rm row}^m P/J,
$$
where $J$ is the product of row sums. In particular the denominator is nonzero. **No oracle call uses $z=1$.** The extrapolation concerns the probability polynomials. It does not extrapolate the optimal order or assume continuity of the early-impossibility stopping rule at zero probabilities.

Use $2m+5$ distinct query points $z_j=\varepsilon j/(d(2m+5))$, for $1\le j\le2m+5$. Find polynomials $U,V$ of degrees at most $m+2$ by rational linear algebra, satisfying
$$
U(z_j)=\rho(z_j)V(z_j),\qquad V(1)=1 .
$$
The true pair divided by $g_b(B;1)$ is feasible. Any solution gives $Ug_b-Vg_a\equiv0$, since the degree is at most $2m+4$ and there are more distinct roots. Therefore $U(1)=Q/P$ even if numerator and denominator have common factors. Multiplying by the known $P$ recovers $Q$. Start with permanent one and perform all replacements.

All array, query and linear-system entries have polynomial bit length. The product $L$ has polynomial bit length, bisection introduces only polynomially many bits, and cleared rational systems can be solved in polynomial time by standard elimination. The result follows from [the counting hardness of the binary permanent](https://doi.org/10.1016/0304-3975%2879%2990044-6). The same construction works with any supplied positive rational tolerance of polynomial bit length bounded by $1/10$. $\square$

## Finite checks

The [exact checker](scripts/duplicates.py) and [record](evidence/duplicates.json) use the 69 binary matrices of size at most three with ones on the diagonal and four matrices of sizes four and five. The larger cases include $\varepsilon=10^{-6}$. For each stopping convention there are 219 column replacements. A dynamic program assigns colors to dice to compute distinctness probabilities. Another optimizes over unrestricted prefixes for duplicate detection. For ordinary collection the checker tries every possible omitted die. Since each distinctness probability is affine in the single varying die, the code retains nondominated pairs of endpoint costs within each subset. It reoptimizes at every bisection query and separately reruns the unrestricted scalar recursion at the first midpoint and recovered ratio.

Across the two different objectives, 669,869 ordering queries recover 4,890 ratios. These include a separate query at each recovered ratio verifying both candidates are optimal. The interpolation systems are rank deficient in all 438 column replacements. Solving with free coefficients set to zero still recovers every successive permanent, checked directly by summing over permutations. A separate direct comparison checks 24,264 complete order and outcome pairs on the smallest examples.

Reproduce with

~~~sh
python3 -B scripts/duplicates.py
~~~
