# When does a finite prefix cache eliminate the price of minimum work?

Even a short saved prefix can occupy a path slot. A memory cap charges only the distinct tokens it uses. We distinguish two physical restrictions on a path computation. One limits the number of simultaneous paths and the other limits the total number of distinct stored tokens. Both include the path being computed. Both permit discarding any unneeded information. No eviction rule or reset to an empty cache is imposed.

The distinction changes the scale of the latency price. With two path slots the worst ratio still grows linearly in batch size. With enough space for two longest paths measured in tokens, the worst ratio grows only as the square root. We give exact thresholds for zero price with either resource at arbitrary and at equal heights. These statements concern serial offline service with storage proportional to the chosen resource.

[The exact equal-height memory formula](EQUAL_CACHE.md) complements Section 4. [The joint-budget proof](JOINT.md) studies the two limits together. [The interval count](SWITCHES.md) is exponential in the worst case. [The complexity proof](HARDNESS.md) shows NP-hardness of both optimized costs, and of deciding whether a positive latency price exists, at any fixed positive rational extra-memory fraction. [The test record](CACHE_TESTS.md) gives the algorithms and the measurements, with a separate [source ledger](CACHE_SOURCES.md).

## 1. Model and prices

Keep the tree, batch and completion times of the [main paper](paper.md). Edge lengths are positive. Write $H$ for the greatest height, $W$ for the sum of edge lengths and $n$ for the number of leaves. A cache state is a rooted union of prefixes of paths already visited. One may shorten or remove any of them freely. Serving a leaf extends the longest available prefix to the whole path, at unit cost per unit of new length. During service the entire requested path must fit alongside anything else being kept. No speculative prefetch is allowed. Prefixes may end inside edges, or at token boundaries in the integer version.

* With $k\ge1$ **slots**, one slot holds the current full path during service, and at most $k-1$ other rooted paths may be kept alongside it. Any of the $k$ slots may survive to the next request, with the necessary evictions made before the next full path is needed. A slot limits a path handle. The lengths of its prefixes are unrestricted.
* With a **token cap** $(1+b)H$, $b\ge0$, charge the length of the union once, including the active path. There is no path-count restriction.

