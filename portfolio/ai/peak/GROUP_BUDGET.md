# Bounded fanout with simultaneous one-tick overruns

Use the [shared-page model](SHARED.md) with at most $D$ users per static page. Allow up to $\Gamma\ge1$ distinct jobs each to run one extra tick and require joint upper-length feasibility of every set of at most $\Gamma$ jobs. The selected cohort must be safe under any permitted extension set. The [unrestricted formula](BUDGET.md) treats another regime of the same question.

## 1. Exact threshold at two completion times

**Theorem 17.** With at most two distinct nominal completion times, some batch of size $m$ requires at least $k\ge1$ omissions if and only if $m\ge F(k)$, where
$$
 F(k)=
 \begin{cases}
 \max\left\{k+\Gamma,\ (q+1)(k-1)+1\right\}, & k\le\Gamma,\\[3pt]
 (q+1)k+\displaystyle\sum_{r\ge0}
 \big[(q+1)(k-\Gamma-r\Gamma D)-q\big]^+,&k>\Gamma .
 \end{cases}                                                       \tag{G1}
$$
The upper certificate holds for the general private charges in [Section 1 of the shared-page model](SHARED.md). The examples use the physical page formula at every $B\ge2$ and have no imposed static-page floor. At $\Gamma=1$ this specializes to Theorem 9.

### Necessity

Keeping any $\Gamma$ jobs is safe. Also the latest-deadline rule in Proposition 9a gives at most $\lceil m/(q+1)\rceil$ omissions, since joint feasibility covers rows without nominal survivors. This proves necessity when $k\le\Gamma$.

Let $k>\Gamma$, with $a$ early and $b$ late jobs. Both counts are at least $k$, since omitting either type entirely works. At the single mixed row let $G$ count rising late jobs, $s$ the nominal slack and $W$ the preceding early private cost plus all distinct early-only static pages. As in (C2), $W\le G+s$.

Partition the early jobs into groups of size at most $D$ by their maximal early-only user sets with singletons as needed. For each group collect its early-only static pages plus all private costs at the preceding tick in excess of $q$ per member. Write the resulting totals in decreasing order as $V_0,V_1,\ldots$, padding with zeros. Thus
$$
 W=qa+\sum_i V_i .
$$
The increment from any extension set is at most $\Gamma(q+1)$ plus the sum of $V_i$ over groups represented among the extending jobs. It is also at most $W+\Gamma$.

For $\ell\ge0$ write
$$
 T_\ell=\big[(q+1)(k-\Gamma-\ell D)-q\big]^+ .
$$
When $T_\ell>0$, omit the first $\ell$ groups, padding to $j=\ell D$ early omissions. Also omit $l=k-1-j\ge\Gamma$ late jobs, choosing rising jobs first. If $l>G$, the private savings $ql+G$ already cover any deficit, since $W+\Gamma-s\le G+\Gamma$. Thus $l\le G$ and the late savings are at least $(q+1)l$. Failure of this choice requires
$$
 \Gamma(q+1)+\sum_{i=\ell}^{\ell+\Gamma-1}V_i
 \ge s+(q+1)l+1,\qquad
 \sum_{i=\ell}^{\ell+\Gamma-1}V_i\ge s+T_\ell .                    \tag{G2}
$$
Use the disjoint windows $\ell=0,\Gamma,2\Gamma,\ldots$ with positive right-hand terms $T_\ell$. The first absorbs the slack. Comparison with $W\le b+s$ gives $m\ge(q+1)k+\sum_rT_{r\Gamma}$.

### Sufficiency

Throughout, use $k$ early jobs of deadline 1 and $b=m-k$ late jobs of deadline 2. All can extend. Give every job residual length $B-1$, so that its private charges at the first three ticks are $q,q+1,q+1$.

If $k\le\Gamma$, take no static pages and $C=\max(qm,(q+1)b)$. Since $b\ge\Gamma$, all joint checks hold. With $k-1$ omissions, extending every surviving early job makes the load $(q+1)(m-k+1)>C$. Omitting the early jobs suffices.

If $k>\Gamma$, partition the early jobs into consecutive groups of size $D$ except possibly the last. Give group $i$, starting from zero, its own prefix of
$$
 H_i=\sum_{r\ge0}(T_{i+r\Gamma}-T_{i+r\Gamma+1})
