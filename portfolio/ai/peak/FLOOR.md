# Very long prompts and the size of the smallest sharing group

Use the [shared-page model](SHARED.md), including the physical private charge with $B\ge2$ and floor $q\ge1$. Suppose each job has at least $P$ complete prompt pages. A minimum prompt length $p_0$ in tokens gives $P=\lfloor p_0/B\rfloor$. All examples below use residual length $B-1$ and can meet this token floor.

## 1. A single omission

**Proposition 13.** For $D\ge2$ and $m\ge2$, one omission always suffices if and only if $m\le q+1$. This equivalence holds at every prompt floor, however large.

*Proof.* Sufficiency is [Proposition 9a](SHARED.md). For $m\ge q+2$, form pairs, with a singleton if $m$ is odd. Give each pair or singleton its own prefix of $P$ complete pages. Designate a single early job, choosing the singleton if there is one. Give this job an additional
$$
 H=(q+n)(m-1)-qm
$$
complete pages used only by that job, with $n\ge m$ an integer. If the early job is a singleton, instead give it exactly $H$ complete pages in total. Take $n$ large enough that $H\ge P$. Write $V$ for the distinct static pages used by the other $m-1$ jobs.

Use deadlines 1 for the early job, $v=1+nB$ for one other job and $v+1$ for the remaining $m-2$ jobs. All can extend. Capacity is $C=V+(q+n)(m-1)$. The nominal first row costs $V+H+qm=C$. Ticks 2 through $v$ fit and tick $v$ is full. At $v+1$ the $m-2$ remaining jobs need at most $V+(q+n+1)(m-2)\le C$. Individual caps fit, including the early job whose second-tick private charge increases by just one.

Omitting any one later job leaves every static page active when the early job extends at tick 2. All pairs have at least one live member and any singleton is the extending job. Relative to the original first tick, $m$ private gains and the saving of $q+1$ pages give an excess of $m-q-1>0$. Omitting the early job instead leaves the extension at $v+1$ unprotected. Every job present at tick $v$ now gains one page and none of their static pages is freed. $\square$

In particular, for 32 jobs at $q=1$ the [one-omission guarantee without sharing](paper.md) based on 480 prompt tokens cannot be restored by a higher token floor if shared pairs are possible. The construction allows arbitrarily long nominal outputs. A context limit could exclude it.

## 2. A finite price for very large floors

Let
$$
 s=\lceil m/D\rceil,\qquad R=\lfloor m/s\rfloor,\qquad h=m-sR.
$$
Here $s$ is the least possible number of groups when each group has at most $D$ users.

**Theorem 14.** The following are exact worst omission counts over all admissible prompts, nominal deadlines and capacities under the respective conditions.

| Deadline restriction | Sufficient conditions on the parameters | Exact worst count |
|:---|:---|:---|
| At most two deadlines | $P+q\ge m-1$, $s\ge3(q+1)$ | $\lfloor m/s\rfloor$ |
| Any deadlines | $P\ge m^2$, $s\ge4(q+1)$ | $\lceil m/s\rceil$ |

These conditions are sufficient regimes, without a claim that the floor thresholds are necessary. The two upper bounds hold without the restrictions on $s$. For 32 jobs, $q=1$ and fanout three, the respective counts are 2 and 3 once $P\ge1024$. For fanout two both counts are 2.

### Upper bounds

Take the maximal nonempty static-page user sets and add singletons for uncovered jobs. Laminarity gives a partition into at least $s$ groups with disjoint static pages across groups. Let $G$ be a smallest group of size $r\le R$.

With two deadlines, omit $G$. At the only possible mixed row every job was active at the preceding tick. The omitted group removes at least $P+qr$ pages compared to that preceding nominal row. At most $m-r$ private pages can be gained by those remaining. This proves the first upper bound, even for the more general private charges in [Section 1](SHARED.md).

With arbitrary deadlines and $P\ge m^2$, omit $G$ and one job of latest deadline outside $G$, if any. Consider a possible mixed row $t$ with a nominal survivor. The latest job would be active then. Put $a=q+\lfloor(t-2)/B\rfloor$. This is the minimum possible private charge at $t-1$. If $a\ge m$, the latest job alone saves enough private pages from the nominal row at $t-1$ to cover any gains. Otherwise every remaining private charge at $t$ is at most $a+2\le m+1$. There are at most $m-1$ remaining jobs. Compare with the first nominal row, from which at least $P$ static pages have disappeared because $G$ is absent. This covers even the full private cost $(m-1)(m+1)$. So $r+1$ omissions suffice.

