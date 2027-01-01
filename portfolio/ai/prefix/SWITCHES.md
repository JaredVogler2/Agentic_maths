# Exponentially many returns of the latency penalty

In [Theorem D](CACHE.md) the latency penalty from insisting on minimum work disappears and returns arbitrarily many times as the token cap increases. A different construction gives exponentially many such intervals, even at equal heights.

Use the token-only model at work allowance zero. Write $D(b)$ and $O(b)$ for the two optimized latencies at total cap $(1+b)H$, and count the connected components of
$$
 \{b\ge0:D(b)>O(b)\}.
$$
A component is a range of budgets admitting a strict improvement from rebuilding. This is a property of optimal order and cache decisions on one fixed batch.

**Theorem I.** Let $M_n$ be the largest possible number of components on a tree of $n$ requests, and $M_n^{=}$ the corresponding maximum at equal heights. For $n\ge4$ and $n\ge7$ respectively,
$$
 \begin{aligned}
 2^{\lfloor(n-2)/2\rfloor}-1 &\le M_n\le n\,2^{n-2},\\
 2^{\lfloor(n-4)/3\rfloor}-1 &\le M_n^{=}\le n\,2^{n-2}.
 \end{aligned} \tag{S1}
$$
Thus each count grows as $2^{\Theta(n)}$. The lower bounds hold with integer lengths scaled sufficiently to resolve the indicated intervals. In these examples the lengths require growing precision and the individual relative gains can be very small. The result gives a worst-case obstruction to listing the full dependence on memory. It gives no hardness claim for one specified budget.

For the upper bounds, the resource peak of each order at work $W$ is attained at one of its requests. For any particular request there are only $2^{n-1}$ choices of the earlier set. Swapping the earlier and later sets leaves (C1) unchanged, giving at most $2^{n-2}$ distinct peak candidates per request. The function $D$ is nonincreasing and constant between successive possible peak thresholds, taking the new value at a threshold. $O$ is nonincreasing, so a fixed level of $D$ contains at most one component or part of a component. After the final threshold $D=O=O_\infty$.

## 1. A family of budgets indexed by subsets

Normalize $H=1$. Use $m\ge1$ groups indexed from 0 to $m-1$ and write
$$
 q=8(m+1),\quad N=q^m,\quad
 \beta=\frac{1}{40mN},\quad
 p_i=\beta(N+q^i),\quad d_i=\frac{p_i}{100mN}.
$$
In particular $P=\sum_i p_i<1/20$. Each group consists of an initial part of $s$ requests and one heavy request. A separate central pair has terminal lengths $1/5$, sharing a path to depth $4/5$. Its average rate is $r=3/5$. Add $t$ independent unit-length requests at the root to reach the desired total count.

**Arbitrary heights.** Take $s=1$, $n=2m+2+t$, $t=0$ or $1$. Group $i$ has its own root branch shared through depth $p_i$. Its initial request has height $r-d_i$. Its heavy request has height $p_i+4/5$. Use $c=0$.

**Equal heights.** Take $s=2$, $n=3m+4+t$, $0\le t\le2$. All $m$ groups share a common stem of depth $c=1/10$. An additional initial pair shares this stem, then follows its own branch and has terminal lengths $1/100$. After the stem, group $i$ shares a further $p_i$. Its two initial requests stay together to depth $7/10+2d_i$. The heavy request diverges from them at $c+p_i$. Every path has height one.

In both constructions all lengths are positive. The central pair and any independent unit requests diverge at the root from all other groups.

## 2. A cost and a peak for every subset

For $S\subseteq\{0,\ldots,m-1\}$ postpone just the initial groups indexed by $S$ past the central pair. The extra pair on the shared stem, if present, comes first. Within each side of the central pair, serve initial groups in decreasing index order. Serve all heavy jobs after all initial groups, sorted by marginal length, and any independent unit jobs last. Keep each pair consecutive.

To justify this comparison, assign each group's shared charge to its initial part, and the stem charge $c$ to the additional first pair when present. Moving these charges later if needed can only lower cost. Average each pair, restoring the minimum positional correction as in Theorem A. The additional pair has rate $0.505$. Each initial group has rate $r-d_i$. In the equal-height construction, for example, its two charges are $0.9,0.3-2d_i$. The heavy rates are $4/5$ at arbitrary heights and $0.9-p_i$ at equal heights.

Consequently the empty subset gives an optimum of first-use latency, denoted $F_0$. For a general $S$ the first-use latency is $F_0+L(S)$, where
$$
 L(S)=2s\sum_{i\in S}d_i+
 s^2\sum_{\substack{i\in S,\ j\notin S\\ i>j}}(d_i-d_j).
 \tag{S2}
