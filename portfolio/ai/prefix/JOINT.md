# When two individually adequate cache budgets conflict

A service may have independent limits on path handles and on token memory. Keep all definitions from [the finite-cache proof](CACHE.md), imposing both limits at every service. Both schedules start empty. Let $D_{k,b,\delta}$ and $O_{k,b}$ denote the corresponding constrained and unrestricted minima. Drop $\delta$ at zero. The resource bounds are $k$ slots and $(1+b)H$ total tokens. First-use latency $O_\infty$ is a common lower bound.

We call a budget **ideal** on a given tree if it permits latency $O_\infty$. Any schedule with this latency builds every edge exactly once. Even one positive rebuild adds to some completion relative to the same order at first-use cost. In particular an ideal budget eliminates the latency price of minimum work. The converse may fail if the resource restricts both optima equally.

Two facts can coexist. In the worst-case bounds the larger of the two separate penalties sets the scale. On an individual tree there can be a strictly positive penalty when *each budget by itself attains first-use latency*.

## 1. Worst-case prices under both constraints

Write $R_s,R_t$ for the separate slot and token price suprema over $n$-leaf trees with height floor $\rho H$ and work allowance $\delta$. Write $R_{s,t}$ for the corresponding joint supremum.

**Theorem F.** Uniformly for $k\ge1$, $b\ge0$, $0\le\rho,\delta\le1$,
$$
 R_{s,t}\asymp\max(R_s,R_t).
 \tag{J1}
$$
Here the comparison concerns the ratios themselves, with absolute constants. The separate scales are (C9) and (C10). At zero allowance, over arbitrary heights, the joint price is identically one on every tree precisely when $n\le2k$ and $b\ge b_n$. At equal heights the condition is $n\le3k+1$ and $b\ge b_n^{=}$. The exact extra-memory thresholds are in (C6) and [Theorem E](EQUAL_CACHE.md).

*Proof.* The lower constructions for both (C9) and (C10) compare with a one-path schedule feasible under either restriction. They remain lower bounds for the joint price. The work-allowance bound and the depth-first upper bounds also apply jointly.

For a first simultaneous construction, take an optimal first-use order with $H=1$ and $k\le n$. Take the initial part ending by reference time $b$ and write $N$ for the number of remaining leaves. Mark the intersection of the union of this initial part and the union of paths to the final $k-1$ leaves of the entire order. This is rooted, covered by at most $k-1$ paths, and of length at most $b$. Keep the built part of this marked tree. Use one active path for each unmarked component in an uninterrupted depth-first block.

Process every unmarked component that meets the initial part at its first occurrence there. Visit any marked leaves of that initial part in their relative order among these blocks. Then finish the untouched components. Every unmarked component processed in the first phase contains **none** of the final $k-1$ leaves. Otherwise its first unmarked edge belongs to both unions defining the marked region. Thus if $V$ is the sum of the lengths of those components, every one of their edges was first built with at least $k$ jobs unfinished, giving $O_\infty\ge kV$. Every initial-part leaf completes by its reference time plus $V$, since all marked ancestors paid by then are also paid by its reference completion. Everyone finishes by $W$. The construction fits both budgets and
$$
 D_{k,b}\le O_\infty+nV+NW.
$$
Use $O_\infty\ge Nb$ and $O_\infty\ge W^2/2$. For $b>0$ this gives an upper ratio $1+n/k+\sqrt{2n/b}$. When $k>n$ the token-only construction applies.

For a second construction, take the height-sensitive slot algorithm in the proof of (C9) with $k'=\min(k,1+\lfloor b\rfloor,n)$. Its total memory is at most $k'\le1+b$. To see that the two constructions suffice, first take $b\le\rho$. The depth-first ratio $\min(n,\sqrt{2n/\rho})$ is of the token scale. When $b>\rho$, write
$$
 S=\max(\sqrt{n/k},\sqrt{n(1-\rho)/\rho}),\qquad T=\sqrt{n/b}.
$$
The first construction costs $O(\max(1,n/k,T))$, the second $O(\max(1,S,T))$. Taking the better result and also using the bounds $n$ and $1+1/\delta$ gives (J1). As before, ratios and reciprocals with zero denominators in these estimates use infinity.

