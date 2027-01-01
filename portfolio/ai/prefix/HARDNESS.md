# Fixed memory makes exact optimization hard

Under the [token model](CACHE.md), the first-use optimum with unlimited memory is computed by a classical tree scheduling algorithm. For one retained path the minimum-work optimum is also polynomial by the sibling ordering rule of [the paper](paper.md). Even a fixed ratio of memory to maximum prompt size gives a different conclusion when arbitrary prefix truncation is allowed.

Use binary-encoded positive integer edge lengths. All requests arrive together, have unit weight and are processed serially. Both objectives optimize the order and all retention decisions with the same token cap. There is no slot limit.

**Theorem J.** For equal-height requests and a fixed total token budget of $111H/100$, each decision “is the optimum at most $K$?” is NP-complete, for both $D$ and $O$. Deciding whether $D>O$ is NP-hard. The results hold on trees of combinatorial depth at most four. They also hold in a separate restriction to binary trees, with logarithmic depth. For unequal heights in $[100H/111,H]$, the three conclusions hold even at a total cap of $H$, with combinatorial depth at most four.

This is a reduction from [SUBSET SUM](https://doi.org/10.1007/978-1-4684-2001-2_9). It does not establish strong NP-hardness, approximation hardness, or membership in NP for the strict comparison of two optimized costs. It is independent of the exponential number of intervals in [Theorem I](SWITCHES.md). Many changes over a range of budgets would not, on their own, rule out efficient optimization at one specified budget.

For the first two decision problems an order is a certificate. At work $W$ the resource and cost follow by (C1). For unrestricted work the [fixed-order calculation](CACHE_TESTS.md) uses next-use counts and whole lengths, with no expansion of a binary length into unit tokens. It runs in time polynomial in the input size and works with the same optimum if continuous cuts are permitted.

## 1. Encoding both value and storage

Let $w_0,\ldots,w_{m-1}$ be positive integers, $V$ their sum, and $1\le T\le V$ the target. We use the **equal-height** construction of [the interval proof](SWITCHES.md) with $2m$ groups, no padding, common stem $c=1/10$, and height normalized to one. The initial requests of a group remain a pair, so $s=2$. We will choose new positive shared lengths $p_i$ and rate offsets $d_i$. There are $n=6m+4$ leaves. For the unequal-height variant add one independent request of length $111/100$ and increase $n$ by one. Its rate places it strictly last, with no effect on the earlier schedule. In all cases the **total** budget in normalized units is $111/100$.

For each item make two consecutive groups with integer labels
$$
 \begin{aligned}
 Q&=16(m+1),& N&=Q^m,& Z&=8(m+1)V+1,\\
 A_j&=Z(N+Q^j),&
 P_{2j}&=A_j,& P_{2j+1}&=A_j+w_j .
 \end{aligned}
$$
Write $L=\sum_i P_i$, $R=\sum_j A_j+T$ and define
$$
 E=1000nL,\qquad
 \theta\in\{-1,1\},\qquad
 \beta=\frac1{100(L-R-\theta/E)},\qquad
 \alpha=\frac{\beta}{100L}.
$$
Use $p_i=\beta P_i$, $d_i=\alpha P_i$. Here $\theta=-1$ will be used for the cost decisions and $\theta=1$ for strict improvement by rebuilding. All lengths are positive, $\sum p_i<0.03$, and $\beta/E=\alpha/(10n)$. Indeed $\sum A_j$ exceeds $8V$, so $L/(L-R-\theta/E)<3$.

For a subset $S$ of postponed initial groups put
$$
 P(S)=\sum_{i\in S}P_i,\qquad
 G(S)=P(S)+\sum_{\substack{i\in S,\ j\notin S\\ j<i}}(P_i-P_j).
$$
The same averaging and inversion calculation as (S2) gives first-use cost
$$
 F_0+4\alpha G(S),                                        \tag{H1}
$$
when sorted within both sides of the central pair, and at least that cost with any other within-side order. $F_0$ is the first-use cost of the empty subset, computable directly. The required storage **at the central pair** is $1+c+\beta(L-P(S))$, which fits precisely when
$$
 P(S)\ge R+\theta/E.                                      \tag{H2}
$$
Elsewhere the stem is on the active path in the groups, leaving ample room. The optional final request also fits by itself.

## 2. Why matched digits force exactly one choice per item

Let $a_j$ be the number of selected groups for item $j$, from zero to two. Both $P(S)$ and $G(S)$ order different count patterns first by the sum of these counts and then by the largest index where they differ. Larger count at that index means larger value. To check this for $G$, first replace both labels of each item by $A_j$ and divide the resulting expression by $Z$. It is
$$
 |S|N+\sum_j b_jQ^j,\qquad
 b_j=a_j+a_j\sum_{i<j}(2-a_i)-(2-a_j)\sum_{i>j}a_i.
$$
At fixed total count and fixed higher counts, $b_j$ strictly increases with $a_j$. Higher coefficients do not change. Any difference of coefficients has magnitude at most $4+8m$, so all lower terms together cannot overturn the leading difference since $Q-1>4+8m$. Restoring the $w_j$ perturbs each unscaled value by at most $(2m+1)V$, from the possible occurrences of each label. Twice this bound is less than $Z$. The argument for $P$ is the same with coefficients $a_j$. In particular $G(S)\le L$ by using all groups. Thus the full variation in (H1) is at most $4\alpha L=\beta/25$.

The target count pattern is $a_j=1$ for all $j$. Record the choices by $e_j=0,1$, with one meaning selection of the larger label. Let $G_0$ be the value for all smaller labels. Within this count pattern
$$
 P(S)=\sum_j A_j+\sum_j e_jw_j,\qquad
 G(S)=G_0+(m+1)\sum_j e_jw_j .                            \tag{H3}
$$
Indeed changing item $j$ to the larger choice adds $w_j$ to the first sum in $G$, $w_j$ in the inversion inside that pair, and $w_j$ in the unique selected-versus-unselected term with each of the other $m-1$ items.

Set $G_*=G_0+(m+1)T$. The signs of $G(S)-G_*$ and $P(S)-R$ agree for every $S$. For the matched pattern this follows from (H3), and the target lies between its all-small and all-large choices. Other count patterns lie strictly outside these ranges by the preceding comparison. Equality is possible exactly for a solution of SUBSET SUM.

## 3. The two reductions

The all-postponed order fits, with latency at most $F_0+\beta/25$. An order competitive with it must respect the same group structure as in Theorem I. Splitting a pair costs at least $0.3$ beyond the minimum averaging correction. Putting the extra first pair later, or a heavy request before the central pair or any initial group, costs more than $0.08$ in rate inversions. Distinct heavy rates are separated by at least $\beta$ since the integer labels are strictly increasing. Moving the optional last request earlier also incurs a fixed gap. Thus only the subset $S$ and possibly the orders within the two sides need be considered.

Write $F_*=F_0+4\alpha G_*$. At $\theta=-1$ set $K=F_*+2\alpha$. If the subset sum is attainable, its matched order fits (H2) and gives $D\le K$. Otherwise every subset satisfying (H2) costs at least $F_*+4\alpha$ by integrality of $G$. Every competing order violating (H2) must repeat at least $\beta(1-1/E)$ of work. This exceeds even the entire range of the first-use values plus $2\alpha$. Thus $O>K$. Since $O\le D$, either cost decision solves SUBSET SUM.

At $\theta=1$ an exact subset sum instead misses the budget by $\beta/E$. A schedule of cost at most
$$
 F_*+n\beta/E=F_*+\alpha/10
$$
is obtained by truncating a single crossing prefix by that amount while visiting the central pair. A matched subset has $m$ such prefixes and each is longer than the required cut. Rebuild the missing part at its heavy visit. But every minimum-work competitor has $P(S)>R$, hence costs at least $F_*+4\alpha$. Thus $D>O$. If there is no exact sum, a subset violating (H2) has a shortage at least $\beta$. Such a schedule costs too much to compete with the all-postponed order. Every remaining order fits at work $W$, so $D=O$.

## 4. Integral scaling and binary trees

Put $F=E(L-R)-\theta$. Multiplying lengths by $M=10000 FL$ makes the budget and all lengths integral, since $\alpha M=E$ and $\beta M=100EL$. The decision threshold $K$ scales to an integer as well. The integers have polynomially many bits, including the powers of $Q$. In the unrefined construction every path uses at most four edges.

For the equal-height case we can instead refine the only high-degree vertex, at depth $1/10$ in normalized units. In scaled units insert a balanced binary tree whose new internal edges have length one. Shorten each original entering edge of its children by the number of new edges preceding it, preserving the depths of all original vertices. The original entering lengths are much larger than the added paths. There are $2m+1$ children. The sum $J$ of the inserted lengths and absolute changes in old lengths is at most $(2m+1)^2$.

For **every** fixed order the change of any first-use storage entry is at most $J$, since membership in the earlier and later leaf sets for every old edge is unchanged. Similarly its first-use latency changes by at most $nJ$. We have
$$
 nJ<E/100=\alpha M/100,\qquad J<\beta M/(10E).
$$
The smallest nonzero storage gap or slack in (H2) is $\beta M/E$. All outside services in a competitive order have larger slack. Hence feasibility at work $W$ for the indicated orders is unchanged. Orders excluded by a gap of order $\beta M$ in cost or storage still cannot compete. Even the separation of $2\alpha M$ from the cost-decision threshold dwarfs the perturbation. In the strict-price reduction, a positive instance can still shorten one crossing group's private entering edge, by at most $\beta M/E+J$. Its latency is at most
$$
 M F_*+nJ+n(\beta M/E+J)<M(F_*+\alpha).
$$
Meanwhile every feasible minimum-work order costs at least $M(F_*+4\alpha)-nJ$. In a negative instance all orders that could benefit from repetition still miss the budget by at least $\beta M-J$, which is more than the entire range of viable first-use values including the perturbation. This proves all three assertions on binary trees as well. $\square$

[cache_hard.py](cache_hard.py) tests the matched-digit identity and the cost and price decisions on integer instances, with separate optimizations over permutations at small sizes. For scope, [Wang, Ye and Zhou, Theorem 2](https://arxiv.org/abs/2508.06133) prove hardness for another total-completion model with variable prefills, evolving decode memory and parallel service. The present argument uses a static prompt tree and sequential visits. It does not answer a question about homogeneous prefill under their model.

## 5. Every fixed positive extra fraction

**Corollary J1.** Fix any positive rational $b$. The equal-height conclusions of Theorem J hold at total cap $(1+b)H$, including the alternative depth-four and binary restrictions.

For $0<b\le1/4$, put $z=100b/11$. Use the same construction with $c=z/10$, multiplying $\alpha$ and $\beta$ by $z$. Keep the central rate $3/5$ fixed. After its stem the first charge of an initial group is $1-c$, so its terminal length for the second visit must be $1/5+c-2d_i$ to preserve the desired average $3/5-d_i$. The additional first pair still shares to depth $0.99$ and still has rate $0.505$. The required budget identity is unchanged since $b-c=z/100$.

Here $c\le5/22$, $\sum p_i<0.03z<0.07$, and the latter sum is less than $c$. Every heavy rate $1-c-p_i$ exceeds $0.70$. Splitting an initial pair costs at least $0.17$ in the averaging correction. All separations still exceed the variation of the candidate costs as required, and noncentral visits fit with slack. The private offset $\beta/E=\alpha/(10n)$ scales together with both parameters. This proves the first case.

For $b>1/4$ start with the budget $1+0.11$ and let
$$
 a=b-0.11,\qquad g=\lceil4a\rceil,\qquad p=a/g .
$$
Then $1/8<p\le1/4$. Add $g$ independent root branches, each with a common prefix of length $p$, two initial leaves forming a pair with terminal lengths $0.001$, and one separate heavy leaf. All heights are one. Include these $3g$ requests in $n$ when defining $E$. Assign the prefix to its initial pair. The added rates are $0.5005$ and $1-p\in[0.75,0.875)$. Every original heavy rate is greater than $0.88$, since $P_i\le\sum A_j+V$ and $L-R-1/E\ge\sum A_j-1$ give each $p_i<0.02$. Also $\beta<0.001$ by the choice of $Z$ and $N$. Hence all competitive orders serve the added pairs first and the added heavy requests after all initial groups and the central pair, before the original heavy jobs. All these rate separations exceed the candidate cost variation. The added pairs remain contiguous.

Throughout the central decision the added branches now consume exactly $gp=a$ extra memory at work $W$. They do not affect the comparison among subsets. During service of an added heavy request at least its own prefix comes off the off-path bill, freeing more than $1/8$. This covers the original stem and all group prefixes with room to spare under the total cap. The rest of the proof is unchanged. In the positive strict-price instance the small cut can still be taken from an original crossing group, using the new value of $n$ to bound its latency cost.

For integral scaling in both cases let $z=1$ in the second case and choose $D$ to clear the denominators of $z$ and the additional prefix $p$ if present. Take $M=10000 n^2 D F L$ in place of the earlier scale factor. Then $\alpha M=n^2 D z E$ and the scaled lengths and capacity are integers. For binary trees also refine the root when necessary. New internal edges number at most $n$, at most $2n$ old edges shorten, and each shortens by at most $n$. Hence $J\le3n^2$ and the two perturbation bounds in Section 4 hold. The number of added groups depends only on the fixed fraction $b$. $\square$

With equal heights and $b=0$, no off-path storage survives a service. The minimum-work problem reduces to the one-path sibling ordering rule. Thus even an arbitrarily small fixed positive fraction changes the complexity of exact minimum-work latency. This does not classify a budget of a fixed *number* of extra tokens, which is a different scaling regime.
