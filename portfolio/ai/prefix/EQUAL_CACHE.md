# The exact token threshold at equal heights

Retain the [serial prefix model](CACHE.md) and the notation of its Sections 1, 2 and 4. Write $b_n^{=}$ for the least extra space in units of maximum height that removes the latency price of minimum work on every equal-height tree. Thus at that threshold the *total* token cap is $(1+b_n^{=})H$. For $n=1$ there is no price. For $n\ge2$ define
$$
 T_2=\tfrac12\lfloor(n-2)/3\rfloor,\quad
 T_3=\tfrac23\lfloor(n-3)/4\rfloor,\quad
 T_5=\tfrac23\lfloor(n-5)/4\rfloor+\tfrac29 .
$$

**Theorem E.** The exact threshold is
$$
 b_n^{=}=\max(T_2,T_3,T_5). \tag{E1}
$$
The last term is strictly necessary at $n=13$, where the value is $14/9$ and the first two terms are $3/2,4/3$. The separate groups underlying $T_2$ and $T_3$ use sizes three and four. The third construction places a smaller five-request instance on a common stem. This allows its internal requests to use different marginal costs from the rest of the tree while the entire five-request block has a specified average cost.

We prove that every first-use latency optimum fits at the stated cap. As in the main resource proof, the lower examples force a positive penalty at smaller caps by choosing an instance for which only a small amount of work must be repeated to achieve a strict improvement.

## 1. A common bound on work per earlier visit

Normalize all heights to one. Fix a visit $\ell$ in an unlimited optimum, with a nonempty set of off-path live edges. Let $P$ be their combined length. Let $e$ index the maximal live endpoints there and put $c_e=1-d_e$, where $d_e$ is the depth of that endpoint. As in (C8), assign prior visits within each sector to endpoints whose live paths agree as far as possible with their own paths. There are $a_e\ge2$ prior visits assigned to each endpoint. Put
$$
 N=\sum_e(a_e+1)\le n-2 .
$$
One future visit is counted for each endpoint. The current subtree in (C2) accounts for at least two additional leaves.

For any subtree $A$ entered by an off-path live edge let its prior average be the total first-use work charged in $A$ on visits strictly before $\ell$, divided by their count in $A$. Include the entering edge and exclude ancestors. Define $C$ as the largest such average over **all** off-path live edges. By Section 2 of the resource proof, each such average is at most $c_f$ for every endpoint $f$ in that subtree. We will show
$$
 P\le\sum_e\min\{(a_e-1)C,1-C\}. \tag{E2}
$$

### No cheaper subset in a gap

Choose $A$ attaining $C$. Let $B$ be its last consecutive block of visits before $\ell$. Its average work inside $A$ is at least $C$ by the alternating-block exchange. Let $G$ be the jobs strictly after $B$ and strictly before $\ell$. None lies in $A$. For $X\subseteq G$ let $f(X)$ be the length of its union of paths still unbuilt immediately after $B$. This set function has diminishing returns, since an additional path pays only for previously absent edges.

Every nonempty $X\subseteq G$ has $f(X)\ge C|X|$. Suppose otherwise. Choose a nonempty $U\subseteq G$ of minimum ratio $\beta=f(U)/|U|<C$. Move $U$ as a subsequence, in its existing order, immediately before $B$.

* The delay to each member of $B$ is at most $f(U)$. Any fresh common ancestor of $A$ paid early would have been paid by the first job of $B$.
* At a moved job let $U'$ be the moved prefix through that job and $Y$ the unmoved jobs of $G$ preceding it originally. It saves at least the entire work of $B$ internal to $A$, plus
$$
 f(U'\cup Y)-f(U')\ge f(U\cup Y)-f(U)\ge\beta |Y|.
$$
The first inequality follows by diminishing returns. A moved path can share previously unpaid ancestors of $A$ but cannot use its internal edges.
* At an unmoved gap job with $U'$ originally preceding it, the delay is at most
$$
 f(U)-f(U')\le\beta(|U|-|U'|).
$$

The terms involving $\beta$ cancel over inversions of moved and unmoved gap jobs. The remaining change is at most $|B||U|(\beta-C)<0$. This contradicts optimality.

### Endpoints with a shorter remaining path