$$
The terms count inversions against the central pair and across the two sides respectively. The **extra** token requirement of this order is
$$
 B(S)=c+\sum_{i\notin S}p_i.                               \tag{S3}
$$
At the central pair all these prefixes must survive and the active path has height one. Elsewhere the budget suffices. At arbitrary heights any noncentral group path plus all other shared branches uses less than one. At equal heights the stem is on the active path throughout the other group visits, with off-path length at most $P<c$. By the time any independent final jobs are visited, no other branch is pending.

### Strict order of all subset values

Order the subsets by increasing cardinality, breaking ties by the largest index at which membership differs, with the subset containing that index coming later. Both $\sum_{i\in S}p_i$ and $L(S)$ are strictly increasing in this order. For the first quantity, $\sum_{i<m}q^i<N$ and every power dominates all preceding powers. For the second, remove its common positive scale factor $\beta/(100mN)$. The result is
$$
 2s|S|N+\sum_{i<m} a_i(S)q^i ,
$$
where
$$
 a_i(S)=
 \begin{cases}
 2s+s^2\#\{j<i:j\notin S\},&i\in S,\\
 -s^2\#\{j>i:j\in S\},&i\notin S.
 \end{cases}
$$
Across any two subsets the difference in a coefficient has magnitude at most $2s+2s^2m$. Since
$$
 (2s+2s^2m)\sum_{i<j}q^i<2s q^j\qquad(0\le j\le m),
$$
cardinality dominates. At equal cardinality the coefficients above the largest differing index agree, since they depend on unchanged higher memberships and the total count. At the differing index the gain is at least $2s$. This proves strict increase.

Write the ordered subsets as $S_0,\ldots,S_l$, where $l=2^m-1$, and set $F_j=F_0+L(S_j)$ and $B_j=B(S_j)$. Then
$$
 B_j-B_{j+1}\ge\beta,\qquad
 F_l-F_0=2s\sum_i d_i<\beta/4.                              \tag{S4}
$$
The second bound follows from $s\le2$ and $P<1/20$. In particular the entire variation of first-use costs on this list is smaller than the least change of storage between successive entries.

## 3. The exact intervals

Consider budgets $B_l=c\le b\le B_0=c+P$. No cost above $F_l$ is needed. An order competing at this level must have the extra stem pair first when present, keep each pair together, and put all heavy and independent jobs last in sorted rate order. Indeed separating a pair adds at least $0.3$ to its positional correction. An inversion involving the initial stem pair or moving a heavy request before an initial group or the central pair costs more than $0.08$ in averaged rates. Distinct heavy rates differ by at least $\beta$, and each is separated from the final unit jobs by at least $0.1$. Each of these losses exceeds (S4).

Any remaining order determines a subset of postponed groups. For that subset, the least possible first-use cost is (S2) plus $F_0$ and the required peak remains (S3) regardless of the within-side order. This proves that on $B_{j+1}\le b<B_j$ the value of $D(b)$ is $F_{j+1}$.

What is the unrestricted latency on this interval? Any subset earlier than $S_j$ would require at least $\beta$ of rebuilding, since all shortages at the central pair must be paid later. Any subset later than $S_j$ already costs at least $F_{j+1}$. The only remaining candidate is $S_j$, with shortage $B_j-b$. Define
$$
 w_j=\begin{cases}
 1+t,&s=1,\\
 1+t+\min\{i:i\notin S_j\},&s=2 .
 \end{cases}
$$
The complement is nonempty. In the first case the heavy jobs tie and a heavy request from the complement can be put last among them. In the second their order is decreasing in index, so $w_j$ is the number of jobs still unfinished at the last heavy visit from the complement, including that visit.

To improve on $F_{j+1}$ less than $\beta/4$ of repeated work is permissible by (S4). In particular a whole required prefix of length $p_i$ cannot be lost, and in the equal-height case its stem cannot be cut either. Thus any missing length at the central pair must be restored by a heavy request from the complement, at completion weight at least $w_j$. Whenever the resulting bound is competitive it is attained by shortening just the last such prefix by $B_j-b$, and paying the shortage at that visit. All other steps still fit. Therefore, including endpoints in the expression for $O$,
$$
 O(b)=\min\{F_{j+1},F_j+w_j(B_j-b)\},
 \qquad B_{j+1}\le b\le B_j .                            \tag{S5}
$$

The strict price intervals in this range are exactly
$$
 \left(B_j-\frac{F_{j+1}-F_j}{w_j},B_j\right),
 \qquad 0\le j<2^m-1.
$$
The price increases strictly on each interval and equals one at each endpoint. Multiplication by a sufficiently large common integer puts capacities inside each interval as well as at its endpoints. This proves (S1). $\square$

The [integer checks](cache_switch.py) verify the changing costs and thresholds on the actual hierarchies, and independently optimize both objective values at endpoints and interior capacities on small instances.