For the exact no-penalty region, every first-use optimum meets both stated thresholds. Failure of the slot condition is witnessed by the one-path unrestricted comparators for Theorem A. If the slot condition holds but the token condition fails, the lower examples for the token threshold use an ideal order with shortened prefixes. That order already fits in the available slots before shortening. No extra path is needed to rebuild a truncated suffix. This proves necessity. $\square$

## 2. The smallest instance with individually ideal budgets and a joint penalty

**Theorem G.** Fix $k\ge2$. The smallest $n$ admitting a tree and a token budget for which each limit is ideal in isolation yet $D_{k,b}>O_{k,b}$ is
$$
 2k+2\quad\text{at arbitrary heights},\qquad
 3k+2\quad\text{at equal heights}.                 \tag{J2}
$$
For $k=1$ the token cap is redundant. In the examples below we give both joint optima on an interval of budgets, including the exact transition from equality to strict loss and back.

### Why one fewer request cannot suffice

If $n\le2k$, or $n\le3k+1$ at equal heights, every ideal order fits in the slots by Theorem A. A token-ideal order therefore works under both restrictions. Only $n=2k+1$ at arbitrary heights needs attention.

Fix an optimal first-use order $\pi$ with feasible token peak. If it violates the slot budget, the counting proof of Theorem A gives $k$ disjoint pairs, a middle singleton $z$, one earlier visit and one later visit to each pair. For each pair call its common root path its stem. Let $P$ be the union of these stems. Each request has a private terminal part beyond its pair stem, or for $z$ beyond its intersection with $P$. All these parts have positive length and are exclusive to their respective leaves. In particular the common path of a pair cannot contain a branch point to $z$ or a different pair at its terminal vertex, since the maximal live edge actually has exactly two descendants.

Number the pairs in order of their later visits under $\pi$. Call these later requests the partners and their private lengths $a_j$. The private length of the earlier request in each pair is strictly smaller than $a_j$. Indeed its charge within the subtree entered by the maximal off-path live edge includes that positive entering edge, and by Section 2 of the finite-cache proof the charge is at most $a_j$. Every optimal order must serve this shorter member before its partner by exchanging their positions otherwise. Define $q$ as the private length of $z$. After the first $k$ visits of $\pi$ all remaining tails are independent and ready, giving $q\le a_1\le\cdots\le a_k$. Write $P_j$ for the union of stems of pairs numbered $j$ through $k$, with $P_1=P$. During the visit to partner $j$ in $\pi$ the whole of $P_j$ is still needed alongside its private tail. Its token peak is therefore at least
$$
 \max_{1\le j\le k}(|P_j|+a_j).                              \tag{J3}
$$
Here and below absolute value bars on a union of edges denote length.

We claim that **every** optimal first-use order has peak at most (J3). At any position of such an order let $U$ include the active and later requests. Let $Q$ be the union of their paths after removing private parts. Write $t_i$ for the private length of active leaf $i$ and $A$ for the set of edges required at that service by (C1), including its full path. Then for every $j\in U$,
$$
 |A|\le |Q|+t_j .                                           \tag{J4}
$$
Indeed $A$ is contained in $Q$ together with the active private part. A violation requires $j\ne i$ and $t_i>|Q\setminus A|+t_j$. Exchange $i$ and $j$. At every prefix from the earlier position through the one just before the later position, its original path union contained $A$, since every live edge had already been reached. Replacing $i$ by $j$ adds at most $|Q\setminus A|+t_j$ and removes at least $t_i$. Every one of these cumulative first-use completion costs strictly falls, a contradiction.

Up to and including $z$ apply (J4) with $j=z$ and $Q\subseteq P$. Subsequently take the smallest index $j$ of a pair still having an unfinished visit. Its partner is unfinished by the ordering just proved, and $Q\subseteq P_j$. This proves the claim. In particular if the slot limit is ideal in isolation, its ideal order fits any token budget permitting $\pi$. No joint conflict is possible at this size.

### Witnesses at both minimum sizes

Normalize $H=1$. Set $g=k-2$ and use $g$ auxiliary branches plus two main branches. All root branches are disjoint from each other. A pair with terminal length $x$ has height one and a common path of depth $1-x$. A depth always refers to distance from the root.