Call an endpoint short here when $c_e<C$. It cannot lie in $A$. All earlier visits through such an endpoint must belong to $G$. Indeed, if there were a visit through it before $B$, the first visit to it after $\ell$ would already be available with a disjoint increment $c_e$ before $B$. Moving this visit before $B$ would save time. The intervening blocks starting at $B$ have average at least $C$ by exchange, as does any prefix of the last outside block up to that visit, excluding the visit itself. This prefix bound follows by interchanging it with the preceding inside block. Thus the move strictly improves latency.

A short endpoint cannot be in the same sector as $A$. Otherwise take the subtree branching toward it at the lowest common ancestor of $A$ and the endpoint. Its parent has been reached by the end of $B$. The visits to that subtree within $G$ form a nonempty subset. Their first-use work relative to the end of $B$ is just their work within the subtree. They comprise whole prior blocks, each of average at most $c_e$ by Section 2 of the resource proof, contradicting the gap inequality.

Now choose any collection of sectors containing short endpoints, and take $X$ to be all their visits in $G$. In each such sector $i$ write $q_i$ for the number of these visits and $r_i$ for the smallest $c_e$ in it. Their work within that sector is at most $q_i r_i$ by the same block bound. The extra work to reach these sectors from the state after $B$ is at most the greatest attachment depth $D$ among them, since all attachments are on the current path. Consequently
$$
 \sum_i q_i(C-r_i)\le D . \tag{E3}
$$
Each short endpoint in these sectors accounts for at least two distinct visits in the corresponding $q_i$.

### Proof of (E2)

Select the endpoints with $a_e C\ge1$. The union of their off-path live segments has length at most their number times $1-C$. To see this, for each such endpoint the path in its sector has length $1-c_e$ less its attachment depth. The possible excesses $(C-c_e)_+$ sum to at most $D/2$ by (E3), using only sectors of selected short endpoints. If that set is nonempty at least one selected path pays the subtraction $D$. If it is empty there are no excesses.

After removing the selected paths, the remaining components are subtrees entered by live edges. In any such component let $a$ be its prior visit count, $q$ its endpoint count and $r$ its smallest $c_e$. The prior-work bound there is $a\min(C,r)$. This includes at least $qr$ below the live endpoints, giving live length at most $(a-q)C$. Indeed $a\min(C,r)-qr\le(a-q)C$. Each remaining prior visit was assigned to an endpoint of its component. Thus the remaining length is at most $\sum (a_e-1)C$ over the unselected endpoints. Adding the two estimates proves (E2).

## 2. The few count patterns that can matter

Put $n-2=3r+s$, $0\le s\le2$. We only need to consider $P>r/2=T_2$. The right side of (E2), viewed as a function of $C\in[0,1]$, is piecewise affine, vanishes at the endpoints and changes slope at reciprocals of the integers $a_e\ge2$. At $C=1/2$ it is at most $\lfloor N/3\rfloor/2$. At $C=1/j$ for $j\ge4$ each contribution is at most $3(a_e+1)/20$. In fact the ratio for a single term is maximized at $a_e=j$ and $(j-1)/(j(j+1))\le3/20$. For $N\ge20$ this gives at most $\lfloor N/3\rfloor/2$. For $N<20$ an elementary finite bound is
$$
 \max_{4\le j<N,\ 1\le q\le\lfloor N/3\rfloor}
       \frac{\min(N-2q,q(j-1))}{j}.
$$
Here $q$ counts endpoints, and take zero for the empty maximum. For $N=3,\ldots,19$ the values in order are
$$
 0,\ 0,\ 3/4,\ 4/5,\ 5/6,\ 1,\ 5/4,\ 3/2,\ 3/2,\
 8/5,\ 7/4,\ 2,\ 9/4,\ 9/4,\ 9/4,\ 5/2,\ 11/4.
$$
Only $N=5$ can exceed $r/2$, and then only at $n=7$. There is then just one endpoint, and the current subtree has size two. By (C2) that endpoint uses at most $(1-d)/2\le1/2$ length off the current path, where $d$ is its attachment depth.