$$
complete pages. All late jobs have zero static pages. The differences in this formula are nonnegative and nonincreasing, so the $H_i$ are nonincreasing. They vanish whenever $iD\ge k$. By telescoping,
$$
 \sum_{i=\ell}^{\ell+\Gamma-1}H_i=T_\ell,\qquad
 \sum_i H_i=\sum_{r\ge0}T_{r\Gamma}.
$$
Take $C=(q+1)b$. The first nominal row fits by (G1), and the second is full. Any $\Gamma$ jobs at tick 2 together use at most
$$
 \Gamma(q+1)+T_0=(q+1)(k-1)+1\le C,
$$
since $b\ge k$. All other joint rows fit as well.

Omit $j$ early and $l=k-1-j$ late jobs. If $l<\Gamma$, all $l+1$ surviving early jobs can extend and their private pages already defeat the attempt. Otherwise at least $\Gamma$ early jobs remain. Write $j=\ell D+v$, with $0\le v<D$. At most $\ell$ full-size groups can have disappeared. If no additional group disappears, the largest $\Gamma$ remaining prefix lengths, padded by zeros, sum to at least $T_\ell$.

The only other possibility is that $\ell$ full groups and a final short group of size $z\le v$ have disappeared. That short group, at index $i$, has $H_i=T_i=[(q+1)(z-\Gamma)-q]^+\le(q+1)v$. Thus in either case the remaining $\Gamma$ largest lengths sum to at least $T_\ell-(q+1)v$. Choose one extending job from each of the positive groups in this sum and fill out to $\Gamma$ extensions arbitrarily. Their increment is at least
$$
 \Gamma(q+1)+T_\ell-(q+1)v=(q+1)l+1.
$$
This exceeds the savings. Omitting all $k$ early jobs succeeds. $\square$

## 2. Arbitrary deadlines and a prompt floor

Now impose a complete static-page floor $P\ge0$. Put
$$
 A=q+1+P/D,\qquad X=m/(\Gamma DA),\qquad Z=\sqrt{2\Gamma Dm/A}.
$$

**Theorem 18.** Under the physical page formula the worst omission count over arbitrary deadlines is
$$
 Z+O\!\left(\Gamma D(1+X^{1/3})\right).
$$
The constant is absolute. Two deadlines suffice for the matching lower bound. With two deadlines the error reduces to $O(\Gamma D)$, even for the more general private charges. Thus the leading coefficient is sharp whenever $X\to\infty$.

We detail the changes to the [one-overrun proof](SHARED_EXT.md). No independence among jobs is assumed.

### A single mixed row

Use the full group partition, $s,W,G,b,\gamma=G/b$ and $R=q+\gamma+P/D$ as in Section 1 of that proof. Give each group a weight equal to its early private cost at $t-1$ plus all exclusive static pages of its early jobs. These weights sum to $W$. Order them from largest to smallest, appending zeros. If $k$ omissions are needed at this row, both early and late counts are at least $k$.

Omit the early members of the first $\ell$ groups, padding to $j=\ell D<k$ early omissions. Omit $l=k-1-j$ late jobs using the same decreasing group fractions, rising members first within the last group. These late omissions save at least
$$
 (q+\gamma)l+P(\lfloor l/D\rfloor-\Gamma)^+\ge Rl-(\Gamma+1)P
$$
against any extension set, as it can restore pages in at most $\Gamma$ groups. Its increment before omissions is at most $\Gamma$ plus the weight of the next $\Gamma$ groups. Thus failure forces that window of weights to sum to at least
$$
 s+R(k-1-\ell D)-(\Gamma+1)P+1-\Gamma .
$$
Take disjoint windows as in (G2), using those with positive bound even when $s$ is removed. Since $W\le G+s$, the first window absorbs $s$. Integrating the decreasing positive part gives
$$
 G\ge\frac R{2\Gamma D}
 \left[k-1-\frac{(\Gamma+1)P+\Gamma-1}{R}\right]_+^2 .
$$
The estimate is trivial if no such window exists. As $G/R\le m/A$, this yields $k\le Z+1+(\Gamma+1)D+\Gamma$. The tested windows give a constructive bound, by taking the first successful choice or omitting one whole side.

### All releases