The [llama.cpp server documentation](https://github.com/ggml-org/llama.cpp/blob/2836c22f36f803f83b7bf6804f52f3d8ace96562/tools/server/README.md) distinguishes server slots, matching a prompt to a slot, the shared buffer and additional prompt storage. [vLLM](https://github.com/vllm-project/vllm/blob/04eaaa35cab637a65c5d659ab188c4c0a61fe6c7/docs/design/prefix_caching.md) describes reference-counted blocks, caching complete blocks, and least-recently-used eviction. The models isolate these resource counts in idealized serial execution. A physical slot can also schedule concurrent work. Compaction, lookup, copying, block granularity, model-dependent KV sizes, offloading and operating-system effects can all matter in service.

For either resource let $O$ be minimum total latency with no work restriction, $D_\delta$ its minimum with total work at most $(1+\delta)W$, and $D=D_0$. Both participants have the same resource and start empty. A depth-first order retains one path and has work $W$, which is minimal. The price is $D_\delta/O$. A single slot recovers the last-path service costs in the paper. In the notation of that paper, $D_\delta$ for a single slot is $O_\delta$. Height ratios are bounded below by $\rho\in[0,1]$ when every height is at least $\rho H$.

A useful lower bound $O_\infty$ on $O$ comes from retaining every prefix. For any order charge each edge only to its first descendant. A schedule using more work can only increase these cumulative costs for that order. An optimal order for this lower bound can always be found by finite enumeration. The underlying scheduling formulation is also classical. Give each edge a job of duration its length, with predecessors its ancestors and unit weight at the terminal edges only. A leaf order builds every new edge at first need. Conversely any precedence schedule can postpone earlier internal work to first use, preserving the terminal order and weakly improving every completion. This is the weighted completion problem with an outtree precedence constraint. Our comparisons use first-use costs and do not require an algorithm for that problem.

The first-use problem is a classical expanding search on a tree. See [Alpern and Lidbetter](https://doi.org/10.1287/opre.1120.1134) and the discussion of tree algorithms in [Griesbach et al.](https://arxiv.org/abs/2301.03638v3). For the outtree scheduling formulation see [Horn](https://doi.org/10.1137/0123021). Here is a constructive argument so that the upper bounds below can be used directly.

**Computing a reference order.** A block of jobs has rate equal to its total duration divided by its total completion weight. For a list of jobs, partition it into consecutive blocks with nondecreasing rates such that each block prefix has duration at least the block rate times its weight. This can be done by starting with single jobs and pooling adjacent inverted rates. The condition persists under pooling because an initial segment of the later block below the pooled rate is covered by the surplus from the full earlier block. Pure zero-weight blocks can use infinite rate, including for zero duration, and merge into a following block of positive weight. A terminal zero-weight suffix can be put last.

To merge independent lists, sort whole blocks by rate, respecting each list. For a proof, inside each positive-weight block replace each duration by its weight times the block rate. This can only decrease the delay to jobs of other lists at any intervening position, by the prefix property. Its effect on the sum for jobs inside the block is fixed by the list order. Sorting by rate minimizes the resulting cross terms pairwise and avoids all splits, proving optimality for the original durations.

Construct a canonical list for each subtree by merging its children's lists, then placing its own entering job first and pooling to restore nondecreasing rates. To justify using these lists even in a larger problem, fix any ordered list of external independent jobs. The claim by induction is that an optimum can respect the canonical order within the subtree. Starting from any optimum keep the entering job and earlier external prefix fixed. For each child in turn apply the inductive claim, holding the relative order of all other jobs in the suffix fixed. Their interleaving may change but the previously established orders within children persist. Merge the resulting child lists with the external suffix by the block rule. Break ties between children in the same fixed way as when building the canonical list. This proves the claim and gives a polynomial algorithm. At the root take the external list empty, and use the resulting leaf order. Postponing internal jobs to first use can only help. No novelty is claimed for the first-use algorithm.

### The exact resource requirement for an order

At the current request $\ell$ call an edge **live** if it has at least one descendant strictly before $\ell$ and at least one strictly after it. During service of $\ell$, take the union of all live edges and the full path to $\ell$. Parameterize an order by its successive positions. Then

$$
 \begin{aligned}
 K(\ell)&=1+\#\{\text{maximal live paths ending off the current path}\},\\
 B(\ell)&=h_\ell+\text{total live length off the current path}.
 \end{aligned} \tag{C1}
$$

A maximal live path here ends at a live edge with no live edge strictly below it. The peak of $K$ is the least slot count allowing this order at work $W$. The peak of $B$ is its least token cap at work $W$. Necessity follows because a dropped live prefix would have to be rebuilt. For sufficiency, after each service keep just the prefixes with at least one served descendant and at least one remaining descendant. That set is contained in the union just used and contains all previously used portions needed at the next service. Extending the next current path therefore attains (C1). The criterion does not charge for any already completed branch. In particular the working set can shrink after a service even if enough storage remains to keep the entire path.

## 2. Two exchange facts for an unlimited optimum

Fix an order attaining $O_\infty$. A subtree in this section includes its entering edge. Consider any subtree $A$ off the current path with earlier and later visits. Partition the full order into alternating nonempty blocks inside $A$ and outside $A$. Charge inside visits only the length paid in $A$, including its entering edge. After first entry the outside costs are exactly the ordinary first-use increments. Starting at the first inside block, the averages of these consecutive blocks, work divided by visits, are nondecreasing. Indeed, exchanging adjacent independent blocks lowers latency whenever their averages are inverted. For the very first inside block, moving the following outside block earlier may also advance some ancestor costs. Every outside visit still saves at least the inside work charged in $A$, while each inside visit is delayed by at most the outside block's original work. This proves the same inequality. The argument works for a prefix of the later block as well.

Let $e$ be a maximal live edge inside $A$, ending at depth $d_e$. Its first descendant after the present request has incremental cost $c_e\le H-d_e$. This increment is already available immediately after the last prior visit through $e$. No previously touched deeper edge can be on that future path, by maximality. We use two consequences of block exchange.

1. The total prior cost **inside $A$** is at most the number of prior visits there times $c_e$. Indeed, consider the outside block immediately before the inside block containing that next descendant of $e$. Its average is at most $c_e$. To see this, any prefix of the next block preceding this descendant must have average at least that of the outside block by exchange. If the outside average exceeded $c_e$, moving the descendant in front of the outside block and that prefix would strictly improve latency. Its unbuilt suffix is disjoint from them. This proves the bound on the outside average and hence on every earlier inside block.
2. Suppose the current path has at least one off-path live edge. Let $d$ be the deepest point of attachment of such an off-path branch to the current path. In the subtree $A$ beginning immediately beyond $d$ towards $\ell$, let $m$ be its total leaf count. For **each** maximal live edge $e$ off the current path,
$$
 h_\ell-d\le m c_e . \tag{C2}
$$
Indeed consider the inside block containing $\ell$ and the outside block containing the first future visit through $e$. The entire inside block containing $\ell$ has no request below $e$. The earlier visit through $e$ was before that block started. The same exchange with the future visit through $e$ bounds every inside average through the block of $\ell$ by $c_e$. The length charged inside the subtree by then includes the entire segment of length $h_\ell-d$.

We give two useful counts. For any maximal live edge $e$ there must be at least two leaves below it. At equal heights there must be at least **three**, of which at least **two** are earlier. In fact the first leaf in that subtree already costs at least $H-d_e$ plus the entering length of $e$ inside the subtree. One prior visit would contradict fact 1 with $A$ equal to the subtree entered by $e$. Also at equal heights $m\ge2$ in (C2), since an endpoint attached at depth $d$ has $c_e< H-d$. These arguments allow arbitrary branching and any initial positive edge lengths.

## 3. Exact thresholds for the slot model

Let $R_k(n)$ be the supremum of $D/O$ over positive length trees and $R_k^{=}(n)$ the same supremum with equal heights. These include the active path in $k$.

**Theorem A.** For arbitrary heights every tree has zero penalty exactly in the range $n\le2k$. With equal heights the corresponding range is $n\le3k+1$. At the first possible losses,
$$
 R_k(2k+1)=1+\frac{1}{(k+1)^2},\qquad R_k^{=}(3k+2)=1+\frac4{(k+1)(15k+14)}. \tag{C3}
$$
Furthermore, uniformly for all $n,k\ge1$,
$$
 \begin{aligned}
 R_k(n)-1&\asymp\frac{(n-2k)_+^2}{nk},\\
 R_k^{=}(n)-1&\asymp
 \sqrt{n/k}\left(\frac{(n-3k-1)_+}{n}\right)^2 .
 \end{aligned} \tag{C4}
$$
Here $\asymp$ means upper and lower bounds by positive absolute constant multiples, including zero when the displayed expression is zero. The estimates for large batches use Section 5.

The zero-price implications follow from (C1). A violation needs at least $k$ disjoint off-path maximal live subtrees plus the current request. At equal heights the counts of Section 2 require $3k+2$ leaves for a violation in an unlimited optimum. Thus in the two claimed ranges $D=O=O_\infty$.

### The first strict loss

At $n=2k+1$ a violation in an unlimited optimum is possible only at the middle position. The $k$ disjoint live subtrees are pairs with one earlier and one later visit each. Let the current singleton increment be $q$. The remaining $k$ visits have independent increments in nondecreasing order. Write $a$ for the first and hence smallest. We have $q\le a$ by optimality, since these are all ready after the first $k$ visits and their unbuilt suffixes are disjoint.

Interchanging the middle visit with the following one costs $a-q$. Interchanging it with the preceding one costs at most $q$. In the latter exchange the joint work through both is unchanged, and the new first increment of the pair is at most the sum of their original increments. Both modified orders are feasible at work $W$. Only the middle can violate (C1), and there one of the $k$ pairs is no longer open off the active path. No new off-path pair can cover its other member with the original singleton, since a subtree containing those two would contain the active member as well. Therefore
$$
 \frac{D}{O}-1\le
 \frac{\min(q,a-q)}{(k+1)q+k(k+1)a/2}\le\frac{1}{(k+1)^2}.
$$
The last ratio is maximized at $q=a/2$.

For sharpness start with $k$ disjoint root groups, each with a shared edge of vanishing positive length, a cheap leaf of vanishing terminal cost and a heavy leaf of terminal cost one. Add an independent leaf of cost $1/2$. As the small lengths go to zero, unrestricted cost approaches $(k+1)^2/2$ by serving all cheap leaves first. In a minimum-work order these cheap leaves cannot all precede the singleton and all heavy leaves follow it. Any inversion of the sorted costs $0,1/2,1$ raises total latency by at least $1/2$ in the limit. This proves (C3).

### The first strict loss at equal heights

For $n=3k+2$ equality in the counts of Section 2 is necessary for a violation. There are $k$ disjoint groups each with two prior visits and one future visit, and a group of size two containing the current request. These $k+1$ groups exhaust the leaves.

The two prior visits within each triple must be consecutive. If separated, the first alone would have inside work strictly greater than the next leaf's residual scale $H-d_e$ at the endpoint. The intervening outside block has average at least this first inside cost by exchange, and at most $H-d_e$ by moving the second leaf immediately after the first. Here no deeper edge can be common to all three by maximality of the endpoint, and the second leaf can use any additional prefix it shares with the first. This is impossible. Similarly the two leaves of the additional pair must be consecutive. If separated, its common entering segment gives a strictly larger first inside charge than its second charge, contrary to the two adjacent block inequalities. The first future job of each triple is ready after its two earlier visits.

Consequently before the additional pair the order consists of $k$ consecutive cheap pairs. Let $a$ be the smallest of the remaining $k$ individual increments. These increments are sorted, since the residual paths are independent. For each earlier pair its first charge within its triple is at least $a$, since the remaining single cost is $H-d_e$ and the component has a positive entering length. For the additional pair let $T$ be its joint work and $x$ its first charge. Then $x=H-d>a$ by considering an endpoint attached at maximum depth $d$.

Interchanging the additional pair with the first following individual costs $2a-T$. Moving the additional pair immediately before the preceding pair costs at most $2(T-a)$. Indeed let $s$ be the shared length first paid by that preceding pair and also needed by the additional pair. The two first charges in the swapped blocks transfer $s$ to the new first block. The change is twice $T$ minus twice the preceding pair's work exclusive of $s$, which is at least $a$. Both changes give minimum-work orders in $k$ slots. In the first, one full triple closes before the additional pair. In the second, that pair is complete before the last triple opens. Every previously opened triple, until complete, needs at most one retained path. Any live ancestor with only the additional pair or still-unopened last triple pending is then either on the path currently being processed or contains an open triple. This also follows directly from (C1).

The lower bound on $O_\infty$ charges $a$ at each earlier pair's first visit, $(k+1)T+x$ at the two subsequent positions and at least $ak(k+1)/2$ for the single increments. Hence
$$
 \frac DO-1\le
 \frac{\min(2a-T,2(T-a))}
 {a(5k^2/2+7k/2+1)+(k+1)T}
 \le \frac{4}{(k+1)(15k+14)}.
$$
The last bound is obtained at $T=4a/3$.

For sharpness take $k$ root branches of vanishing positive length. Each has an independent unit-height heavy leaf and two leaves sharing almost the whole unit path with vanishing terminal costs. Give the additional pair a common length of $2/3$ and two terminals of length $1/3$. All heights are one. In the limit each original pair has increments $1,0$, and the additional pair has $1,1/3$. Averaging a pair's increments lowers latency by half their difference times their positional distance. Thus sorting by averages $1/2,2/3,1$ and keeping each pair contiguous attains the unrestricted limiting minimum. For a minimum-work order, when the additional pair starts, either some heavy job has already finished or an entire original pair has yet to start. In the former case the two inversions against the additional pair cost $2/3$. In the latter case its first job inverts with both members of one original pair. Each of these two members either inverts with its second job as well or separates the additional pair and adds $1/3$ to its averaging correction. The combined excess is at least $2/3$. The denominator tends to $(k+1)(15k+14)/6$. This proves
$$
 R_k^{=}(3k+2)=1+\frac4{(k+1)(15k+14)}. \tag{C5}
$$

### Quadratic growth of the first losses

Here is a general repair of an unlimited optimum near either threshold. Stop at its first violation of (C1) for $k$ slots. Exactly $k$ incompatible maximal live subtrees are open at that step. There cannot be more, since the preceding steps fit in $k$ slots and retain all previously built prefixes still needed. A live subtree with just one future visit gives a **ready** job. Its entire remaining increment is disjoint from all other future increments. These jobs must appear in nondecreasing order of their costs in the remainder, by direct exchange.

With arbitrary heights put $r=n-2k>0$. The number $N$ of jobs from the violating position on is at most $k+r$. Among them at least $s=k-r+1$ are ready, because each live subtree uses one of the earlier leaves and one later leaf, the current job is outside them, and each additional future visit consumes another leaf. Suppose $r\le k/6$. Bring the first $r$ ready jobs to the front of this remainder in their existing order. They can all execute without new slots because each uses a distinct live subtree with just one pending leaf. Afterward at most $k$ jobs remain, so (C1) is satisfied throughout the rest. The total work stays $W$. If $a$ is the largest promoted increment, the latency increase is at most $r(2r-1)a$. Each promoted job passes only jobs outside the ready list and there are at most $N-s\le2r-1$ such jobs. The reference optimum has at least $s-r+1$ increments of at least $a$ on the ready list alone, so
$$
 O_\infty\ge a(s-r+1)(s-r+2)/2.
$$
This proves an excess ratio of order at most $r^2/k^2$.

At equal heights put $r=n-3k\ge2$. The two prior leaves per live subtree give $N\le k+r$ and again $s\ge k-r+1$ ready jobs. The same repair works for $r\le k/6$. As $r\le2(r-1)$, this gives the stated quadratic dependence. If there is no violation no repair is needed.

For the matching lower estimates when $n$ is at most a fixed multiple of $k$, first take $\lfloor n/2\rfloor$ disjoint pairs of the form used for (C3) and any remaining singleton of unit cost. In the limit the free leaves all precede the unit jobs in an unrestricted optimum. In a minimum-work schedule, before serving the first cheap leaf in the $j$th newly touched pair at least $(j-k)_+$ unit jobs must already have been processed, counting an earlier heavy visit to that very pair if necessary. Otherwise too many live prefixes would have been needed at first entry to that pair. More precisely, index the pairs by **first cheap visit**. Among the earlier $j-1$ pairs, all whose heavy job is still unserved need a separate slot at this visit. Thus at least $j-k$ earlier heavy jobs are forced. Each inversion adds one in latency. This gives at least $t(t+1)/2$ excess with $t=\lfloor n/2\rfloor-k$. For $n=2k+1$ use (C3).

At equal heights take $\lfloor n/3\rfloor$ unit-height groups each with one heavy leaf and two cheap leaves. Use a vanishing common entry cost and a vanishing terminal length on each cheap leaf, with the rest of its path common to its partner. Any other leaves have independent unit lengths. In the limit each cheap pair costs one for first access and zero for the next. Replace its two increments temporarily by $1/2$ each. This lowers latency by half their positional distance, at least $1/2$, with equality for adjacent pairs. Consequently the unrestricted limiting cost is attained by serving every pair consecutively before the heavy leaves. Each heavy job before the first access to a pair adds at least one to this minimum, by counting its two inversions against the two half costs. The same argument as above gives an excess of at least $t(t+1)/2$ with $t=\lfloor n/3\rfloor-k$. The unrestricted total is at most $n(n+1)/2$ in both constructions.

For $n=3k+2$ use (C5). These lower estimates combined with the upper bounds of Section 5 for $r>k/6$ and its large-batch examples prove (C4).

Whenever an edge tends to zero in the examples, feasibility of a minimum-work order is tested on the original positive hierarchy. The lower bounds pass to the limit by finiteness of the orders. An unrestricted comparator may repeat a vanishing length at vanishing total cost for each fixed batch. Rational examples scaled to positive integers have the same ratios.

## 4. Token thresholds and an exchange bound

For $n\ge2$ let $b_n$ denote the smallest **extra** cap in units of $H$ that removes the price of minimum work on every $n$-leaf tree. Thus the total storage is $(1+b_n)H$. Define $b_n^{=}$ analogously at equal heights.

**Theorem B.** The thresholds satisfy
$$
 b_n=\frac12\left\lfloor\frac{n-2}{2}\right\rfloor,\qquad
 \frac12\left\lfloor\frac{n-2}{3}\right\rfloor\le b_n^{=}\le\frac{n-2}{6}. \tag{C6}
$$
The equal-height bounds coincide at $n\equiv2\bmod3$. The [additional equal-height proof](EQUAL_CACHE.md) determines the exact threshold at every other size as well. In both cases one leaf needs no extra space.

### An upper bound on stored prefixes

Normalize $H=1$. Consider the live edges off the current path in an unlimited optimum. Call each subtree reached by leaving the current path at an off-path live edge a sector. Its attachment depth is $d_i$, and the greatest such depth is $d$. If there is no such edge there is no space requirement beyond the active path.

More generally take any subtree $A$ reached by a live edge off the current path, with its parent at depth $t$. Write $p_A$ for its total live length, $a$ for its number of previously served leaves, and $q$ for the number of maximal live endpoints inside it. Put $c=\min_e(1-d_e)$ over those endpoints. By Section 2 the cost previously paid in $A$ is at most $ac$, while the $q$ live paths in it each have length at most $1-t-c$ above their endpoints and below the parent of $A$. Hence
$$
 p_A\le \min(ac,q(1-t-c))\le \frac{a q}{a+q}(1-t).
 \tag{C7}
$$
At equal heights the earlier work also includes a length $1-d_e$ below each endpoint along at least one previously completed leaf. These $q$ extra paths are disjoint. This improves the first bound to $(a-q)c$.

The following integer version is useful. Assign every previously served leaf in $A$ to an endpoint $e$ whose live path agrees as far as possible with its own path. Break ties arbitrarily. Let $a_e$ count those assignments. An earlier leaf below an endpoint is assigned to it, so $a_e\ge1$, or $a_e\ge2$ at equal heights. We have
$$
 p_A\le(1-t)\sum_e f(a_e),\quad
 f(r)=
 \begin{cases}
 r/(r+1)&\text{arbitrary heights},\\
 (r-1)/r&\text{equal heights}.
 \end{cases} \tag{C8}
$$
To see this, let $g(r)=r$ or $r-1$ respectively. If $g(a_e)c\le(1-t)f(a_e)$ for all $e$, the result follows by summing and using the prior-work bound. Otherwise select any endpoint with the reverse strict inequality. Its entire live path within $A$ costs at most $1-t-c<(1-t)f(a_e)$, since $f(r)/g(r)=1-f(r)$. Remove this path. Each remaining live component is a subtree branching from it with parent depth at least $t$ and fewer endpoints. Every prior leaf in that subtree was assigned to one of its endpoints. The inherited counts after restricting assignments to its own prior leaves can only decrease. Use induction in each component and monotonicity of $f$. This proves (C8).

At equal heights $f(r)\le (r+1)/6$ for integers $r\ge2$, since $(r-2)(r-3)\ge0$. Each endpoint needs at least one future leaf. The sector budgets $a+q$ therefore sum to at most $n-m$, where $m\ge2$ counts the leaves of the current subtree from (C2). This proves the equal-height upper bound in (C6).

### The rounding of the unrestricted-height threshold

Now allow arbitrary heights. Write $h=h_\ell$ and let $N_i$ be the number of leaves in each sector. By (C7), its live cost is at most $N_i(1-d_i)/4$. Put $m_0=n-\sum_i N_i\ge m\ge1$, the number of leaves outside all sectors. The proposed total cap is
$$
 1+\tfrac12\lfloor(n-2)/2\rfloor.
$$
The integer rounding matters here. For $m_0\ge3$ the claim follows from $h+(n-3)/4$ immediately.

If $m_0=1$, at a sector attached deepest, (C2) gives $1-d_e\ge h-d$ for every endpoint there, so each live path below its attachment costs at most $1-h$. As each endpoint needs two leaves, that sector's bound is at most $N_i(1-h)/2$. When $h\ge1/2$ this saves at least $h-1/2$ against $N_i/4$ because $N_i\ge2$. When $h<1/2$ the current path itself is short enough. In both cases the total is at most $(n+1)/4$.

If $m_0=2$ and $n$ is even the basic estimate suffices. Otherwise some sector has odd size $N_i$. In that sector at least one endpoint path can be removed together with at least three leaves. Indeed, either an endpoint has at least three leaves below it, or every endpoint has exactly two and an additional leaf leaves the live tree along the path to some endpoint. Choose that path. Its length in the sector is at most $1-(h-d)/2-d_i$ by (C2). Remaining live components in that sector account for at most $N_i-3$ leaves and use at most $(N_i-3)/4$ space by (C7). Thus the odd sector uses at most
$$
 N_i/4+1/4-(h-d)/2-d_i .
$$
Other sectors use at most $N_j/4-N_j d_j/4$. The subtractions for attachment depths sum to at least $d/2$, since the deepest sector contributes either $d$ or at least $2d/4$. Total space including the current path is at most $h+(n-2)/4+1/4-(h-d)/2-d/2\le(n+1)/4$. This establishes the unrestricted upper threshold.

### Strict loss below the thresholds

The following argument also explains why storing only useful prefixes does not remove the effect. All heights are normalized by the longest path. Let $j=\lfloor(n-2)/2\rfloor$ for arbitrary heights or $j=\lfloor(n-2)/3\rfloor$ for equal heights. Suppose $0\le b<j/2$, so $j\ge1$. Give each of $j$ groups an entering edge of length $p>b/j$, where $p<1/2$ and $p$ will decrease to $b/j$. Include a heavy leaf of total height one in each group.

For arbitrary heights add one short leaf per group, with height $p+\epsilon<1/2$. For equal heights instead add two leaves sharing the path up to depth $1-\epsilon$, both with terminal length $\epsilon$. Make one additional independent pair of unit-height leaves with terminal lengths $2\epsilon$, sharing all the preceding path. Any remaining leaves are independent unit jobs. Choose fixed $\epsilon>0$ small enough for all $p$ sufficiently close to the indicated limit. In particular require $(1+2\epsilon)/2<1-p$.

Under first-use costs a heavy leaf within a group can be assigned its residual cost $1-p$, with the group's entering cost charged to its short leaf or cheap pair. If the heavy leaf actually appears first, this reassignment only decreases latency. Averaging each pair's first two increments lowers latency by at least their half difference, as in Section 3. Thus the unrestricted first-use lower bound is attained by serving all short leaves or cheap pairs first, then the independent pair, then the heavy leaves and any independent unit jobs. The first two levels are strictly separated from each other and from every later charge, uniformly as $p$ approaches the chosen limit. Every minimum-work order must invert at least two of these different levels. Otherwise, when the independent pair starts its unit path, $jp>b$ live length is required off it. Consequently $D$ exceeds $O_\infty$ by a fixed positive amount for all sufficiently close $p$.

The unrestricted policy with the same token cap can approach $O_\infty$. After each group's initial service retain only $b/j$ of its entering edge. These prefixes together consume at most $b$, even while processing the full independent pair. Rebuild the missing $p-b/j$ once per group during its heavy service. The extra latency is at most $nj(p-b/j)$ and tends to zero. This proves the strict losses claimed in (C6). The lengths can be rational and scaled to integers. For nonrational $b$, retain a rational amount slightly below $b/j$ and let it approach the same limit. The proof does not require eviction of any whole group when a smaller cut suffices.

## 5. Uniform prices with both a height floor and a work allowance

Use infinity for $1/\delta$ at zero and for terms with $\rho$ in a denominator at $\rho=0$. Let $0\le\delta\le1$, $0\le\rho\le1$. In this section suprema are over all $n$-leaf trees with shortest height at least $\rho H$. Normalize $H=1$.

**Theorem C.** With $k$ slots, the price has order
$$
 \sup\frac{D_\delta}{O}\ \asymp\
 \max\left(1,\min\left\{\frac nk,\
 \max\left(\sqrt{\frac nk},\sqrt{\frac{n(1-\rho)}{\rho}}\right),
 \frac1\delta\right\}\right).
 \tag{C9}
$$
With extra token storage $b$ times the maximum height, the price has order
$$
 \sup\frac{D_\delta}{O}\ \asymp\
 \max\left(1,\min\left\{n,\sqrt{\frac{n}{\max(\rho,b)}},\frac1\delta\right\}\right).
 \tag{C10}
$$
Constants are absolute. The height floor here is on whole prompts. A long common trunk can make the remaining suffixes arbitrarily uneven. In (C9) this matters even with several slots.

### Upper bounds common to both models

Use first-use costs for any reference order. Its latency is at least $W$, each completion costs at most one in new work, and its $i$th completion time is at least $W-(n-i)$. Summing the positive parts yields $O\ge O_\infty\ge W^2/2$. The height floor gives $O_\infty\ge n\rho$. A depth-first traversal finishes everyone by $W$, giving bounds of $n$ and $\sqrt{2n/\rho}$ on the price.

For $\delta>0$ take the longest initial part of an optimal schedule for $O$ whose actual work is at most $\delta W$. Keep all its actual cache choices. Serve the remaining requests in depth-first order using at most $W$ further work. The remaining reference completion times exceed $\delta W$, giving $D_\delta/O\le1+1/\delta$. An infimum can equivalently be used with arbitrarily close feasible schedules. This step uses the reference for the same resource.

### Token cap

For $b>0$ take the longest initial part of a first-use optimum with cumulative work at most $b$. Keep its entire union. If $N$ leaves remain, append them in restricted depth-first order. Newly built lengths still needed from this suffix always lie on the current path. At most $b+1$ is used, and total work is exactly $W$. Thus
$$
 D\le O_\infty+NW,\qquad O_\infty\ge Nb,\qquad O_\infty\ge W^2/2 .
$$
If $N>0$ these imply $D/O\le1+\sqrt{2N/b}$, proving the upper bound of (C10) with the preceding estimates.

### Slots and a protected subtree

It suffices to consider $1\le k\le n$. One may mark a rooted subtree covered by $k-1$ paths and keep its entire built portion. Each unmarked component, including its entering edge, can then be processed as one uninterrupted depth-first block using the remaining slot. A marked leaf may be served by itself.

First mark the union of paths to the last $k-1$ jobs in an unlimited optimum. Let $V$ be the total length of all unmarked edges. All are first paid with at least $k$ jobs unfinished, including the current job. Thus $O_\infty\ge kV$. Serve each unmarked component at its first occurrence in the reference, in one block. Marked leaves retain their positions relative to the first occurrences. For a given leaf, every marked edge charged by its new completion was charged by its old completion, since all leaves in an unmarked component have the same marked ancestors. Its completion is therefore at most its old completion plus $V$. We obtain $D/O\le1+n/k$.

A second choice exploits equal heights. Write $a=n/k$. Mark exactly the edges with more than $a$ descendant leaves. The maximal marked paths have disjoint terminal subtrees of more than $a$ leaves, so at most $k-1$ paths cover the marked edges. All leaves are in unmarked components of at most $a$ leaves each.

Initially assume all heights equal. Write $L_i$ for the common residual height in component $i$, measured from its attachment point, and $V_i$ for its work. Use an unlimited optimum as reference. Define $\theta=2\sqrt a$. Associate a time key with each component as follows.

* For $V_i\le\theta L_i$ use key $\theta u_i$, where $u_i$ is its first completion time in the reference. At that completion the internal charge is $L_i$.
* Otherwise take $v_i$ to be the first completion time at which cumulative reference work in the component reaches at least $V_i/2$. Use key $2v_i$. At least $V_i/(2L_i)$ of its leaves finish at or after $v_i$ since each contributes at most $L_i$ work and more than half the work remains immediately before this job.

Serve components in increasing key order. Through a key $t$, the first type costs at most $\theta(t/\theta)=t$ by charging their first entries by time $t/\theta$. The second type costs at most $2(t/2)=t$ by charging their aggregate half-work by $t/2$. The marked work costs at most $t$ by using the marked ancestors of first entries through reference time $t$. Thus every completion in a block has cost at most three times its key. The sum of keys times leaf counts in the first type is at most $\theta$ times their reference latency. For the second type,
$$
 2 n_i v_i \le (4 n_i L_i/V_i)\sum_{\ell\in i} C^\infty_\ell
 \le (4a/\theta)\sum_{\ell\in i} C^\infty_\ell.
$$
This gives a minimum-work order with latency at most $6\sqrt a\,O_\infty$.

For unequal heights truncate all paths at depth $\rho$, retaining the full hierarchy by giving lower edges zero length temporarily. The same construction applies to the truncated work. A zero-height component is of the first type. The clipped reference may be an optimum of the clipped instance or the original reference with its charges clipped. In either case its latency is at most the original unlimited optimum. Use the resulting order on the original hierarchy, still with no repetition. Let $V$ be the total length strictly below the truncation. Its additional latency is at most $nV$. Under any order, each job can contribute at most $1-\rho$ in first uses below the truncation and every completion is at least $\rho$ plus cumulative first uses of the lower part. Therefore for $0<\rho<1$,
$$
 O_\infty\ge n\rho+\frac{V^2}{2(1-\rho)},\qquad
 \frac{D}{O}\le 6\sqrt{n/k}+\sqrt{\frac{n(1-\rho)}{2\rho}}.
$$
Indeed the first completed path spends at least $\rho$ on the upper part. Summing the lower-part completion lower bounds $(V-j(1-\rho))_+$ over $j=0,\ldots,n-1$ gives the quadratic term. These estimates prove the upper bound of (C9).

All orders in these upper bounds can be constructed in polynomial time with the reference algorithm, except for the argument using the schedule optimal under its own resource at positive $\delta$. For that term use the geometric tree construction in [Section 4.2 of the manuscript](paper.md), which uses one path. Its comparison only uses a lower bound from the union length of the first $i$ requests in any schedule. It therefore gives the same order in $1/\delta$ under either resource. Select the best of the feasible constructions.

### Lower bounds with partial eviction allowed

We describe one family and then choose its parameters. Use $m$ groups, a multiple of 16, with numbers of leaves differing by at most one. Give every group $s\ge1$ heavy leaves and at least one cheap leaf. A trunk of length $1-T$ shared by all groups leaves height $T>0$ for the longest suffix. Omit the trunk when $T=1$. Within each group use an entering edge of length $pT$, then $s$ separate heavy tails of length $(1-p)T$. All its cheap leaves share the path to local depth $(d-e)T$ from the trunk, then have terminal length $eT$, where
$$
 e=n^{-4},\quad d>p+e,\quad p\le3/4,\quad d\le1,\quad d\ge 2e.
$$
Unary edges can be combined. The work satisfies
$$
 W\le (1-T)+T\{m(s+d)+ne\}.
$$
We use $m\le n/4$, $ms\le n/4$ and $1-T\le mT/16$. In particular $W\le4msT$. Serving all cheap groups consecutively before all heavy jobs is feasible under either resource even with one path. It keeps the trunk and spends at most one full local height per heavy job. Consequently
$$
 O\le n(1-T)+nT(md+ne)+(ms)^2T . \tag{C11}
$$

Examine any work-feasible order at the service of its $(ms/4)$th heavy leaf. At most $m/4$ groups can have been completed. For another already started group with work pending, its entire entering edge must still be available or the missing length will be paid again. At most $\delta W$ can be paid again over the entire order. In the slot model at most $k$ of these distinct group prefixes can be represented while retaining the current path. In the token model at most $b$ off-path length is possible since the heavy path has length one. Counting the current group separately for safety, the number of already started groups is bounded above by
$$
 m/4+1+\frac{\delta W}{pT}+
 \begin{cases}
 k & \text{slots},\\
 b/(pT)&\text{token cap}.
 \end{cases} \tag{C12}
$$
This accounts for partial truncations, since the **sum** of lost lengths must be rebuilt. If the last two summands are each at most $m/8$, at least $m/2-1$ groups are untouched, comprising at least $n/5$ leaves. They wait for at least $msT/16$ in heavy tails. We obtain
$$
 D_\delta\ge nmsT/80,\qquad
 \frac{O}{D_\delta}\le
 80\left\{\frac{1-T}{msT}+\frac{d}{s}+\frac{ne}{ms}+\frac{ms}{n}\right\}. \tag{C13}
$$

For the token model put $Q=\max(1,b)$ and $A=\max(\rho,b)$. The trivial bound one suffices when $n<65536 Q$ or $\delta>1/512$ since then the right side of (C10) is bounded by an absolute constant. Otherwise set
$$
 \begin{aligned}
 m&=16\lceil Q\rceil,\quad T=1,\qquad
 s=\max\left(1,\left\lfloor\min\left(\frac{\sqrt{n A}}m,\frac1{256\delta}\right)\right\rfloor\right),\\
 p&=8b/m+32\delta s+e,\qquad d=\max(\rho,p+2e).
 \end{aligned}
$$
These choices give $p\le3/4$, $m\le n/4$, $ms\le n/4$ and both last terms of (C12) at most $m/8$. Since $m\rho\le32 A$, $d/s=O(A/(ms)+\delta+e)$. If the work ceiling determines $s$, then $A/(ms)=O(\delta)$ because $A\le m$. Otherwise $A/(ms)\le2\sqrt{A/n}$. Also $ms/n\le m/n+\sqrt{A/n}=O(1/n+\sqrt{A/n})$. This proves (C10).

For the slot model take $n\ge65536 k$, $\delta\le1/512$, since otherwise the right side of (C9) is bounded. Set $m=16k$. We first obtain a bound at equal heights by taking
$$
 T=d=1,\quad p=1/2,\qquad
 s=\max\left(1,\left\lfloor\min\left(\sqrt{n/m},\frac1{256\delta}\right)\right\rfloor\right).
$$
Conditions for (C13) hold and the price is at least a constant times $\min(\sqrt{n/k},1/\delta)$. This suffices also when $\rho/(1-\rho)\ge k$ or $\delta\ge\sqrt{k/n}/512$, interpreting the height quotient as infinity at one.

In the remaining regime take
$$
 \begin{aligned}
 T&=1-\rho,\qquad s=\max(1,\lceil\sqrt{n\rho/T}/m\rceil),\\
 p&=32\delta s+2e,\qquad d=2p.
 \end{aligned}
$$
The common trunk enforces the height floor. Since $\rho/T<k$, we have $s\le1+\sqrt{n/k}/16$ and $1-T\le mT/16$. Now $p<1/2$, ensuring $d<1$, and both terms in (C12) are again at most $m/8$. In (C13) the first term is at most $\sqrt{\rho/(nT)}$, the second at most $64\delta+4e$, and the last at most $m/n+\sqrt{\rho/(nT)}$. This gives the lower bound in (C9) and completes the proof. $\square$

## 6. More space can open a gap

Both optimized costs are nonincreasing in the available resource. Their ratio need not be. For slots a five-leaf integer example has the following values.

| Slots | Minimum latency at work $W$ | Unrestricted latency |
|:--:|--:|--:|
| 1 | 170 | 170 |
| 2 | 163 | 160 |
| 3 | 158 | 158 |

The heights in order are $2,17,19,40,14$. Leaves one and two share length one. Leaves three through five share length eight, and four and five share length 13. Other pairs diverge at the root. The [finite checker](cache_check.py) tries every order and retained representative set. At two slots the unrestricted solution can drop the short prefix of the first pair, use both slots in the three-leaf branch, and rebuild the short prefix. In the minimum-work problem that option is unavailable. This example has the fewest possible leaves for a new penalty at two slots by Theorem A.

For tokens the phenomenon can occur arbitrarily many times even at equal heights.

**Theorem D.** For every positive integer $g$ there is a tree with $5g$ equal-height leaves such that, as the extra storage $b$ increases, the minimum-work price strictly exceeds one on exactly $g$ disjoint open intervals and equals one everywhere else. On each open interval the price is strictly increasing and returns to one at the right endpoint. The model permits arbitrary retention and truncation of prefixes.

*Proof.* Use unit heights and $g$ disjoint root branches or families of root branches. Write
$$
 \epsilon=\frac1{100g^2},\qquad r_j=\frac35+\frac{j}{10g},
 \qquad p_j=1-r_j,\quad 1\le j\le g .
$$
Family $j$ has three parts.

* Pair $A_j$ shares the path up to depth $1-u_j$ and has terminal costs $u_j=2(r_j-2\epsilon)-1$.
* A single leaf $F_j$ shares exactly the first $p_j$ with that pair.
* An independent pair $B_j$ shares its own path to depth $1-v_j$ and has terminal costs $v_j=2(r_j-\epsilon)-1$.

All lengths are positive, with $1-u_j>p_j$. As in Section 4, for a lower bound assign the shared entry of length $p_j$ to $A_j$ even if $F_j$ comes first. The pair increments in each family are then $1,u_j$ and $1,v_j$ with a remaining individual charge $r_j$. Average each pair and restore the minimum distance correction. The resulting ideal schedule, in increasing order of $j$, is
$$
 A_j,\quad B_j,\quad F_j ,
$$
with each pair consecutive. The three rates are $r_j-2\epsilon,r_j-\epsilon,r_j$. It attains $O_\infty$. Serving each family as $A_j,F_j,B_j$ instead uses just one path, builds every prefix once and increases the latency by $2\epsilon$ per family.

A single inversion between families in the averaged order costs at least $1/(10g)-2\epsilon>2g\epsilon$. Splitting a pair adds a distance correction of at least $3/10$. Serving $F_j$ before its own $A_j$ costs at least $p_j\ge3/10$ in the entry reassignment. Each of these exceeds the available excess $2g\epsilon$, so all can be ruled out for either optimum. Within a family, serving $B_j$ before $A_j$ adds $4\epsilon$ and is dominated by the one-path order. Hence it suffices to compare the two stated orders within each family.

In the ideal order $p_j$ off-path length is needed during $B_j$ to achieve work $W$. With extra space $b$ the minimum possible rebuild in this order is $(p_j-b)_+$, attained by keeping exactly the usable portion up to $\min(p_j,b)$. The rebuild occurs at $F_j$ with $w_j=5(g-j)+1$ leaves unfinished, including that leaf. The family prefixes are disjoint and may be released at family completion. It follows that
$$
 \begin{aligned}
 D(b)&=O_\infty+\sum_{j:p_j>b}2\epsilon,\\
 O(b)&=O_\infty+\sum_j\min\{2\epsilon,w_j(p_j-b)_+\}.
 \end{aligned} \tag{C14}
$$
The strict intervals are $(p_j-2\epsilon/w_j,p_j)$, disjoint by their spacing. Scaling by a common denominator and then by a sufficiently large integer puts integral capacities inside each interval as well as at the endpoints. $\square$

The construction concerns the number and direction of changes. Its gaps shrink with $g$. It gives no lower bound independent of $g$ on the size of every rise. [Theorem I](SWITCHES.md) uses subsets of delayed groups to obtain exponentially many intervals in a single tree.