* An auxiliary branch has a common prefix of depth $0.12$. It contains a heavy request of height one and an initial group. At arbitrary heights this group is a singleton of height $0.20$. At equal heights it is a pair with terminal length $0.02$.
* One main branch contains an initial group $X$, a heavy request $X'$ of height one, and a further group $Z$. All share the path to depth $0.30$. The paths to $X$ and $X'$ stay together until depth $0.40$. At arbitrary heights $X,Z$ are singletons of heights $0.55,0.85$. At equal heights they are pairs with terminal lengths $0.10,0.40$ respectively.
* The other main branch contains a pair $Y$ with terminal length $0.10$ and a heavy request $Y'$ of height one. Their common prefix ends at depth $0.12$.

Put
$$
 \begin{aligned}
 b_- &=0.22+0.12g,& b_+&=0.40+0.12g,\\
 L&=\begin{cases}0.05&\text{arbitrary heights},\\0.10&\text{equal heights},\end{cases}
 &w&=\begin{cases}2&k=2,\\1&k>2.\end{cases}
 \end{aligned}
$$
On the interval $b_-\le b\le b_+$ both separate budgets are ideal and
$$
 \begin{aligned}
 D_{k,b}&=O_\infty+L\,\mathbf1_{\{b<b_+\}},\\
 O_{k,b}&=O_\infty+\min\{L,w(b_+-b)\}.
 \end{aligned} \tag{J5}
$$
Thus the strict price interval is $(b_+-L/w,b_+)$. Its endpoints are rational and scaling gives examples in integral tokens.

### Proof of the witness costs

Assign the common charges of each branch to its initial group. The depth-$0.30$ stem goes to $X$ even when a request from $Z$ came earlier. This idealized accounting can only reduce latency, by postponing costs. Average each designated pair and restore its minimum positional correction as in Theorem A. The resulting per-request rates are

| Group | Arbitrary heights | Equal heights |
|:--|--:|--:|
| Auxiliary initial groups | $0.20$ | $0.51$ |
| $X,Z,Y$ | $0.55$ | $0.55$ |
| $X'$ | $0.60$ | $0.60$ |
| Remaining heavy requests | $0.88$ | $0.88$ |

The best first-use latency is attained by sorting these rates, keeping each pair together and putting $X$ before $Z$. In fact any order whose first-use cost is **less** than $O_\infty+L$ must obey all these conditions.

* Splitting a designated pair adds at least $0.15$ to its positional correction. This minimum occurs for $Z$ with charges $0.70,0.40$.
* With contiguous groups, inverting an auxiliary initial group against one of $X,Z,Y$ costs at least $0.35$ at arbitrary heights and at least $4(0.55-0.51)=0.16$ at equal heights. Moving $X'$ ahead of one of $X,Z,Y$ incurs at least $L$ by counting the inversions, and other inversions across distinct rates involving a heavy request cost at least $L$ as well.
* Putting $Z$ before $X$ costs at least $0.30$ due to the postponed common charge.

After the auxiliary initial groups, the order $Y,X,Z$ fits the separate token cap throughout. The largest possible off-path amount while building $Z$ is $0.12g+0.12+0.10=b_-$. Earlier and later visits also fit, since $X'$ is the first subsequent heavy visit. The order $X,Z,Y$ fits in $k$ slots with no token restriction. Hence both separate budgets are ideal.

With the two limits together and $b<b_+$ none of these sorted orders fits at work $W$. When $Y$ precedes $Z$, $Z$ requires its own slot alongside $g$ auxiliary prefixes and one each for $X'$ and $Y'$. When $Y$ follows $Z$, its active path requires extra memory $0.12g+0.40=b_+$. A jointly feasible minimum-work order uses $Y,X,X',Z$ instead, then all other heavy jobs. The visit to $X'$ completes that pair of groups before $Z$ starts. The common depth-$0.30$ stem remains on the active path until $Z$. The sole rate inversion costs $L$. This proves the first line of (J5).

For the second line, when $Y$ precedes $Z$, one of the off-path prefixes during $Z$ must be absent. Even the shortest part off the active path needed by the omitted branch costs at least $0.10$ to rebuild. This alone adds at least $L$. For $X,Z,Y$, during $Y$ the total missing length from the $X'$ and auxiliary prefixes is at least $b_+-b$. With $k=2$ this missing length must all be restored at $X'$, which has completion weight two. For $k>2$ the weight is at least one. Whenever $w(b_+-b)<L$, the resulting bound is attained. For $k=2$ shorten the prefix for $X'$ just before $Y$. Otherwise shorten a single auxiliary prefix by $b_+-b<0.10$, saving the corresponding heavy request for the very end. The full path of $X'$ needs only the auxiliary and $Y'$ prefixes off it, totaling at most $0.12g+0.12$. All services fit, and the one required rebuild pays exactly the stated surcharge. For larger deficits use the minimum-work order. This proves (J5) and the minimum sizes. $\square$

