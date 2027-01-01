# How many admissions can a shared prefix cost?

The [unshared result](paper.md) gives a worst loss asymptotic to $\sqrt m$ when any one of $m$ outputs may need one extra token. Allowing several jobs to reference the same full prompt page changes the scale. A shared page is released only by its last user. One user continuing past the planned release can keep a large set of pages live.

Here is an exact bound with **two nominal completion times**. There is also a bound for any number of completion times. The comparison always uses a capacity at which the original launch fits. Sharing pages cannot increase the memory of a fixed schedule at a fixed time. It can reduce the nominal peak that determines the budget in this comparison.

## 1. Shared and private charges

All requests start together. One output token is produced per tick and charged before release. At most one request may run one additional tick. Each job at its upper length must fit by itself. A rejected job contributes nothing. For each job there are two kinds of pages.

- **Static pages** are present throughout its lifetime. Each such page costs one unit if any user is live. The sets of users are laminar, meaning that two sets are disjoint or one contains the other. Identical sets are allowed. At most $D$ jobs can reference each page. Complete pages of a shared prefix tree have this property.
- **Private pages** are charged separately. Each live job needs at least $q\ge1$ of them. The private charge is nondecreasing and can grow by at most one page per tick through its cap. The parameters $D,q$ are positive integers. The main case is $q=1$.

For $B\ge2$ tokens per page, one implementation charges every complete prompt page as static. For a prompt with $z$ tokens left over, $0\le z<B$, the private charge at tick $t$ is
$$
 q-1+\lceil(z+t)/B\rceil .
$$
The $q-1$ pages can represent additional fixed, nonshareable storage per live job. Partial prompt pages are private from the start. Neither allocator fragmentation nor dynamic recomputation is included. The main example uses no extra storage.

## 2. Exact worst case at two completion times

Let $F_{D,q}(1)=2$. For $k\ge2$ put
$$
 F_{D,q}(k)=(q+1)k+\sum_{\ell\ge0}
 \big[(q+1)(k-1-\ell D)-q\big]^+ . \tag{C1}
$$
The sum has only finitely many positive terms.

**Theorem 9.** Among batches with at most two different nominal completion times, some batch of $m$ jobs needs at least $k$ omissions for robust admission if and only if
$$
 m\ge F_{D,q}(k).
$$
The bound applies to every private charge satisfying Section 1. The examples realizing it use the page formula there at any fixed $B\ge2$ and deadlines 1 and 2. The theorem is a worst-case statement over prompts and capacities.

In particular, with one private page initially,

- at $D=1$, $F_{1,1}(k)=k^2+1$ for $k\ge1$,
- at $D\ge k-1$ and $k\ge2$, $F_{D,1}(k)=4k-3$,
- for fixed $D,q$ the worst loss is asymptotic to $\sqrt{2Dm/(q+1)}$. This follows by bounding the sum in (C1) by the area of a triangle with an error of order $k$.

| Users per static page, at most | 1 | 2 | 3 | 4 | 5 | 32 |
|:---|---:|---:|---:|---:|---:|---:|
| Worst loss for 32 jobs, $q=1$ | 5 | 6 | 7 | 7 | 8 | 8 |

### Necessity

A single job always fits and a batch with one deadline has no mixed row of ordinary and extended jobs. In the two-deadline case let $a$ jobs be early and $b=m-a$ be late. Write $t$ for the tick just after the early deadline. This is the only possible mixed row. The overrun of a late job after the last deadline is safe by individual feasibility. Omitting all early or all late jobs therefore suffices. If at least $k\ge2$ omissions are required, both $a,b\ge k$.

Let $s\ge0$ be spare pages at tick $t$ with the $b$ late jobs alone. Let $G$ be the number of late jobs whose private charges rise at this tick. At tick $t-1$ let $W$ be total private pages of the early jobs plus the number of distinct static pages used only by early jobs. Nominal feasibility at $t-1$ gives
$$
 W\le G+s\le b+s. \tag{C2}
$$

For each early job $i$, let $u_i$ be its private charge at $t$ plus its number of early-only static pages. This is exactly the increment when that job alone is added to the nominal late schedule at $t$. Giving all early jobs a one-tick option is harmless for an upper bound if the option is individually feasible. For a job with no option, one may instead set $u_i=0$. In either case
$$
 u_i\le W-q(a-1)+1\le s+G+1.
$$

Sort early jobs by decreasing $u_i$. For each $j=0,\ldots,k-1$, try omitting the first $j$ and $l=k-1-j$ late jobs, choosing rising late jobs first. The late omissions save at least $ql+\min(G,l)$ **private** pages, regardless of which static pages the extended job shares with them. This argument compares the full late set plus the extending job with the same row after omissions. Static memory cannot increase on deletion.

If $l>G$, the saving is at least $G+1$ and the schedule is safe. Otherwise the saving is at least $(q+1)l$. By the assumption of failure at $k-1$ omissions, necessarily $l\le G$ and
$$
 u_{j+1}\ge s+(q+1)(k-1-j)+1 . \tag{C3}
$$
All costs are integral.