If $h>0$ this gives the asserted upper bound. If $h=0$ it suffices unless $r=R$. In the latter case there are exactly $s$ groups of equal size $R$. Omit the entire group containing a latest job. Whenever a nominal survivor remains that group was present at the preceding tick, so its savings cover all private gains.

### Two deadlines, lower bound

Use $h$ groups of size $R+1$ and $s-h$ of size $R$. These sizes respect $D$. Give each group its own common prefix of $P$ complete pages. A lower bound of one when $R=1$ follows by giving all jobs distinct prompts of $P$ complete pages with one early and $m-1$ late jobs, deadlines 1 and 2, and capacity $\max((P+q)m,(P+q+1)(m-1))$.

For $R\ge2$ let $k=R$. Put $k$ early jobs in two groups, with one early job in the first and $k-1$ in the second. In each of these mixed groups give the early jobs a further common prefix specific to that group, of
$$
 H=(q+1)(k-1)-q
$$
pages. All other jobs are late. Use deadlines 1 and 2. Every job can extend by one tick. The capacity $C=Ps+(q+1)(m-k)$ covers tick 1 because $m\ge(q+1)k+2H$ and is tight nominally at tick 2. Individual caps also fit. Indeed the larger cap is at most $P+H+q+1$ and $m-k\ge k$.

Fewer than $k$ omissions cannot erase a whole group, or remove all late members of two mixed groups, since those groups contain at least $k$ late jobs between them. If one group loses all its late members, extend an early survivor in that group. Otherwise extend any early survivor. All group prefixes of length $P$ stay live, and $H+q+1>(q+1)(k-1)$ defeats the private savings from the late omissions.

### Arbitrary deadlines, lower bound

The case $h=0$ follows from the two-deadline result. Suppose $h>0$, set $k=R+1$, and use the same group sizes as above. Call the groups of size $R$ small and the others large. We arrange $k$ early jobs as follows.

* If $h\ge2$, use two large mixed groups with 1 and $k-1$ early members.
* If $h=1$, use three small mixed groups with $2,2,R-3$ early members. Indeed $m>(s-1)D\ge(s-1)(R+1)$ implies $R\ge s-1\ge7$ in this case. Their late counts are $R-2,R-2,3$.

All other jobs are late. The mixed groups contain at least $k$ late members in every pair. Let $c$ be the number of mixed groups and give their early members $H=(q+1)(k-1)-q$ additional complete pages per mixed group as before. All groups have their own $P$ common pages. Add $u\ge0$ further common pages to one small group, before any early-specific branch there.

Write $b=m-k$ for the number of late jobs and $b'$ for the number of late jobs in large groups. In both cases $b'\ge2$. Choose an integer $n\ge m$ so large that
$$
 u=(q+n)b'-(q+1)b-(s-h)P\ge0 .
$$
Use deadline 1 for every early job and 2 for late members of small groups. Among late members of large groups, give one deadline $v=1+nB$ and the others deadline $v+1$. Every job can extend. Set
$$
 C=Ps+u+(q+1)b=Ph+(q+n)b' .
$$

The first row fits because $m\ge4(q+1)R\ge(q+1)k+cH$. Rows 2 and $v$ are nominally full, with the intervening nominal loads bounded by the latter. Every large group has a late member. At tick $v+1$ the nominal private load $(q+n+1)(b'-1)$ is at most $(q+n)b'$. The first two ticks and the last full tick also give the individual checks. In particular, an early cap is at most $P+u+H+q+1\le C$, a small-group late cap is at most $P+u+q+1$, and every large-group late cap is at most $P+q+n+1$.

With fewer than $k$ omissions, the same extension argument at tick 2 defeats any choice that leaves at least one member of every group. The only other choice is to omit precisely one small group of size $k-1$. It has no nominal members left at tick $v$ anyway. Extending the job of deadline $v$ keeps every page live that was used at $v$ and adds $b'$ private gains. The choice therefore fails. This proves the second lower bound. $\square$