## 3. Equality of the two costs is weaker than an ideal budget

Suppose instead that each separate test reports **zero price**, so $D_k=O_k$ and $D_b=O_b$. These equalities alone need not imply even the minimum sizes in Theorem G.

**Theorem H.** For every $k\ge11$ the smallest number of requests at arbitrary heights admitting zero price under each single limit and strictly positive price under both is $2k+1$. For $k=2,3,4$ the smallest number is $2k+2$. We do not determine the answer here for $5\le k\le10$.

For the general lower bound, when $n\le2k$ the slot limit is redundant. At any step one need only keep off-path prefixes that have been used and will be used again. Their maximal endpoints are covered by the maximal live paths in (C1), of which there are at most $\lfloor(n-1)/2\rfloor$. This applies even to policies willing to rebuild.

### A small-slot obstruction

Let $n=2k+1$. A strict joint loss under the two equalities requires
$$
 D_{k,b}>\max(D_k,D_b)
$$
by monotonicity of the unrestricted optima. In particular every minimum-work token optimum must violate the slots. Fix one such order $\pi$. Again there are $k$ distinct pairs, the singleton $z$ at the middle, and their stems and private lengths. The members of each pair are the only two descendants of that pair's entering live edge.

Suppose $k\le4$. The first member of each pair in $\pi$ has private length at most that of the later member. Otherwise exchange those two members at positions $u<v$ with private length difference $d>0$. The first-use latency drops by $(v-u)d$. Only the service at $v$ could now exceed the token budget, by at most $d$. Indeed the intervening live prefixes are unchanged and the two private tails are never needed again by another request. At $v$ truncate other retained prefixes by the excess and rebuild when next needed. This is possible by removing tips of off-path branches, since the active path alone fits. The total extra work is at most $d$, all charged with weight at most $n-v$. The original order is optimal even allowing rebuilds under this cap. If $u=k$ then all pair stems were already required at that visit together with the longer private part. The later service cannot overflow after exchange. Otherwise $v-u\ge3$ while $n-v\le k-1\le3$. For these two bounds to tie the service at $v$ must have three partners yet to come. In case of a positive overflow, cut a positive part first from the final partner's exclusive entering edge, which has no other remaining use. This part is paid with weight one, making the total surcharge strictly less than $3d$. The exchanged order therefore gives a strict improvement in all cases, a contradiction.

The future individual increments of $\pi$ are sorted, including the singleton $z$. To see this, swapping an adjacent inversion advances the smaller charge at a weakly smaller peak. The larger charge then uses at most the original union of stems, and subsequent states are unchanged. A tie putting the first partner before $z$ would even avoid the slot violation. Thus the token budget of $\pi$ covers (J3) and $q\le a_1$ in its notation.

Take a minimum-work slot optimum $\sigma$, putting each shorter pair member first, with consistent labels at ties. This is possible because swapping members of a pair does not change which steps fit the slots. We show it fits the token budget too. The same (J4) exchange with the least pending partner after $z$ applies, since exchanging two visits after $z$ preserves slot feasibility. Indeed the only possible violation requires the middle position to be $z$, and when $z$ is there the first $k$ visits are unchanged. No other choice of $k$ disjoint two-leaf subtrees is possible on this tree. At $z$ the bound is immediate. Before $z$ a violation of the budget would force a strictly improving exchange with $z$ as in (J4). This exchange could break slot feasibility only if the active visit were in the middle position and the first $k$ visits contained one member of every pair. In that case every remaining increment is ready. The middle visit must be a least-cost partner, since any two partners in this suffix can be exchanged without putting $z$ in the middle. Its peak is then $|P|+a_1$, within budget. This proves $D_{k,b}\le D_k$, ruling out a strict joint loss at this size. Theorem G gives the first examples at the next size.

### A five-request example with many auxiliary pairs

For $k\ge11$ put $g=k-2\ge9$. The core has requests $0,\ldots,4$ of respective heights
$$
 901,\quad801,\quad150,\quad901,\quad794.