It remains to consider $C=1/3$ as a possible maximizer of the bound. Let $l$ be the number of endpoints with $a_e=2$, and $h$ the number with $a_e\ge3$. Put $u=\sum_e(a_e-3)_+$ and $v=n-2-N$. At $1/3$ the right side of (E2) is $(l+2h)/3$. For it to exceed $r/2$ we must have
$$
 v+l+u<s,\qquad
 3r+s=N+v=3l+4h+u+v . \tag{E4}
$$
In particular $v+l+u$ is zero or one. If $v=1$, then $l=u=0$ and $n=4h+3$. Formula (C8) gives $P\le2h/3=T_3$.

From now on $v=0$. All leaves outside the earlier assigned leaves and one future leaf per endpoint belong to the current subtree, which has exactly two leaves. These two visits are consecutive, since otherwise the entering cost in their common path makes their first internal block average strictly higher than the second. All other future visits are individual jobs ready after the pair. By (C2) every endpoint satisfies $c_e\ge(1-d)/2$, where $d$ again denotes the greatest attachment depth on the current path. An endpoint in a deepest sector therefore uses at most $(1-d)/2$ length in that sector. Any other endpoint uses at most $(1+d)/2$ before subtracting its attachment depth.

### A deepest sector contains an endpoint with at least three assignments

First suppose $d\ge1/3$. Remove the path to one such endpoint in that sector. Its charge is at most $1/3$, a saving of at least $1/3$ compared to its individual upper bound in (C8). Apply (C8) to the remaining components as in its inductive proof. Since the original sum of individual bounds is at most $N/6$, this gives $P\le(N-2)/6\le T_2$.

If $d\le1/3$ and $h\ge2$, remove all $h$ paths to endpoints with at least three assignments. At least one of them has attachment depth $d$. Bound any remaining path by (C8). Then
$$
 P\le h(1+d)/2-d+l/2\le 2h/3-1/3+l/2\le T_2 .
$$
The middle inequality uses $h\ge2$ and the last uses $s\le2$. For $h=1$ the restrictions (E4) leave only $l=0$ in this case. A single endpoint in a deepest sector costs at most $1/2\le T_2$.

### A single endpoint with two assignments lies deepest

The remaining possibility in (E4) has $l=1$, $u=v=0$ and $s=2$. In particular $n=4h+5$ and $h\equiv2\bmod3$, so $h\ge2$. The deepest sector has one endpoint with two earlier and one later leaf, a triple. The other $h$ endpoints have three earlier assignments each. Let $D<d$ be their greatest attachment depth and $c$ the smallest of their $c_e$.

The high-count sectors together use at most
$$
 \min\left\{h(1-c)-D,\quad 2h/3-2D/3\right\}. \tag{E5}
$$
The first estimate adds their path lengths and subtracts at least one attachment depth $D$. For the second use (C8), charging at least one factor $1-D$ at the deepest of these sectors.

Let $p$ be the live length of the triple off the current path. Then $p\le(1-d)/2$ and the remaining individual visit there has cost $c_L=1-d-p$. The subtree reached by following the current path beyond depth $D$ contains exactly five jobs, the triple and the current pair. The first four of these jobs through the completion of the pair have paid at least $2-D-d$ inside the subtree. Indeed the current path needs $1-D$ and at least one earlier triple leaf needs a further $1-d$.

Consider the first future visit among the high-count sectors, of cost $c$ since the future individual jobs are independent and sorted. The last block inside the five-job subtree just before this visit has average at most $c$ by exchange. This next visit is ready before the block starts, since the block includes the current pair and every high-count endpoint has already been reached. The same bound holds for every preceding inside block by Section 2 of the resource proof. If the last triple visit is later, $2-D-d\le4c$. Otherwise $2-D-d+c_L\le5c$. In the second case $c_L\ge(1-d)/2$. We have respectively
$$
 p\le (4c+D-1)/2
 \quad\text{or}\quad
 p\le (5c+D-1)/3 .
$$
Add the first term of (E5) when $c\ge1/3$ and its second term when $c\le1/3$. In each case the resulting upper bound is largest at $c=1/3$ because $h\ge2$. This gives
$$
 P\le 2h/3+2/9=T_5 .
$$
This completes the upper bound in (E1).

## 3. Attaining all three lower thresholds