The maximal nonempty early-only user sets are disjoint by laminarity. Make these sets into groups, adding a singleton for every uncovered early job. Each group has size at most $D$. Every early-only static page belongs to exactly one group. The group of job $i$ pays at tick $t-1$ at least $q$ per member plus $(u_i-1-q)^+$ extra pages. Indeed job $i$ alone already uses at least $u_i-1$ private or early-only pages. Take only the largest excess in each group. The $(\ell+1)$-st largest group maximum is at least the excess at rank $\ell D+1$ whenever that rank exists, since $\ell$ groups cover at most $\ell D$ jobs. Hence
$$
 W\ge qa+\sum_{0\le\ell D<k}
 \big[s+(q+1)(k-1-\ell D)-q\big]^+ . \tag{C4}
$$

When $k\ge2$, the first summand in (C4) absorbs the whole slack $s$ of (C2). Dropping $s$ from the remaining summands and using $a\ge k$ proves (C1) as a necessary lower bound on $m$.

### Sufficiency

Let $k\ge2$ and $m\ge F_{D,q}(k)$. Use $a=k$, $b=m-k$ and $C=(q+1)b$. Every job starts with $q$ private pages and has $q+1$ at the second tick. The late jobs need the same number at tick three. All have residual prompt length $B-1$. Group the early jobs in order in consecutive groups of $D$, except possibly the last. In group $\ell$ starting from zero, let all members share a group-specific prefix of
$$
 H_\ell=\big[(q+1)(k-1-\ell D)-q\big]^+
$$
complete pages, with no other shared pages. The late jobs need no static pages.

The tick-one charge $qm+\sum H_\ell$ is at most $C$ by (C1). The second nominal tick is exactly full. Individual caps fit, since $b\ge k$ and $q+1+H_0=(q+1)(k-1)+1$. Suppose $j$ early jobs and $k-1-j$ late jobs are omitted. An early job among the first $j+1$ remains. Extending it adds at least
$$
 q+1+H_{\lfloor j/D\rfloor}>(q+1)(k-1-j).
$$
This exceeds the released late-job charge. No choice of $k-1$ omissions works. All $k$ early omissions do work.

For $k=1$ take one early job, $m-1$ late jobs and no static pages. Set $C=\max(qm,(q+1)(m-1))$. Everyone fits nominally and individually, but an overrun of the early job increases the second-tick load to $(q+1)m>C$. This finishes the proof. $\square$

### A 32-job example with arbitrarily long prompts

At $B=16$, $D=32$, $q=1$, use eight early jobs sharing 13 complete pages and 24 late jobs. Each job has a 15-token remainder. The two loads are 45 and 48. The tight capacity is 48. With any early job retained, extending it costs 15 on top of the retained late jobs. Seven omissions can free at most 14 from the late jobs. Eight suffice.

Now prepend **30 additional common pages** to every request. The nominal peaks become 75 and 78. The shortest prompt is 495 tokens. Every offending second tick still carries the 30 common pages. The required eight omissions do not change. An arbitrarily large common prefix works in the same way, with capacity increased by its length in pages. The 480-token one-deletion result in the [unshared model](paper.md) therefore requires a charge that the system can actually recover by dropping a request. A floor on total input length alone gives no such protection here.

## 3. Any number of nominal completion times

**Proposition 9a.** For any number of deadlines, deleting the $\lceil m/(q+1)\rceil$ latest nominal jobs suffices. One may always keep at least one job. With unrestricted sharing and $q=1$, the worst loss is therefore of linear order even with individual feasibility. For the physical private charge, [Theorem 12](UNRESTRICTED.md) determines the exact unrestricted count and its leading coefficient.

*Proof.* Let $l=\lceil m/(q+1)\rceil$. A row with no nominal survivor is safe by individual feasibility. For a mixed row $t$, all $l$ deletions have nominal deadlines at least $t$. Every job that might remain at $t$ was active at $t-1$. Static pages for the remaining jobs are a subset of those used at $t-1$. The private charges can increase by at most $m-l$ pages between the two rows. The deletions save at least $ql\ge m-l$ private pages in that comparison. $\square$

The model concerns feasibility at launch. Deadlines are assumed known up to the specified overrun. The request ordering, forecast accuracy, server throughput and implementation of the sharing mechanism are separate issues. The [trace protocol](SHARING_PLAN.md) asks how often the loss appears on observed lengths fitted into hypothetical batches.

## 4. Checks against direct optimization

The [executable threshold test](scripts/shared_bound.py) evaluates (C1) by summing an arithmetic progression. It checks the two adjacent population sizes for each of 7,140 parameter choices. On 693 small constructions, a separate subset search prices static pages by explicit set unions and computes the least omission count. It also checks the latest-job bound on 750 generated schedules with general deadlines and 750 with at most two deadlines.

We enumerated all multisets of one through five jobs from six prefix and remainder pairs and the two deadlines 1 and 2, with two-token pages. Repeating for $q=1,2$ gave 12,374 cases. Exactly 7,472 needed no omission, 4,865 needed one, and 37 needed two. For the 32-job constructions the code enumerates every subset of early jobs and every possible number of late jobs. With 30 additional common pages the smallest excesses after zero through eight omissions were $15,13,11,9,7,5,3,1,0$ pages. The [stored results](evidence/sharing/bounds.json) and [cohort comparison](COHORTS.md) separate the combinatorial construction from observed prefix geometries.

The use of shared full pages is motivated by the copy-on-write sharing in Kwon et al. [3 in the main paper](paper.md). The mathematical claim here concerns the sharp omission threshold under a simultaneous launch, one possible overrun and the specified user sets. The proposed result still needs review against robust scheduling, subset selection with shared costs and the related literature in the [source notes](SOURCES.md).