$$
Requests $0,1,4$ share length $530$, with $0,1$ staying together to depth $533$. Requests $2,3$ share length $100$. The root branches are disjoint. The total core work is $2384$. The following tiny enumeration is part of the proof and is reproduced in [the joint checker](cache_joint.py).

| First-use condition on the core | Least cost | One attaining order | Slots | Token peak |
|:--|--:|:--|--:|--:|
| None | 6276 | $2,4,1,0,3$ | 2 | 1001 |
| Peak at most 902 | 7234 | $0,2,4,1,3$ | 3 | 901 |
| Peak at most 902, excluding the preceding unique order | 7238 | $0,2,1,4,3$ | 2 | 901 |

Every order with first-use cost below $7234$ has peak at least $1001$. One direct recipe for verifying all values is to loop over the 120 permutations. Use the eight edges with descendant sets $014,01,23,0,1,2,3,4$ and lengths $530,3,100,368,268,50,801,264$. For each edge record the first and last positions $i,j$ of its descendants. Add its length times $6-i$ to latency and add its length to every storage entry from $i$ to $j$ inclusive, with positions starting at one.

Add $g$ separate auxiliary pairs at the root. Each pair shares length $\eta=1/g$, with a short request of height one and a heavy request of height $901+\eta$. Use token budget **902** including the active path. Define
$$
 A_g=902g(g+1)/2+g^2+2389g .
$$
The exact optima, shown after subtracting $A_g$, are

| Resource | Work fixed at $W$ | Work unrestricted |
|:--|--:|--:|
| $k$ slots | $6276$ | $6276$ |
| $902$ tokens | $7234$ | $7234$ |
| Both limits | $7238$ | $7234+1/g$ |

For a lower bound, assign each auxiliary pair's entry to its short request even if that postpones payment. All short charges equal one and all auxiliary heavy charges equal 901. Every core first-use increment lies between these rates. So the first-use latency is at least the latency of the projected core order plus $A_g$, attained by putting the auxiliary short jobs first and their heavy jobs last. Indeed the auxiliary-only contribution is $902g(g+1)/2+g^2$, and cross-delay in this sorted placement is $5g+2384g$. Any order incurs at least these terms, with the usual additional inversion costs for unsorted rates. The best core order in the table fits $k$ slots alongside the $g$ auxiliary prefixes, proving the slot row.

Here is why rebuilding cannot improve the token-only row. If the projected core has first-use latency below $7234$, at some core service it would need at least $1001$ tokens to avoid repeats. Even discarding all auxiliary state, at least 99 units of useful core prefixes are then missing. Every missing unit must be rebuilt at a later core service. Choose its next use and count its rebuild there. Each such use has core first-use increment at most 801, because it shares at least 100 with an earlier core request.

These rebuilds add at least 99 to core completions. For each auxiliary heavy visit there are two possibilities. If all these rebuilds precede it, its own delay increases by at least 99. Otherwise this heavy visit precedes at least one of the indicated core requests. The inversion against that request already costs at least $901-801=100$ in first-use cross-delay. These charges use distinct heavy visits and are additional to the lower bound $A_g$ plus the projected first-use latency. Thus the full cost is at least
$$
 A_g+6276+99(g+1)>A_g+7234 .
$$
The core optimum under the token limit attains $A_g+7234$ with the auxiliary jobs in sorted placement. During the core no more than $901+g\eta=902$ tokens are needed. The successive auxiliary heavy visits fit as their stored prefixes are released.

For a joint cost strictly below $A_g+7238$, the projected core order must therefore be $0,2,4,1,3$. Indeed an order of cost at least $7234$ with peak above 902 must have peak at least 903 by integrality. Even one unit of missing useful core work would incur at least $g+1$ additional cost by the same argument. A short auxiliary job delayed past any core visit, or an auxiliary heavy visit before completion of this core order, would cost more than four in cross-delay. In the latter case the last core increment is 801. Thus the core visit to request 4 encounters all auxiliary pairs open, together with the two core pairs. It needs an additional active slot. A complete off-path prefix must be absent, costing at least $\eta$ to rebuild. Dropping one auxiliary prefix there and paying $\eta$ again on the very last visit attains this lower bound. If repeats are disallowed, the third order in the table attains $A_g+7238$ with both budgets. This proves the last row and Theorem H. Multiplication by $g$ gives positive integer lengths throughout. $\square$