All constructions have unit heights. The $T_2$ construction was given in Section 4 of [the resource proof](CACHE.md). To obtain $T_3$ take $h=\lfloor(n-3)/4\rfloor\ge1$ separate groups. Each has a common edge of length $p<2/3$, one heavy leaf and three cheap leaves sharing a path to depth $1-\epsilon$. Give a further independent group of three leaves terminal length $2\epsilon$. Fill any leftover count with independent unit leaves.

The effective average rates of these three types are $(1+2\epsilon)/3$, $(1+4\epsilon)/3$ and $1-p$. For the last type use the residual cost of the heavy job, assigning the shared entry to the cheap group. Place any extra independent unit jobs last. For small enough positive $\epsilon$ the three rates are strictly increasing. To justify averaging, a group of three leaves with terminal length $z$ has charges $1,z,z$ at its visits. Replacing them by their average saves a positive amount at every intervening outside completion and changes the group's own total by a fixed amount independent of placement. Thus serving each group consecutively in order of the displayed rates attains the minimum first-use latency. Separating a group or inverting different levels gives a positive loss.

For $b<2h/3$ take $p$ decreasing to $b/h$ from above with $\epsilon$ fixed so the strict separations persist. The independent group requires the extra space $hp>b$ in an ideal order. Every schedule with work $W$ must lose a fixed positive amount as $p$ approaches the limit, whereas the unrestricted schedule can retain $b/h$ of each prefix and pay vanishing extra work. This proves the $T_3$ lower bound.

### A five-job block with a long shared stem

A calculation modulo 3 and 4 shows $T_5>T_2$ only when $n=4h+5$, $h\equiv2\bmod3$. In that case $T_5=2h/3+2/9$ and $T_5-T_2=1/18$. We need only treat $T_2\le b<T_5$.

Take $\gamma>0$ approaching $(T_5-b)/(h+1)$ from below. This limit is positive and less than $1/50$ since $h\ge2$. For each of $h$ outer groups use the four-leaf construction above with
$$
 p=2/3-\gamma,\qquad \epsilon=\gamma/10.
$$
The final five leaves share a stem of length $d=5/9$. All their remaining paths have length $T=4/9$. Beyond the stem give one pair terminal length $\gamma/2$, a second pair terminal length $\gamma$, and a single last leaf sharing $p_L=2/9-\gamma$ beyond the stem with just the first pair. Within this subtree after the stem, the effective rates for the first pair, second pair and last leaf are
$$
 2/9+\gamma/4,\qquad 2/9+\gamma/2,\qquad 2/9+\gamma .
$$
As in [Section 6 of the resource proof](CACHE.md), assigning the common charge to the first pair and averaging both pairs proves that this order is optimal within the block. The strict inequalities force both pairs to be consecutive and in the stated order.

Counting its stem, the whole five-job block has work $5/3+5\gamma/2$, hence average $1/3+\gamma/2$. Every nonempty proper subset has strictly larger average. In order of subset sizes one through four, work lower bounds are $1,1,1+2/9,1+4/9$. These follow since a triple outside a single pair needs at least one additional tail of length $2/9$, and four leaves meet both pair branches. The bounds suffice for $\gamma<1/50$.

This last observation justifies treating the block as one job with weight five when comparing its position with the outer groups. Replace the block's five increments by their average in the global schedule. At any outside completion occurring after some but before all five visits, this strictly reduces cumulative time. The change to the five visits' own sum depends only on their internal order, and is least for the internal optimum just proved. Thus a lower bound is attained by sorting the outer cheap groups, the five-job block, and the outer single jobs by their respective average rates
$$
 1/3+\gamma/15,\qquad 1/3+\gamma/2,\qquad 1/3+\gamma .
$$
In particular all ideal orders face off-path storage
$$
 hp+p_L=T_5-(h+1)\gamma>b
$$
when the second pair in the five-job block starts. The strict rate separations and the proper-subset margins stay positive in the limit. An order with no repeated work must lose a fixed amount in latency. An unrestricted order can instead keep all outer prefixes and shorten just the local prefix by $hp+p_L-b$. For sufficiently close $\gamma$ that shortage is smaller than $p_L$. The amount is rebuilt only on the last local job and tends to zero. All other steps fit since the $h$ outer prefixes themselves use less than $b$ off the active path. This proves the remaining lower bound and (E1). $\square$