At job $i$'s one possible overrun row, use the original nominal slack $s$ and number $f_i$ of its pages absent from that nominal row. Set
$$
 x_i=(f_i-s/\Gamma)^+,
$$
using zero for jobs without an option. For any extension set the pressure above capacity is at most its private charge plus the sum of its $x_i$. Indeed its extra static pages count no more than the sum of its $f_i$, and at most $\Gamma$ shares of the slack were subtracted. The pressure is also at most $m$ by comparison with the preceding nominal row.

Let $J\ge2$ be an integer. Run the same two passes with thresholds $P_1=m/(\Gamma J)$ and $P_2=m/(\Gamma J^2)$, selecting $\Gamma J$ whole groups of latest qualifying deadlines per pass, or all qualifying groups if fewer.

* Through the first cutoff the selected jobs save more than $m$ static pages. Among remaining jobs above $P_1$ only ties at the cutoff can matter. Fewer than $\Gamma J$ groups can have such ties. Otherwise choose one member above $P_1$ per tied group at that release. Their $f_i$ count disjoint static pages totaling at most $G+s$ by (S2), and subtracting $s/\Gamma$ at least $\Gamma$ times leaves at most $G\le m$, contradicting the threshold. Omit all the tied groups.
* Through the second cutoff the new omissions save more than $\Gamma P_1$ static pages and at least $\Gamma J a(t)$ private pages, where $a(t)=q+\lfloor(t-1)/B\rfloor$. This covers the remaining pressure there since $Ja(t)\ge a(t)+1$. Use the single-row certificate above at the second cutoff's release. Take unions of the omitted sets.

If a pass exhausts all qualifying groups no cutoff is needed for that pass. For remaining rows the pressure is at most $\Gamma(a(t)+1+P_2)$. Either omit $\lceil\Gamma P_2/q\rceil+2\Gamma$ latest jobs or, when $P>0$, omit $\lceil\Gamma P_2/P\rceil+2\Gamma$ whole groups of latest surviving deadlines. Each rule works whenever a nominal survivor remains, by the private and static savings in [Section 2](SHARED_EXT.md). Otherwise use joint feasibility. The cheaper rule costs at most $3m/(AJ^2)+3\Gamma D$. Summing and taking $J=\max(2,\lceil X^{1/3}\rceil)$ proves the upper estimate.

### Matching lower examples

For a target of $k\ge1$ omissions put
$$
 e=D(\lceil k/D\rceil+\Gamma-1),\qquad b=m-e .
$$
Give the $e$ early jobs deadline 1 in full groups of size $D$. Early group $i$, indexed from zero, receives a separate shared prefix of
$$
 H_i=P+\lceil A(e-iD)/\Gamma\rceil
$$
pages. The other jobs have deadline 2 and are grouped in sets of $D$ except possibly the last, each such group receiving its own prefix of $P$ pages. Use residuals $B-1$ and capacity $C=(q+1)b+P\lceil b/D\rceil$. Require
$$
 m\ge(q+1)e+\sum_{iD<e} H_i.                                   \tag{G3}
$$
This covers nominal tick 1 and gives $b\ge qe+\sum H_i$. In particular $b\ge\Gamma$. At tick 2 any $\Gamma$ jobs fit since the early static pages cost at most $\sum H_i$, the late static pages at most $P\lceil b/D\rceil$ and the private cost at most $(q+1)\Gamma$. Other joint checks follow directly.

If $j$ early and $l=k-1-j$ late jobs are omitted, at least $\Gamma$ groups among the first $\lfloor j/D\rfloor+\Gamma$ early groups remain nonempty. Each has
$$
 H_i\ge P+A(k-j)/\Gamma .
$$
Extend one job from each of $\Gamma$ such groups. Their static pages alone cost at least $\Gamma P+A(k-j)$, strictly exceeding the possible late-job savings of at most $(q+1)l+P\lceil l/D\rceil\le Al+P$. This proves a loss of at least $k$.

Finally,
$$
 (q+1)e+\sum_i H_i
 \le A\left(\frac{e^2}{2\Gamma D}+\frac52 e\right)
 \le\frac{A(k+4\Gamma D)^2}{2\Gamma D}.
$$
The first bound sums the arithmetic progression using $(P+1)/D\le A$. The second uses $e\le k+\Gamma D$. Thus every positive integer $k\le Z-4\Gamma D$ is attainable. $\square$
