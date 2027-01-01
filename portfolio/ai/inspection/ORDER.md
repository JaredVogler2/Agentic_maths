# A computable inspection order

**Proposition 1g.** With independent rational pass probabilities strictly between zero and one and unit costs, there is a deterministic polynomial-time procedure producing a no-skip permutation for a read-once AND/OR formula with expected cost at most $eF$. Here $F$ is the best fixed cost, and $e$ is Euler's number. Consequently Theorem 1d gives this explicit procedure cost $O(A n/(1+\ln n)^2)$, with $A$ the best adaptive cost. The fair examples force that order of loss relative to $A$ for every procedure producing a fixed permutation. There is no matching claim for the factor $e$ relative to $F$.

Even the order-of-growth corollary alone follows by combining Theorem 1d with the established factor 8 for the fixed benchmark in [Happach, Hellerstein and Lidbetter, Section 5, Theorem 11](https://arxiv.org/abs/2004.05954v4) ([journal article](https://doi.org/10.1287/ijoc.2021.1124)). We use their certificate probabilities, retaining pairs with one coordinate rounded for indexing. The cost comparison uses the geometric bids of [Chrobak, Kenyon, Noga and Young, Theorem 1(b)](https://doi.org/10.1007/s00453-007-9005-x). A finite shortest path eliminates the random shift. The claim here concerns this combination and its guarantee. Priority is unverified.

The [general approximation scheme](SCHEME.md) compares to $F$ within any prescribed factor above one, including for unequal costs, but its degree grows with the precision. Here we give a direct polynomial bound independent of precision.

## A set for each budget

Binarize the formula. For a subset of the leaves of a subtree let $(z,o)$ be the probabilities that inspecting the subset certifies zero or one, respectively. A leaf permits the empty set with $(0,0)$ or the singleton with $(1-p,p)$. At a node with disjoint left and right children combine their pairs by the following formulas.

| Gate | $z$ | $o$ |
| --- | --- | --- |
| AND | $1-(1-z_L)(1-z_R)$ | $o_Lo_R$ |
| OR | $z_Lz_R$ | $1-(1-o_L)(1-o_R)$ |

Disjoint inputs supply both the independence of the child events and the ability to combine completions when the outcome of a child is unknown. Each displayed map is nondecreasing and changes by at most the sum of the absolute changes in its two arguments.

Let $M=3n^2$. Store attainable pairs and their witnesses at each node, separately for each subset size. Combine every pair of stored child entries at the sum of their sizes. In each bin $\lfloor Mz\rfloor$ retain the entry with largest $o$, breaking ties in a fixed way. Retain the actual pair, using the bin only for indexing.

For a subtree with $m$ leaves, every attainable pair has a retained representative of the same size satisfying
$$
o'\ge o,\qquad z'\ge z-(m-1)/M.
$$
Indeed the child representatives preserve the bound for $o$. By monotonicity and the change bound, they lose at most $(m-2)/M$ in $z$ altogether. The final binning loses at most another $1/M$. Leaves incur no loss.

At the root choose a set $S_k$ minimizing $r_k=1-z-o$ over the retained size-$k$ entries, with $r_0=1$ and $r_n=0$. Fix an optimal permutation and let $R_k$ be the probability the answer is unknown after its first $k$ positions. Since these prefixes are attainable subsets,
$$
r_k\le R_k+(n-1)/M,\qquad
\sum_{k=0}^{n-1}r_k\le F+n(n-1)/M < F+1/3.
$$
The first term in the sum is one because the formula is nonconstant. The sets $S_k$ need not be nested.

## From sets to a permutation

Choose a path from 0 to $n$ with minimum total weight using arcs $i\to k$ of weight $k r_i$ for $0\le i<k\le n$. Concatenate the sets at the visited positive vertices in this order, deleting later duplicates. The result is a permutation because $S_n$ is the entire set. The expected cost is at most the path weight. On an arc $i\to k$ at most $k$ additional tests are possible, and reaching them requires that $S_i$ alone has not certified the answer. No independence between the two stages is needed.

To bound the minimum weight, consider $\theta$ uniform on $[0,1)$ and use budgets $\min(n,\lfloor e^{j+\theta}\rfloor)$ over integer $j$, deleting repeats. They form a finite path after retaining one initial zero and one final $n$. Extend $r_i=0$ for $i\ge n$. Put $y=e^{j-1+\theta}$. Using nonnegative integrands, the expected path weight is bounded by
$$
\int_0^\infty \min(n,\lfloor ey\rfloor)\,r_{\lfloor y\rfloor}\,\frac{dy}{y}
\le e\sum_{i=0}^{n-1}r_i -1 < eF .
$$
Indeed the change of variables partitions the positive axis into consecutive geometric intervals. Replacing the first factor by $ey$ gives the sum, and on $0<y<1/e$ this replacement adds exactly one to the integral because the original factor vanishes and $r_0=1$. The unit saving absorbs the total probability approximation error. The algorithm itself never uses transcendental numbers.

There are at most $M+1$ representatives per size. With child sizes $l,r\ge1$ the combination cost is $O((l+1)(r+1)M^2)$. Summed over gates, $\sum lr=\binom n2$ by the unique lowest common ancestor of each pair of leaves. Hence $O(n^6)$ arithmetic operations and $O(n^4)$ stored entries with back pointers suffice. The path computation takes $O(n^2)$ operations. Products of the input denominators in each subtree provide common denominators of polynomial bit length, also sufficient for the root path weights after multiplying by integer sizes.

## Checks

The [construction and finite check](scripts/order.py) compares the retained entries against every subset by directly evaluating the two extremal completions on each input. Another recursion minimizes expected cost over all orders by the next element of each fixed prefix set. On 5,034 formula and probability settings there were 335,448 subset checks and 584 root budgets whose retained subset lost positive probability compared to the best subset. Thus the rounding step is active. All comparisons use integer products and fractions. The largest actual ratio to the optimal permutation in these settings was about 1.32535. This finite maximum makes no claim about the worst case.
